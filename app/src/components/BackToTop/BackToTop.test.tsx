// @vitest-environment jsdom
//
// The button's promises, driven through a DOM: it stays out of sight and out
// of the tab order until two screens of scrolling, it rides above the footer
// once the footer scrolls in (the lift is `useFooterLift`'s number, applied with
// the safe-area inset taken back out), and it jumps rather than glides under
// `prefers-reduced-motion`. The lift is the one this file exists for — on a
// phone the button covered the Impressum link at the end of every long page.
//
// jsdom implements neither `matchMedia` nor `scrollTo` and lays nothing out,
// so all three are stood in for, and the footer is handed its rect.

import { act } from 'react';
import { createRoot } from 'react-dom/client';
import type { Root } from 'react-dom/client';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';

import { BackToTop } from './BackToTop';

let host: HTMLDivElement;
let root: Root;
let reducedMotion: boolean;
const originalHeight = window.innerHeight;

/** Put the page at `y` and tell the listeners, as a real scroll would. */
function scrollPageTo(y: number) {
  Object.defineProperty(window, 'scrollY', { value: y, configurable: true });
  act(() => void window.dispatchEvent(new Event('scroll')));
}

function mountFooter(top: number) {
  const footer = document.createElement('footer');
  footer.getBoundingClientRect = () => ({ top }) as DOMRect;
  document.body.appendChild(footer);
  return footer;
}

const button = () => host.querySelector('button') as HTMLButtonElement;
/** The fixed wrapper — the element that is lifted and faded. */
const corner = () => button().parentElement as HTMLElement;

beforeEach(() => {
  (globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;
  reducedMotion = false;
  vi.stubGlobal('matchMedia', (query: string) => ({
    matches: query.includes('reduce') && reducedMotion,
    addEventListener: () => {},
    removeEventListener: () => {},
  }));
  vi.stubGlobal('scrollTo', vi.fn());
  // Frames run at once here — the batching is the hook's own test — and the id
  // is 0 because the callback has already run by the time it is returned.
  vi.stubGlobal('requestAnimationFrame', (cb: FrameRequestCallback) => {
    cb(0);
    return 0;
  });
  Object.defineProperty(window, 'innerHeight', { value: 844, configurable: true });
  Object.defineProperty(window, 'scrollY', { value: 0, configurable: true });
  host = document.createElement('div');
  document.body.appendChild(host);
  root = createRoot(host);
});

afterEach(() => {
  act(() => root.unmount());
  host.remove();
  document.querySelectorAll('footer').forEach((f) => f.remove());
  Object.defineProperty(window, 'innerHeight', { value: originalHeight, configurable: true });
  Object.defineProperty(window, 'scrollY', { value: 0, configurable: true });
  vi.unstubAllGlobals();
});

const render = () => act(() => root.render(<BackToTop />));

it('stays out of the tab order until two screens of scrolling', () => {
  render();
  expect(button().tabIndex).toBe(-1);
  scrollPageTo(2 * 844);
  expect(button().tabIndex).toBe(-1);
  scrollPageTo(2 * 844 + 1);
  expect(button().tabIndex).toBe(0);
});

it('sits in its corner while the footer is below the fold', () => {
  mountFooter(2000);
  render();
  scrollPageTo(5000);
  expect(corner().style.transform).toBe('');
});

it('rides above the footer once it scrolls in, minus the inset the footer already carries', () => {
  // The live site at 390×844, scrolled to the end: the footer's top at 764.
  const footer = mountFooter(764);
  render();
  scrollPageTo(16_530);
  expect(corner().style.transform).toBe('translateY(min(0px, env(safe-area-inset-bottom) - 80px))');

  // Scrolling back up takes the footer away again, and the lift with it.
  footer.getBoundingClientRect = () => ({ top: 900 }) as DOMRect;
  scrollPageTo(16_000);
  expect(corner().style.transform).toBe('');
});

it('glides to the top, or jumps under prefers-reduced-motion', () => {
  render();
  scrollPageTo(5000);
  act(() => button().click());
  expect(window.scrollTo).toHaveBeenLastCalledWith({ top: 0, behavior: 'smooth' });

  act(() => root.unmount());
  reducedMotion = true;
  root = createRoot(host);
  render();
  scrollPageTo(5000);
  act(() => button().click());
  expect(window.scrollTo).toHaveBeenLastCalledWith({ top: 0, behavior: 'auto' });
});
