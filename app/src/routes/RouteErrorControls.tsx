// The two pieces both route error surfaces share (RouteError on the public
// site, AdminRouteError in the workbench), so the reload looks and behaves the
// same on both sides. Eager like their callers: they render when a lazy chunk
// has just failed, and must not depend on one themselves.
import { Box, Button, Typography } from '@mui/material';
import type { SxProps, Theme } from '@mui/material/styles';
import { keyframes } from '@mui/system';

import { de } from '@/locales';
import { TOUCH_TARGET } from '@/styles/hitArea';
import { paper } from '@/styles/paper';

const reduce = '@media (prefers-reduced-motion: reduce)';

// `visibility` flips with the fade, so the button is out of the tab order while
// it is invisible (the same keyframe shape as the landing's patience line).
const appear = keyframes`from { opacity: 0; visibility: hidden; } to { opacity: 1; visibility: visible; }`;

// The floor is set here explicitly because no standing check reaches it: a
// route sweep only measures states a route reaches by itself, and no route
// reaches its own error boundary — the button measured 112×36.5 until
// 2026-09-19, often the only control on the screen.
export function ReloadButton({ sx }: { sx?: SxProps<Theme> }) {
  return (
    <Button
      variant="outlined"
      onClick={() => window.location.reload()}
      sx={[{ minHeight: TOUCH_TARGET }, ...(Array.isArray(sx) ? sx : sx ? [sx] : [])]}
    >
      {de.common.routeError.reload}
    </Button>
  );
}

/** The blink between recognising a stale chunk and the automatic reload. */
export function ReloadingNotice() {
  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 2 }}>
      <Typography role="status" sx={{ color: paper.inkSoft }}>
        {de.common.routeError.reloading}
      </Typography>
      {/* Normally the reload replaces the page long before this shows. It is
          here for a reload that never comes although the guard asked for it
          (a record that does not stick skips the notice altogether and gets
          the manual page — staleChunk.ts), so that case ends on a button
          instead of a sentence promising something that is not happening.
          Same 3 s as the landing's patience line; reduced motion keeps the
          delay and drops the fade. */}
      <ReloadButton
        sx={{
          animation: `${appear} .4s ease 3s both`,
          [reduce]: { animation: `${appear} 0s linear 3s both` },
        }}
      />
    </Box>
  );
}
