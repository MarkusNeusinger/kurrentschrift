// ImpressumView — legal page (/impressum): Impressum, Datenschutz, Quellen &
// Lizenzen, Transparenz. Same "paper & ink" identity as every public page
// (via PublicLayout, tokens from styles/paper). All German prose lives in
// app/src/locales/de/impressum.ts; this component is layout only.
//
// Layout follows the anyplot legal page loosely (portrait next to the operator
// block, hairline rows for the hosting table) but stays deliberately compact —
// the audience here is far less technical.

import { Fragment, useEffect, type ReactNode } from 'react';
import { Box, Link, Typography } from '@mui/material';
import { Link as RouterLink, useLocation } from 'react-router-dom';

import portraitUrl from '@/assets/markus-neusinger.webp';
import { CategoryHeading } from '@/components/CategoryHeading';
import { BackToTop } from '@/components/BackToTop';
import { PageContainer } from '@/components/PageContainer';
import { PublicLayout } from '@/layouts/public/PublicLayout';
import { de } from '@/locales';
import { paths } from '@/routes/paths';
import { display, letterpress, paper } from '@/styles/paper';

const t = de.impressum;

// The anchors of the counting paragraphs (statistik-seite.md §8.2) — the
// /statistik tiles link to /impressum#zaehlung and #geteilte-links, and the
// crawler prerender carries the same ids.
const ANCHOR = { counting: 'zaehlung', shares: 'geteilte-links' } as const;
// Clear of the sticky header when a jump lands on the paragraph — the same
// offsets as the Schriftkunde's section anchors.
const anchorSx = { scrollMarginTop: { xs: 133, sm: 84 } } as const;

// --- shared text styles -----------------------------------------------------
// Body prose inherits size/family from the theme `body1` variant (19px Garamond);
// only colour and the slightly looser leading for dense legal text are set here.
const prose = {
  color: paper.inkSoft,
  lineHeight: 1.7,
  mb: 1.5,
} as const;

// Small display sub-label inside a section (Playfair, tracks the 19px scale).
const subTitle = {
  fontFamily: display,
  fontWeight: 600,
  fontSize: '1.15rem',
  color: paper.ink,
  mt: 2.5,
  mb: 0.5,
} as const;

// In-prose links carry no local style any more — the theme's `MuiLink` owns it
// (always-underlined, contrast-derived viridian); see theme/components.ts.

function Section({ heading, children }: { heading: string; children: ReactNode }) {
  return (
    <Box component="section" sx={{ mt: { xs: 5, md: 6 } }}>
      <CategoryHeading>{heading}</CategoryHeading>
      {children}
    </Box>
  );
}

