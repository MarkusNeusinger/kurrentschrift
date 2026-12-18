// @vitest-environment jsdom
//
// The lift is a measurement, so this pins the measuring: how far the footer
// reaches into the viewport, nothing while it is below the fold, the LAST
// footer and not the first, and a fresh number after every way the footer can
// move — a scroll, a resize, content growing above it. One case pins the
// decision that sets this hook apart from anyplot's: there is no width
// cut-off, because this footer's link row ends in the button's corner at every
// width (the overlap was measured up to ~1304px).
//
// jsdom lays nothing out, so each footer is handed the rect a browser would
// report, and frames are flushed by hand to make the batching observable.
// `createRoot` + `act` directly, no @testing-library (the repo has none).

import { act } from 'react';
import { createRoot } from 'react-dom/client';
import type { Root } from 'react-dom/client';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';

import { useFooterLift } from './useFooterLift';

let host: HTMLDivElement;
let root: Root;
let frames: FrameRequestCallback[];
let measured: number[];
const originalWidth = window.innerWidth;
const originalHeight = window.innerHeight;

function setViewport(width: number, height: number) {
  Object.defineProperty(window, 'innerWidth', { value: width, configurable: true });
  Object.defineProperty(window, 'innerHeight', { value: height, configurable: true });
}

/** A page footer whose top edge sits `top` px below the viewport's top. */
function mountFooter(top: number, parent: HTMLElement = document.body) {
  const footer = document.createElement('footer');
  footer.getBoundingClientRect = () => ({ top }) as DOMRect;
  parent.appendChild(footer);
  return footer;
}

function Probe() {
  measured.push(useFooterLift());
  return null;
}

const lift = () => measured[measured.length - 1];
const render = () => act(() => root.render(<Probe />));
/** Run the animation frames the hook asked for — the browser's next paint. */
const flushFrames = () =>
  act(() => {
    const due = frames;
    frames = [];
    due.forEach((cb) => cb(0));
  });

beforeEach(() => {
  (globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;
  frames = [];
  measured = [];
  vi.stubGlobal('requestAnimationFrame', (cb: FrameRequestCallback) => frames.push(cb));
  vi.stubGlobal('cancelAnimationFrame', vi.fn());
  setViewport(390, 844);
  host = document.createElement('div');
  // The app's mount node, which the hook observes for content growth.
  host.id = 'root';
  document.body.appendChild(host);
  root = createRoot(host);
});

afterEach(() => {
  act(() => root.unmount());
  host.remove();
  document.querySelectorAll('footer').forEach((f) => f.remove());
  setViewport(originalWidth, originalHeight);
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

it('reports how far the footer reaches into the viewport', () => {
  // The live site at 390×844, scrolled to the end: footer top at 764.4.
  mountFooter(764.4);
  render();
  expect(lift()).toBe(80);
});

it('reports nothing while the footer is still below the fold', () => {
  mountFooter(1200);
  render();
  expect(lift()).toBe(0);
});

it('reports nothing on a page without a footer', () => {
  render();
  expect(lift()).toBe(0);
});

it('has no width cut-off — the footer row ends in the corner at every width', () => {
  setViewport(1280, 800);
  mountFooter(720);
  render();
  expect(lift()).toBe(80);
});

it('measures the page footer, not a footer inside the content above it', () => {
  const article = document.createElement('article');
  document.body.appendChild(article);
  mountFooter(300, article);
  mountFooter(900);
  render();
  expect(lift()).toBe(0);
  article.remove();
});

it('follows the footer on scroll, once per frame however many events arrive', () => {
  const footer = mountFooter(900);
  render();
  expect(lift()).toBe(0);

  footer.getBoundingClientRect = () => ({ top: 744 }) as DOMRect;
  act(() => {
    window.dispatchEvent(new Event('scroll'));
    window.dispatchEvent(new Event('scroll'));
    window.dispatchEvent(new Event('scroll'));
  });
  // Nothing moves before the frame, and three events asked for ONE frame.
  expect(lift()).toBe(0);
  expect(frames).toHaveLength(1);
  flushFrames();
  expect(lift()).toBe(100);
});

it('re-measures on resize — a taller viewport shows more of the footer', () => {
  mountFooter(764);
  render();
  expect(lift()).toBe(80);

  setViewport(390, 900);
  act(() => void window.dispatchEvent(new Event('resize')));
  flushFrames();
  expect(lift()).toBe(136);
});

it('re-measures when content above the footer grows without a scroll', () => {
  let grew: () => void = () => {};
  const observed: Element[] = [];
  vi.stubGlobal(
    'ResizeObserver',
    class {
      constructor(cb: () => void) {
        grew = cb;
      }
      observe(target: Element) {
        observed.push(target);
      }
      disconnect() {}
    },
  );
  const footer = mountFooter(764);
  render();
  // #root, not <body>: the body is pinned to the viewport's height
  // (index.html), so only the mount node grows with the content.
  expect(observed).toEqual([host]);

  // A specimen strip mounted above and pushed the footer below the fold.
  footer.getBoundingClientRect = () => ({ top: 1100 }) as DOMRect;
  act(() => grew());
  flushFrames();
  expect(lift()).toBe(0);
});

it('finds a footer that mounts after the hook', () => {
  render();
  expect(lift()).toBe(0);

  // The page footer arrives later (a layout that renders it after a lazy page).
  mountFooter(744);
  act(() => void window.dispatchEvent(new Event('scroll')));
  flushFrames();
  expect(lift()).toBe(100);
});

it('lets go of the window and the pending frame on unmount', () => {
  mountFooter(900);
  const removed = vi.spyOn(window, 'removeEventListener');
  render();
  act(() => void window.dispatchEvent(new Event('scroll')));
  expect(frames).toHaveLength(1);

  act(() => root.unmount());
  expect(removed.mock.calls.map(([type]) => type)).toEqual(expect.arrayContaining(['scroll', 'resize']));
  expect(window.cancelAnimationFrame).toHaveBeenCalled();
});
