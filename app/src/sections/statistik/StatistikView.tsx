// StatistikView — /statistik, „Die Seite in Zahlen" (docs/proposals/
// statistik-seite.md §7): three tiles over the last 28 days, in the order
// Besuche · Maschinenleser · Geteilte Links.
//
// A low-key page on purpose (owner, 2026-12-20): linked from the footer and
// from the Impressum's counting sentence only — no header entry, no hub card
// (design-system §6), `noindex`, in no sitemap and no llms.txt.
//
// No page lock: the header and the intro stand at once, and every tile
// fetches, loads and fails on its own.

import { Box, Link, Typography } from '@mui/material';
import { Link as RouterLink } from 'react-router-dom';

import { PageContainer } from '@/components/PageContainer';
import { PageHeader } from '@/components/PageHeader';
import { PublicLayout } from '@/layouts/public/PublicLayout';
import { statistik } from '@/locales/de/statistik';
import { paths } from '@/routes/paths';
import { paper } from '@/styles/paper';

import { MachineReadersTile } from './MachineReadersTile';
import { SharedLinksTile } from './SharedLinksTile';
import { VisitorsTile } from './VisitorsTile';

const t = statistik;

export function StatistikView() {
  return (
    <PublicLayout>
      <PageContainer width="text" sx={{ pt: { xs: 4, md: 6 } }}>
        <PageHeader title={t.title}>
          <Typography variant="body1" sx={{ color: paper.inkSoft }}>
            {t.introBeforePrivacy}
            <Link component={RouterLink} to={`${paths.impressum}#zaehlung`}>
              {t.introPrivacyLink}
            </Link>
            {t.introBeforeDashboard}
            <Link href={t.dashboardUrl} target="_blank" rel="noopener noreferrer">
              {t.introDashboardLink}
            </Link>
            {t.introEnd}
          </Typography>
        </PageHeader>

        <Box sx={{ display: 'flex', flexDirection: 'column', gap: { xs: 3, md: 4 } }}>
          <VisitorsTile />
          <MachineReadersTile />
          <SharedLinksTile />
        </Box>
      </PageContainer>
    </PublicLayout>
  );
}
