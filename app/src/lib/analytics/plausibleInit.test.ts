// The Plausible bootstrap in the SPA shell (index.html) carries options whose loss shows up
// nowhere but in the dashboard. The served script defaults every auto-capture to on and merges
// the init options over its defaults, so dropping an option here silently turns that capture
// back on: `autoCapturePageviews` would double every pageview the app records itself
// (`VisitTracker`), and `formSubmissions` would add a goal outside the closed event set.
// Ported from the sibling repo (anyplot `app/src/analytics/plausibleInit.test.ts`).

import { describe, expect, it } from 'vitest';

import shell from '../../../index.html?raw';

function initOptions(): string {
  const match = shell.match(/plausible\.init\(\{([^}]*)\}\)/);
  if (!match) throw new Error('index.html has no plausible.init({ … }) call');
  return match[1];
}

describe('Plausible init in index.html', () => {
  it('keeps the form-submission auto-goal off', () => {
    expect(initOptions()).toMatch(/\bformSubmissions:\s*false\b/);
  });

  it('keeps pageviews manual', () => {
    expect(initOptions()).toMatch(/\bautoCapturePageviews:\s*false\b/);
  });

  it('posts events through the same-origin /pa/event proxy', () => {
    expect(initOptions()).toMatch(/\bendpoint:\s*'\/pa\/event'/);
  });

  it('loads the script on the live host only', () => {
    expect(shell).toMatch(/if \(location\.hostname === 'kurrentschrift\.ink'\)/);
  });
});
