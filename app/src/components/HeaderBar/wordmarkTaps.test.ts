import { afterEach, describe, expect, it } from 'vitest';

import { ADMIN_TAPS, TAP_WINDOW_MS, adminTap, resetAdminTap } from './wordmarkTaps';

describe('adminTap', () => {
  afterEach(resetAdminTap);

  it('opens admin on the fifth quick tap, not before', () => {
    const results = Array.from({ length: ADMIN_TAPS }, (_, i) => adminTap(1000 + i * 100));
    expect(results).toEqual([false, false, false, false, true]);
  });

  it('keeps a sixth and seventh tap of the same burst on the admin side', () => {
    for (let i = 0; i < ADMIN_TAPS; i++) adminTap(1000 + i * 100);
    expect(adminTap(1000 + ADMIN_TAPS * 100)).toBe(true);
    expect(adminTap(1000 + (ADMIN_TAPS + 1) * 100)).toBe(true);
  });

  it('lets a plain click through once the burst has lapsed', () => {
    for (let i = 0; i < ADMIN_TAPS; i++) adminTap(1000 + i * 100);
    expect(adminTap(1000 + ADMIN_TAPS * 100 + TAP_WINDOW_MS)).toBe(false);
  });

  it('starts over after a slow tap', () => {
    adminTap(1000);
    adminTap(1100);
    expect(adminTap(1100 + TAP_WINDOW_MS)).toBe(false);
    for (let i = 1; i < ADMIN_TAPS - 1; i++) adminTap(1100 + TAP_WINDOW_MS + i * 100);
    expect(adminTap(1100 + TAP_WINDOW_MS + (ADMIN_TAPS - 1) * 100)).toBe(true);
  });
});
