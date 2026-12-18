// The workbench's route error surface: the errorElement of a pathless route
// between the admin layout and its views (routes/sections/admin.tsx). It
// renders in the layout's outlet, so a view that fails — a stale chunk after a
// deploy, or a render bug — leaves the header, the Scope-Leiste and everything
// the providers above the outlet had loaded where they were. Until 2026-12-10
// such an error climbed to the root boundary, which unmounted the whole admin
// with its loaded state and showed the public error page in its place.
//
// The same guard and the same two cases as the public RouteError
// (staleChunk.ts), set as a workbench head: the h1 at the view step (h4 in
// Playfair, design-system §3 „Werkbank-Köpfe") over one short line, in the
// views' own padding. The raw exception goes to the console only, as there.
//
// It lives under routes/ rather than sections/admin/ on purpose: the route
// table that names it ships in the entry chunk, so it must not reach the admin
// message catalog — and only outside the admin directories does the
// no-restricted-imports rule (eslint.config.js) stop it from doing so.
import { Box, Button, Typography } from '@mui/material';
import { Link as RouterLink, useRouteError } from 'react-router-dom';

import { de } from '@/locales';
import { paths } from '@/routes/paths';
import { ReloadButton, ReloadingNotice } from '@/routes/RouteErrorControls';
import { useStaleChunkReload } from '@/routes/staleChunk';
import { TOUCH_TARGET } from '@/styles/hitArea';
import { display, letterpress, paper } from '@/styles/paper';

export function AdminRouteError() {
  const error = useRouteError();
  const { stale, reloading } = useStaleChunkReload(error);
  const t = de.common.routeError;
  const copy = stale ? t.admin.stale : t.admin.unexpected;

  return (
    <Box sx={{ p: { xs: 2, md: 3 } }}>
      {reloading ? (
        <ReloadingNotice />
      ) : (
        <>
          <Typography
            component="h1"
            variant="h4"
            sx={{ fontFamily: display, fontWeight: 600, color: paper.ink, textShadow: letterpress }}
          >
            {copy.title}
          </Typography>
          <Typography variant="body2" sx={{ mt: 0.75, mb: 2, maxWidth: '47rem', color: paper.inkSoft }}>
            {copy.body}
          </Typography>
          <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 2 }}>
            <ReloadButton />
            {/* Client-side on purpose: what this surface exists for is the
                loaded state above the outlet, and a document navigation would
                throw it away. */}
            <Button component={RouterLink} to={paths.admin.root} sx={{ minHeight: TOUCH_TARGET }}>
              {t.admin.toStart}
            </Button>
          </Box>
        </>
      )}
    </Box>
  );
}
