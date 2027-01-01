// The hidden admin entry: five quick taps on the wordmark open /admin.
//
// Module state rather than a ref in one header: the fifth tap swaps the public
// header for the admin one, and a sixth tap in the same burst lands on the
// ADMIN wordmark, whose plain click leads home. Counting in one place lets that
// header see the burst is still running and stay put (the sibling repo fixed
// the same slip on its /debug gesture). The count is never reset on the fifth
// tap; it lapses on its own once the taps stop.

export const ADMIN_TAPS = 5;
export const TAP_WINDOW_MS = 800;

const tap = { count: 0, last: Number.NEGATIVE_INFINITY };

/** Count one wordmark tap; whether it completes or continues the admin gesture. */
export function adminTap(now: number = Date.now()): boolean {
  tap.count = now - tap.last < TAP_WINDOW_MS ? tap.count + 1 : 1;
  tap.last = now;
  return tap.count >= ADMIN_TAPS;
}

/** For tests: forget any running burst. */
export function resetAdminTap(): void {
  tap.count = 0;
  tap.last = Number.NEGATIVE_INFINITY;
}
