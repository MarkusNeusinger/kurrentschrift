// 404 surface for unknown URLs. Replaces the old silent redirect to "/" so a
// mistyped or stale link is visible as such instead of quietly landing on the
// landing page.
//
// It carries the FOOTER like every other page: a 404 is a dead end, and the
// dead end is exactly where a visitor needs the Impressum link (DDG §5) and the
// three areas — the page used to hide it (`footer={false}`).
//
// It sends no event of its own: a broken link somewhere on the web shows up
// as a pageview under the address that was asked for, which Plausible lists
// like any other page (the root route's VisitTracker sends it). The former
// `page_not_found` event with its `path` property went with the closed event
// set (docs/proposals/statistik-seite.md §6).
import { Box, Button, Typography } from '@mui/material';
import { Link as RouterLink } from 'react-router-dom';

import { usePageMeta } from '@/hooks/usePageMeta';
import { PublicLayout } from '@/layouts/public/PublicLayout';
import { de } from '@/locales';
import { paths } from '@/routes/paths';
import { hitArea } from '@/styles/hitArea';

export function NotFoundPage() {
  usePageMeta(de.seo.notFound);

  return (
    <PublicLayout>
      <Box
        sx={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 2,
          px: 3,
          py: { xs: 10, md: 16 },
          textAlign: 'center',
        }}
      >
        <Typography variant="h4" component="h1">
          {de.common.notFound.title}
        </Typography>
        <Typography color="textSecondary" sx={{ maxWidth: 480 }}>
          {de.common.notFound.body}
        </Typography>
        <Button component={RouterLink} to={paths.home} variant="outlined" sx={[hitArea(), { mt: 1 }]}>
          {de.common.notFound.toHome}
        </Button>
      </Box>
    </PublicLayout>
  );
}

export default NotFoundPage;
