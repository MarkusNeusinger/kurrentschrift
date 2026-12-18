// @vitest-environment jsdom
//
// The reload guard on its own, without a router: which errors count as a stale
// chunk, and what "one automatic reload per address" means in storage. The
// cases that need a rendered route — the heal and the loop — are driven through
// the real router in RouteError.test.tsx.

import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import {
  canAutoReload,
  isChunkLoadError,
  noteAutoReload,
  ownsRelease,
  RELEASE_OWNER_HANDLE,
  releaseAutoReload,
  RELOAD_KEY,
} from './staleChunk';

beforeEach(() => sessionStorage.clear());
afterEach(() => vi.restoreAllMocks());

describe('isChunkLoadError', () => {
  it('knows the wording of every browser', () => {
    expect(isChunkLoadError(new TypeError('Failed to fetch dynamically imported module: https://x/a.js'))).toBe(true);
    expect(isChunkLoadError(new TypeError('Importing a module script failed.'))).toBe(true);
    expect(isChunkLoadError(new TypeError('error loading dynamically imported module: https://x/a.js'))).toBe(true);
    expect(isChunkLoadError(new Error('ChunkLoadError: Loading chunk 42 failed.'))).toBe(true);
  });

  it('reads a thrown string or a bare object with a message, as rejections arrive', () => {
    expect(isChunkLoadError('Failed to fetch dynamically imported module: /a.js')).toBe(true);
    expect(isChunkLoadError({ message: 'Importing a module script failed.' })).toBe(true);
  });

  it('leaves every other failure to the unexpected-error copy', () => {
    expect(isChunkLoadError(new TypeError("Cannot read properties of undefined (reading 'x')"))).toBe(false);
    expect(isChunkLoadError({ status: 404, statusText: 'Not Found', internal: true, data: '' })).toBe(false);
    expect(isChunkLoadError(null)).toBe(false);
    expect(isChunkLoadError(undefined)).toBe(false);
  });
});

describe('one automatic reload per address', () => {
  it('allows the first reload anywhere, then not again at the same address', () => {
    expect(canAutoReload('/tafel')).toBe(true);
    expect(noteAutoReload('/tafel')).toBe(true);
    expect(sessionStorage.getItem(RELOAD_KEY)).toBe('/tafel');
    // The loop case: the reloaded document fails at the same address again.
    expect(canAutoReload('/tafel')).toBe(false);
  });

  it('allows a reload at another address — a later deploy met on a later navigation', () => {
    noteAutoReload('/tafel');
    expect(canAutoReload('/quiz')).toBe(true);
  });

  it('releases a spent reload once a route renders at another address', () => {
    noteAutoReload('/tafel');
    releaseAutoReload('/quiz');
    expect(sessionStorage.getItem(RELOAD_KEY)).toBeNull();
    expect(canAutoReload('/tafel')).toBe(true);
  });

  it('never releases the address the reload was spent on', () => {
    // The admin layout commits its boot screen at the address BEFORE the
    // view's chunk fails; a release there would re-arm the loop.
    noteAutoReload('/admin/buchstaben');
    releaseAutoReload('/admin/buchstaben');
    expect(canAutoReload('/admin/buchstaben')).toBe(false);
  });

  it('treats the timestamp the guard stored before 2026-12-10 as no address', () => {
    sessionStorage.setItem(RELOAD_KEY, '1796894490918');
    expect(canAutoReload('/schriftkunde')).toBe(true);
    releaseAutoReload('/');
    expect(sessionStorage.getItem(RELOAD_KEY)).toBeNull();
  });
});

describe('ownsRelease', () => {
  it('recognises only the owner handle', () => {
    expect(ownsRelease(RELEASE_OWNER_HANDLE)).toBe(true);
    expect(ownsRelease(undefined)).toBe(false);
    expect(ownsRelease({ releasesStaleChunkReload: 'yes' })).toBe(false);
  });
});

describe('fail closed', () => {
  it('allows no automatic reload when storage cannot be read', () => {
    vi.spyOn(Storage.prototype, 'getItem').mockImplementation(() => {
      throw new DOMException('The operation is insecure.', 'SecurityError');
    });
    expect(canAutoReload('/tafel')).toBe(false);
  });

  it('reports a record that cannot be written, so no reload follows it', () => {
    vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => {
      throw new DOMException('The quota has been exceeded.', 'QuotaExceededError');
    });
    expect(noteAutoReload('/tafel')).toBe(false);
  });

  it('lets the success path pass quietly without storage', () => {
    vi.spyOn(Storage.prototype, 'getItem').mockImplementation(() => {
      throw new DOMException('The operation is insecure.', 'SecurityError');
    });
    expect(() => releaseAutoReload('/')).not.toThrow();
  });
});