export function ImpressumView() {
  // An /impressum#zaehlung URL: the router's ScrollToTop has run for the
  // pathname and the browser's own fragment jump predates this lazy chunk —
  // so scroll to the paragraph once the page is on screen (the Schriftkunde
  // does the same for its sections).
  const { hash } = useLocation();
  useEffect(() => {
    const id = hash.slice(1);
    if (id) document.getElementById(id)?.scrollIntoView();
  }, [hash]);

  return (
    <PublicLayout>
      <PageContainer sx={{ pt: { xs: 4, md: 6 } }}>
        {/* A legal page is one document: the whole column (prose, portrait,
            hosting table) sits in a single left-aligned reading measure, rather
            than full-bleed structured blocks. Not <Prose> — that wraps running
            paragraphs only; here the measure governs the entire document. */}
        <Box sx={{ maxWidth: '48rem' }}>
        <Typography
          component="h1"
          variant="h1"
          sx={{ fontFamily: display, fontWeight: 600, color: paper.ink, textShadow: letterpress }}
        >
          {t.title}
        </Typography>

        {/* Impressum — portrait beside the operator/contact block */}
        <Section heading={t.imprint.heading}>
          <Box
            sx={{
              display: 'flex',
              flexDirection: 'row',
              alignItems: { xs: 'flex-start', sm: 'center' },
              gap: { xs: 3, sm: 5 },
              mb: 2,
            }}
          >
            <Box
              component="img"
              src={portraitUrl}
              alt={t.imprint.operatorName}
              width={240}
              height={518}
              loading="lazy"
              sx={{ width: { xs: 104, sm: 124 }, height: 'auto', flexShrink: 0, display: 'block' }}
            />
            <Box>
              <Typography sx={subTitle}>{t.imprint.operatorLabel}</Typography>
              <Typography sx={{ ...prose, mb: 0 }}>
                {t.imprint.operatorName}
                <br />
                {t.imprint.operatorPlace}
              </Typography>

              <Typography sx={subTitle}>{t.imprint.contactLabel}</Typography>
              <Typography sx={{ ...prose, mb: 0 }}>
                <Link href={`mailto:${t.imprint.email}`}>
                  {t.imprint.email}
                </Link>
                <br />
                {t.imprint.linkedinLabel}:{' '}
                <Link href={t.imprint.linkedinUrl} target="_blank" rel="noopener noreferrer">
                  {t.imprint.linkedinHandle}
                </Link>
              </Typography>
            </Box>
          </Box>
          <Typography sx={{ ...prose, fontStyle: 'italic' }}>{t.imprint.disclaimer}</Typography>

          <Typography sx={subTitle}>{t.projects.heading}</Typography>
          <Typography sx={{ ...prose, mb: 0 }}>
            {t.projects.items.map((p, i) => (
              <Fragment key={p.name}>
                {i > 0 && <br />}
                {/* no noreferrer — own sites, keep the referrer for their analytics */}
                <Link href={p.url} target="_blank" rel="noopener">
                  {p.name}
                </Link>
                {' — '}
                {p.description}
              </Fragment>
            ))}
          </Typography>
        </Section>

        {/* Datenschutz */}
        <Section heading={t.privacy.heading}>
          <Typography sx={prose}>{t.privacy.intro}</Typography>

          {/* Six short paragraphs, no sub-headings: the section reads as prose
              again (author's call, 2026-09-03). The service table went with
              them — „Google Cloud in den Niederlanden, Cloudflare davor" is
              the whole of what it said. */}
          {/* The two anchors the /statistik tiles link to (statistik-seite.md
              §8.2): `zaehlung` on the paragraph that says what the visitor
              count counts, `geteilte-links` on the one that carries the share
              sentence — and the machine-read sentence beside it, so the
              machine-reader tile links here too. */}
          <Typography id={ANCHOR.shares} sx={{ ...prose, ...anchorSx }}>
            {t.privacy.data}
          </Typography>

          <Typography id={ANCHOR.counting} sx={{ ...prose, ...anchorSx }}>
            {t.privacy.analyticsBeforeLink}
            <Link href={t.privacy.analyticsUrl} target="_blank" rel="noopener noreferrer">
              {t.privacy.analyticsLinkText}
            </Link>
            {t.privacy.analyticsAfterLink}
            <Link component={RouterLink} to={paths.statistik}>
              {t.privacy.statsLinkText}
            </Link>
            {t.privacy.analyticsAfterStatsLink}
          </Typography>

          <Typography sx={prose}>{t.privacy.hosting}</Typography>
          <Typography sx={prose}>{t.privacy.basis}</Typography>
          <Typography sx={{ ...prose, mb: 0 }}>{t.privacy.rights}</Typography>
        </Section>

        {/* Quellen & Lizenzen */}
        <Section heading={t.sources.heading}>
          <Typography sx={prose}>{t.sources.geometry}</Typography>
          <Typography sx={prose}>{t.sources.fonts}</Typography>
          <Typography sx={prose}>
            {t.sources.codeBeforeLink}
            <Link href={t.sources.codeUrl} target="_blank" rel="noopener noreferrer">
              {t.sources.codeLinkText}
            </Link>
            {t.sources.codeAfterLink}
          </Typography>
          <Typography sx={{ ...prose, mb: 0 }}>{t.sources.reserved}</Typography>
        </Section>

        {/* Transparenz */}
        <Section heading={t.transparency.heading}>
          <Typography sx={{ ...prose, mb: 0 }}>{t.transparency.text}</Typography>
        </Section>

        <Typography sx={{ ...prose, mb: 0, mt: { xs: 5, md: 6 }, textAlign: 'center', fontSize: '.9rem', color: paper.sepia, fontStyle: 'italic' }}>
          {t.lastUpdated}
        </Typography>
        </Box>
      </PageContainer>
      <BackToTop />
    </PublicLayout>
  );
}
