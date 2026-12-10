// The floating return for the long content pages. /schriftkunde is 16 848px
// tall on a 390px phone — about twenty screens — and its only inner navigation
// is the jump list at the very top, which is unreachable after the first
// screen (audit 2026-09-02). Rather than turning that list into a sticky
// element (an intervention into the page IA, design-system §7), the page keeps
// one quiet way back.
//
// It only appears after two screens of scrolling, so it never sits on a page
// that does not need it, and it honours `prefers-reduced-motion` by jumping
// instead of gliding (design-system §8).
//
// At the end of a page it rides above the footer instead of over it: the
// corner it floats in is where PublicFooter ends its link row, and on a phone
// the button covered the Impressum link (`useFooterLift` has the measurement).

import { useEffect, useState } from 'react';

import { Box, IconButton } from '@mui/material';
import KeyboardArrowUpIcon from '@mui/icons-material/KeyboardArrowUp';

import { useFooterLift } from '@/hooks/useFooterLift';
import { usePrefersReducedMotion } from '@/hooks/usePrefersReducedMotion';
import { de } from '@/locales';
import { TOUCH_TARGET } from '@/styles/hitArea';
import { paper } from '@/styles/paper';

/** Screens of scrolling before the button shows itself. */
const APPEAR_AFTER_SCREENS = 2;

/**
 * Lift the button by as far as the footer reaches into the viewport, so it
 * keeps its 16px from the footer's top edge instead of from the screen's. The
 * button's resting place and the footer's bottom padding both carry the
 * home-indicator inset, which is why the inset comes back out of the lift:
 * otherwise a notched phone would park the button that much (34px on an
 * iPhone) further above the footer than any other screen does.
 *
 * No transition, in either motion mode: the button tracks the footer the way a
 * sticky element would, and easing it would let a fast scroll carry the footer
 * links under it for a moment — the collision the lift exists to prevent.
 */
function liftTransform(footerReach: number): string | undefined {
  return footerReach > 0 ? `translateY(min(0px, env(safe-area-inset-bottom) - ${footerReach}px))` : undefined;
}

export function BackToTop() {
  const [visible, setVisible] = useState(false);
  const reduced = usePrefersReducedMotion();
  const footerReach = useFooterLift();

  useEffect(() => {
    const onScroll = () => setVisible(window.scrollY > APPEAR_AFTER_SCREENS * window.innerHeight);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    return () => {
      window.removeEventListener('scroll', onScroll);
      window.removeEventListener('resize', onScroll);
    };
  }, []);

  return (
    <Box
      sx={{
        position: 'fixed',
        zIndex: 1050,
        // Clear of the home indicator on a `viewport-fit=cover` phone.
        right: 'max(16px, env(safe-area-inset-right))',
        bottom: 'calc(16px + env(safe-area-inset-bottom))',
        // Kept mounted so the fade has something to run on; `visibility`
        // (not `display`) takes it out of the tab order while hidden.
        opacity: visible ? 1 : 0,
        visibility: visible ? 'visible' : 'hidden',
        transition: reduced ? 'none' : 'opacity .25s ease, visibility .25s',
      }}
      // Inline rather than in `sx`: the lift changes on every frame while the
      // footer scrolls in, and emotion would mint and inject a class per pixel.
      style={{ transform: liftTransform(footerReach) }}
    >
      <IconButton
        aria-label={de.common.backToTop.label}
        tabIndex={visible ? 0 : -1}
        onClick={() => window.scrollTo({ top: 0, behavior: reduced ? 'auto' : 'smooth' })}
        sx={{
          width: TOUCH_TARGET,
          height: TOUCH_TARGET,
          // A leaf of paper with the site's hairline, not a material FAB (§5).
          bgcolor: paper.hi,
          border: `1px solid ${paper.line}`,
          color: paper.inkSoft,
          boxShadow: '0 4px 14px rgba(36,26,16,0.14)',
          '&:hover': { bgcolor: paper.hi, color: paper.viridianText, borderColor: paper.viridian },
        }}
      >
        <KeyboardArrowUpIcon fontSize="small" />
      </IconButton>
    </Box>
  );
}
