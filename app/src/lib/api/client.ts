// HTTP client for the FastAPI backend: same-origin fetch with the CF-Access
// cookie (prod) or X-Admin-Token header (local dev), a per-attempt timeout,
// opt-in retry for reads (a cold start, the rate limiter's 429), and a typed
// ApiError so callers can branch on status instead of string-sniffing. The
// retry policy is the client half of the rate-limit contract documented in
// docs/reference/write-api.md („Ratenbegrenzung“) — change the two together.
//
// The Vite dev proxy (vite.config.ts) forwards `/api/*` to :8000; in production
// the Cloudflare Worker on kurrentschrift.ink/api/* does the same so the CF
// Access cookie set on kurrentschrift.ink (host-only) travels with the request —
// that's what gates the admin write endpoints. `credentials: 'include'` is set
// on every call so the cookie always travels.

import { CONFIG } from '@/global-config';

// Typed HTTP error. `name` stays the default "Error" on purpose: every snack/
// error surface renders `String(err)` and must keep reading
// "Error: 404 Not Found: …" exactly as before.
export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

export async function asJson<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let detail = `${res.status} ${res.statusText}`;
    try {
      const body = await res.json();
      if (body?.detail) detail = `${detail}: ${typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail)}`;
    } catch {
      /* not JSON */
    }
    throw new ApiError(res.status, detail);
  }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

// Cloud Run scales the API to zero. The first request after an idle period can
// fail with a network error (`TypeError: Failed to fetch`) or a 502/503/504
// from the load balancer while the container cold-starts. Without this, the
// admin UI dropped straight to "API nicht erreichbar" and only recovered on a
// manual reload. Retry idempotent reads with exponential backoff so the UI
// rides out the cold start instead.
//
// A 429 says the same thing — "not now", not "no". The API's rate limiter
// (api/rate_limit.py) sends it with an honest `Retry-After`, and the bucket
// that refuses a request charges it nothing, so asking again after the wait is
// cheap. Failing on it hurt most where reads run in parallel: the Federprobe
// composes a wrapped text line by line under one Promise.all (WrittenWord), so
// ONE refused line used to fail the whole text.
//
// A plain 500 stays out on purpose: it is an answer, not a passing state, and
// behind the boot reads' eight retries a real server error would surface only
// after the whole backoff (~50 s).
const RETRY_STATUS = new Set([429, 502, 503, 504]);

// …but a cold start can also just go quiet: a stalled TCP connection, a Cloud
// Run boot past a minute, an edge holding the connection open. Then no status
// arrives and no `TypeError` is thrown, so neither branch above fires — the
// spinner in BootStatus or WrittenWord spun forever and the retry button never
// appeared (audit 2026-09-02: zero AbortController/AbortSignal hits in app/).
// Every attempt therefore gets its own deadline.
const DEFAULT_TIMEOUT_MS = 20_000;

// …except the one route that composes server-side. A long line is real work
// (measured 0.80 s at 155 characters, and that is on a warm instance), and a
// cold start rides on top of it.
const COMPOSE_TIMEOUT_MS = 30_000;

const defaultTimeoutFor = (input: string): number =>
  input.includes('/write/word') ? COMPOSE_TIMEOUT_MS : DEFAULT_TIMEOUT_MS;

// A DOMException from AbortSignal.timeout — the name is what identifies it;
// `instanceof DOMException` is not reliable across every runtime the tests run in.
const isTimeout = (err: unknown): boolean => (err as { name?: string })?.name === 'TimeoutError';

// Only a read is ever repeated. A write that met a 503 or ran into its deadline
// may have landed all the same, and repeating it could apply an admin action
// twice — so every other method ignores the retry budget, whatever the caller
// passed. No write passes one today; this makes that a rule, not a convention.
const RETRY_METHODS = new Set(['GET', 'HEAD']);

export interface RetryOptions {
  // How many extra attempts after the first (0 = no retry). GET and HEAD only:
  // every other method gets none, whatever this says.
  retries: number;
  // Called before each wait so callers can surface "API startet…" feedback.
  onRetry?: (attempt: number, waitMs: number) => void;
  // Deadline PER ATTEMPT, not for the whole call. Defaults to 20 s, or 30 s
  // for /write/word.
  timeoutMs?: number;
}

// The ceiling of a wait before its jitter: the backoff's own, and the cap on a
// server-sent `Retry-After`, which would otherwise hold the page for as long as
// anything in front of the API cared to ask. The jitter goes on top (9.6 s at
// most) — capped after it, every long wait would end in the same instant again.
const MAX_WAIT_MS = 8000;

