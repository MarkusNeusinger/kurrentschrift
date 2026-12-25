// useFooterLift — how far the page footer reaches into the viewport, in CSS px
// (0 while it is still below the fold).
//
// BackToTop floats in the bottom-right corner, and that corner is where
// PublicFooter ends its link row (GitHub · Impressum, pushed right by
// `ml: 'auto'` at every width). Measured on the live site on 2026-12-10, page
// scrolled to its end: at 390×844 the button covered 40 of the Impressum link's
// 73px, centre included, so a tap on the legally required link scrolled the
// page up instead; a partial overlap lasted up to ~1304px of viewport width.
// The reach is what a floating control needs to ride above the footer instead.
//
// Ported from anyplot's hook of the same name (anyplot PR #11843) with two
// adaptations. No width cut-off: anyplot's footer centres its lines on phones
// and clears the corner from 600px up, this one is right-aligned everywhere.
// And it returns the reach, not a finished transform: the clearance belongs to
// the floating control, whose own offset and safe-area inset live in its CSS.

import { useEffect, useState } from 'react';

export function useFooterLift(): number {
  const [reach, setReach] = useState(0);

  useEffect(() => {
    let frame = 0;
    const measure = () => {
      frame = 0;
      // Looked up on every measurement, not once on mount: a footer that mounts
      // after the hook (or is replaced) would otherwise never be seen, and a
      // detached one reports a rect at 0,0 — a "reach" of the whole viewport
      // that would fling the button to the top of the screen. The LAST
      // <footer>: PublicLayout renders the page footer after <main>, so a
      // <footer> inside an article can never shadow it.
      const footers = document.querySelectorAll('footer');
      const footer = footers[footers.length - 1];
      const top = footer ? footer.getBoundingClientRect().top : window.innerHeight;
      setReach(Math.max(0, Math.round(window.innerHeight - top)));
    };
    // At most one measurement per frame, however many scroll events arrive.
    const schedule = () => {
      if (!frame) frame = window.requestAnimationFrame(measure);
    };

    // Once on mount, so a restored scroll position starts out lifted.
    measure();
    window.addEventListener('scroll', schedule, { passive: true });
    window.addEventListener('resize', schedule);
    // Content that mounts or grows above the footer moves it without a scroll
    // event — /schriftkunde's specimen strips mount on their way into view.
    // Watched on #root, not <body>: index.html pins html and body to
    // `height: 100%`, so the body's box stays viewport-sized while the page
    // grows past it, and a ResizeObserver on it would never fire.
    const observer = typeof ResizeObserver === 'undefined' ? null : new ResizeObserver(schedule);
    observer?.observe(document.getElementById('root') ?? document.body);
    return () => {
      if (frame) window.cancelAnimationFrame(frame);
      window.removeEventListener('scroll', schedule);
      window.removeEventListener('resize', schedule);
      observer?.disconnect();
    };
  }, []);

  return reach;
}
