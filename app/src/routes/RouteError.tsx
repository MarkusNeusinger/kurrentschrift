// The router's error surface for the public site (the root route's
// errorElement). Its main real-world trigger is a lazy chunk that a deploy
// replaced while a tab was open; the recovery from that — one automatic reload
// per address — lives in staleChunk.ts and is shared with the workbench's own
// surface, AdminRouteError.
//
// What a visitor sees, by case:
//   * a thrown 404 response → the real 404 page, so a bad deep link ends on the
//     page that offers a way out (counted as a pageview under the address that
//     was asked for, like every page — see VisitTracker);
//   * a stale chunk, reload under way → one calm sentence;
//   * a stale chunk the reload did not cure, or no storage to guard a reload
//     with → the stale text: a new version is out, reload;
//   * anything else → the unexpected text: something broke, a reload is only
//     worth a try.
// All three keep the public chrome — header, one <main>, the footer with the
// Impressum link — and the two pages add an h1 and a way home, like the 404: an
// error page is a dead end, and a dead end is where a visitor needs those most.
// Until 2026-12-10 it was a bare sheet with an h5, one sentence for both cases
// and the raw English exception printed under it. The exception now reaches the
// console only, where React and React Router already log every error a route
// boundary catches; logging it here too would print it a third time.
import { Component, type ReactNode } from 'react';

import { Box, Button, Typography } from '@mui/material';
import { isRouteErrorResponse, useRouteError } from 'react-router-dom';

import { PageContainer } from '@/components/PageContainer';
import { PageHeader } from '@/components/PageHeader';
import { PaperBackground } from '@/components/PaperBackground';
import { usePageMeta } from '@/hooks/usePageMeta';
import { VisitTracker } from '@/lib/analytics/VisitTracker';
import { PublicLayout } from '@/layouts/public/PublicLayout';
import { de } from '@/locales';
// Eager, not lazy: the failure this boundary exists for IS a failing lazy
// import — a code-split fallback could fail the same way.
import { NotFoundPage } from '@/pages/NotFoundPage';
import { paths } from '@/routes/paths';
import { ReloadButton, ReloadingNotice } from '@/routes/RouteErrorControls';
import { useStaleChunkReload } from '@/routes/staleChunk';
import { TOUCH_TARGET } from '@/styles/hitArea';
import { paper } from '@/styles/paper';

// If the chrome itself throws (a bug in header or footer), the error page must
// still be a page: without this the second error escapes the router's last
// boundary and React empties the whole tab. The fallback is the same message on
// bare paper; it uses no router API, so it renders whatever broke.
class ChromeGuard extends Component<{ children: ReactNode; fallback: ReactNode }, { failed: boolean }> {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  render() {
    return this.state.failed ? this.props.fallback : this.props.children;
  }
}

function Message({ stale }: { stale: boolean }) {
  const t = de.common.routeError;
  const copy = stale ? t.stale : t.unexpected;
  return (
    <>
      {/* An alert, not a focus move: after a client-side navigation the
          failure replaces the page under the keyboard, and a screen reader
          would otherwise learn nothing. Announcing title and body leaves focus
          alone — no programmatic focus on a heading, which would need its own
          ring rule (design-system §9.1). AdminRouteError does the same. */}
      <Box role="alert">
        <PageHeader title={copy.title}>
          <Typography variant="body1" sx={{ color: paper.inkSoft }}>
            {copy.body}
          </Typography>
        </PageHeader>
      </Box>
      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 2 }}>
        <ReloadButton />
        {/* A document navigation, not a client-side one: after a stale chunk
            the tab still runs the old bundle, and only a fresh load of the
            start page replaces it. The plain href also keeps this message free
            of router APIs, which the bare fallback relies on. */}
        <Button href={paths.home} sx={{ minHeight: TOUCH_TARGET }}>
          {t.toHome}
        </Button>
      </Box>
    </>
  );
}

function RouteErrorPage({ stale, reloading }: { stale: boolean; reloading: boolean }) {
  usePageMeta(de.seo.routeError);
  // The 55vh floor lets a two-line message read as the page body between
  // header and footer instead of pulling the footer up under it — the same
  // floor the boot screens inside PublicLayout use (BootStatus).
  const content = (
    <PageContainer sx={{ pt: { xs: 4, md: 6 }, minHeight: '55vh' }}>
      {reloading ? <ReloadingNotice /> : <Message stale={stale} />}
    </PageContainer>
  );
  return (
    <ChromeGuard fallback={<PaperBackground>{content}</PaperBackground>}>
      <PublicLayout>{content}</PublicLayout>
    </ChromeGuard>
  );
}

export function RouteError() {
  const error = useRouteError();
  // Before the 404 branch because hooks run unconditionally; a 404 response is
  // never a chunk error, so the guard stays inert for it.
  const { stale, reloading } = useStaleChunkReload(error);
  // This surface replaces RootBoundary, so it carries the visit count in its
  // place: an error page and a 404 are pageviews under the address asked for.
  // Not while the stale-chunk reload is under way: the reloaded document
  // counts the address itself, and counting it here too would double it.
  return (
    <>
      {isRouteErrorResponse(error) && error.status === 404 ? (
        <NotFoundPage />
      ) : (
        <RouteErrorPage stale={stale} reloading={reloading} />
      )}
      {!reloading && <VisitTracker />}
    </>
  );
}