// Up to this fraction is added on top of every wait, so calls that failed
// together — the boot reads under one Promise.all, the Federprobe's lines — do
// not all come back in the same instant and collide again.
const JITTER = 0.2;

const backoffMs = (attempt: number): number => Math.min(1000 * 2 ** attempt, MAX_WAIT_MS);

// `Retry-After` in ms — delta-seconds or an HTTP-date (RFC 9110 §10.2.3) — or
// null when the header is absent or unreadable.
const retryAfterMs = (res: Response | undefined): number | null => {
  const value = res?.headers.get('Retry-After')?.trim();
  if (!value) return null;
  if (/^\d+$/.test(value)) return Number(value) * 1000;
  const at = Date.parse(value);
  return Number.isNaN(at) ? null : Math.max(0, at - Date.now());
};

// The wait before attempt `attempt + 1`. A server's `Retry-After` is a FLOOR
// under the backoff, not a shortcut past it: the limiter promises its next
// token to ONE request, while a page that sent twenty at once shares that
// refill with its own other nineteen — so the waits still grow with the
// attempts, and a 503 that asks for one second cannot cut a cold start's
// backoff short either.
const retryWaitMs = (attempt: number, res?: Response): number => {
  const asked = Math.min(retryAfterMs(res) ?? 0, MAX_WAIT_MS);
  const base = Math.max(backoffMs(attempt), asked);
  return Math.round(base * (1 + JITTER * Math.random()));
};

// Resolves after `ms`, or rejects with the caller's abort reason the moment
// `signal` fires: a view that went away must not keep a retry alive for the
// rest of its backoff.
const wait = (ms: number, signal?: AbortSignal | null): Promise<void> =>
  new Promise((resolve, reject) => {
    if (signal?.aborted) {
      reject(signal.reason);
      return;
    }
    const onAbort = () => {
      clearTimeout(timer);
      reject(signal?.reason);
    };
    const timer = setTimeout(() => {
      signal?.removeEventListener('abort', onAbort);
      resolve();
    }, ms);
    signal?.addEventListener('abort', onAbort, { once: true });
  });

export async function apiFetch(input: string, init: RequestInit = {}, retry?: RetryOptions): Promise<Response> {
  const method = (init.method ?? 'GET').toUpperCase();
  const retries = RETRY_METHODS.has(method) ? (retry?.retries ?? 0) : 0;
  const timeoutMs = retry?.timeoutMs ?? defaultTimeoutFor(input);
  const callerSignal = init.signal;
  const backOff = async (attempt: number, res?: Response): Promise<void> => {
    // A caller that has given up hears no "retrying" from us either.
    callerSignal?.throwIfAborted();
    const ms = retryWaitMs(attempt, res);
    retry?.onRetry?.(attempt + 1, ms);
    await wait(ms, callerSignal);
  };
  for (let attempt = 0; ; attempt++) {
    let res: Response;
    try {
      const headers = {
        ...(init.headers as Record<string, string> | undefined),
        ...(CONFIG.adminToken ? { 'X-Admin-Token': CONFIG.adminToken } : {}),
      };
      // A fresh deadline per attempt — a retry that inherited the first
      // attempt's signal would be aborted before it started. A caller-supplied
      // signal is kept alongside rather than overwritten by the spread below.
      const deadline = AbortSignal.timeout(timeoutMs);
      const signal = callerSignal ? AbortSignal.any([callerSignal, deadline]) : deadline;
      res = await fetch(input, { credentials: 'include', ...init, headers, signal });
    } catch (err) {
      // The caller's own abort is a decision, not a failure: never retried,
      // and never dressed up as a 408 either.
      if (callerSignal?.aborted) throw err;
      // Network-level failure or our own deadline (cold start / transient):
      // a timeout counts exactly like a dropped connection, so it retries on
      // the same backoff.
      if (attempt < retries) {
        await backOff(attempt);
        continue;
      }
      // Out of attempts. A raw `TimeoutError: signal timed out` would reach
      // the error surfaces (which render `String(err)`) as noise; 408 says the
      // same thing in the shape every other failure already has, and lets a
      // caller branch on `.status` like it does on 404.
      if (isTimeout(err)) {
        throw new ApiError(408, `408 Request Timeout: the API did not answer within ${timeoutMs / 1000} s`);
      }
      throw err;
    }
    if (!RETRY_STATUS.has(res.status) || attempt >= retries) return res;
    // Release the connection before backing off — we won't read this body.
    await res.body?.cancel().catch(() => {});
    await backOff(attempt, res);
  }
}
