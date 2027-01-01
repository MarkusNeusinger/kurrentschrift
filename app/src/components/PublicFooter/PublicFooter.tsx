// Shared footer for every public page: a hairline, a warm one-line sign-off
// (the "private Liebhaberei" voice from the impressum) on the left, and a
// small link row on the right — the public GitHub repository, the statistics
// page and Impressum/Datenschutz. The machine guide llms.txt is deliberately NOT
// linked here (owner decision 2026-08-28): it is for agents, not visitors —
// the prerendered pages' footer and robots.txt carry that link instead.
// Rendered by <PublicLayout> after the page content
// (inside <PaperBackground>), so it's identical everywhere.
//
// The footer OWNS the bottom gap (its `mt`) — the single source of the distance
// from page content to the footer. Pages therefore set only top padding (`pt`)
// on their outer PageContainer and never add their own `pb`, so the gap is the
// same everywhere (design-system §4).

import { Box, Link, Typography } from '@mui/material';
import { Link as RouterLink } from 'react-router-dom';

import { PageContainer } from '@/components/PageContainer';
import { de } from '@/locales';
import { paths } from '@/routes/paths';
import { hitArea } from '@/styles/hitArea';
import { garamond, paper } from '@/styles/paper';

// Chrome, not prose: these keep `textDecoration: none` (so the theme's
// always-underline for running text doesn't reach them, §9.2) and take the
// §9.3 touch floor from an invisible hit area — they are 27px tall as drawn and
// the row has room above and below them.
const footerLink = {
  ...hitArea(),
  color: paper.sepia,
  textDecoration: 'none',
  '&:hover': { color: paper.viridian },
} as const;

// Decorative middot between the footer links.
function Dot() {
  return (
    <Typography component="span" variant="body2" aria-hidden="true" sx={{ color: paper.sepia, opacity: 0.5 }}>
      ·
    </Typography>
  );
}

export function PublicFooter() {
  return (
    <PageContainer width="wide">
      <Box
        component="footer"
        sx={{
          borderTop: `1px solid ${paper.line}`,
          mt: { xs: 8, md: 11 },
          pt: 3,
          // The footer is the last thing on the page, so it is what ends up
          // under the home indicator on a `viewport-fit=cover` phone: 24px of
          // padding plus whatever the device reserves below it.
          pb: 'calc(24px + env(safe-area-inset-bottom))',
          display: 'flex',
          flexDirection: 'row',
          // If the link row doesn't fit beside the tagline (narrow phones), it
          // wraps onto its own line instead of truncating.
          flexWrap: { xs: 'wrap', sm: 'nowrap' },
          justifyContent: 'space-between',
          alignItems: 'center',
          columnGap: 2,
          rowGap: 0.75,
        }}
      >
        <Typography sx={{ fontFamily: garamond, fontStyle: 'italic', color: paper.inkSoft }}>
          {de.common.footer.tagline}
          <Box component="span" sx={{ display: { xs: 'none', sm: 'inline' } }}>
            {de.common.footer.taglineRest}
          </Box>
        </Typography>
        {/* `ml: 'auto'` keeps the row on the right edge when it wraps below the tagline. */}
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.25, ml: 'auto', flexShrink: 0 }}>
          <Link
            href={de.common.footer.githubUrl}
            target="_blank"
            rel="noopener noreferrer"
            variant="body2"
            sx={footerLink}
          >
            {de.common.footer.github}
          </Link>
          <Dot />
          {/* The statistics page is linked from here and from the Impressum
              only — no header entry, no hub card (owner, 2026-12-20). */}
          <Link component={RouterLink} to={paths.statistik} variant="body2" sx={footerLink}>
            {de.common.footer.statistik}
          </Link>
          <Dot />
          <Link component={RouterLink} to={paths.impressum} variant="body2" sx={footerLink}>
            {de.impressum.footerLink}
            <Box component="span" sx={{ display: { xs: 'none', sm: 'inline' } }}>
              {de.impressum.footerLinkRest}
            </Box>
          </Link>
        </Box>
      </Box>
    </PageContainer>
  );
}
