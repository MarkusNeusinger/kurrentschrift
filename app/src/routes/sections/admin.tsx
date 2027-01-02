import { Navigate, Outlet, type RouteObject } from 'react-router-dom';

import { AdminProvider } from '@/context/AdminContext';
import { AdminRouteError } from '@/routes/AdminRouteError';
import { paths } from '@/routes/paths';
import { ReleaseReloadGuard } from '@/routes/ReleaseReloadGuard';
import { RELEASE_OWNER_HANDLE } from '@/routes/staleChunk';
// The `lazy()` wrappers live in adminPages.tsx so this file exports route data
// and nothing else — see the comment there.
import {
  AdminLayout,
  EigenhandPage,
  JoinsPage,
  LegacyEditRedirect,
  LettersPage,
  OwnWordsPage,
  StartPage,
  VorlageLayout,
  WordsPage,
} from '@/routes/sections/adminPages';

export const adminRoutes: RouteObject[] = [
  {
    // AdminProvider scoped here so its boot load (getSource/getBboxes/getGlyphs,
    // which can hit a Cloud Run cold start) only runs for admin routes — the
    // public pages stay fully client-side.
    path: paths.admin.root,
    element: (
      <AdminProvider>
        <AdminLayout />
      </AdminProvider>
    ),
    children: [
      {
        // A pathless layer whose job is the error boundary: a view that fails
        // renders AdminRouteError in the layout's outlet, so the header and
        // the providers' loaded state stay — the root boundary above would
        // unmount the whole admin. A failure of the layout itself (its own
        // chunk, the header, the providers) still goes to the root boundary,
        // RouteError.
        //
        // Because this boundary catches below RootBoundary, the layer also
        // owns the reload guard's release (ReleaseReloadGuard.tsx): its guard
        // sits in the element a failure replaces, so only a view that rendered
        // ends a reload episode, and the handle tells the root's guard to
        // stand down here.
        handle: RELEASE_OWNER_HANDLE,
        element: (
          <>
            <ReleaseReloadGuard owner />
            <Outlet />
          </>
        ),
        errorElement: <AdminRouteError />,
        children: [
          // The entry is the author's own written words. Like the Bögen beside
          // it, it belongs to a HAND and waits for no Vorlage.
          { index: true, element: <OwnWordsPage /> },
          { path: 'eigenhand', element: <EigenhandPage /> },
          // Everything that belongs to exactly one teaching chart, behind one
          // pathless frame that holds the switch between its parts and waits
          // for the chart to load.
          {
            element: <VorlageLayout />,
            children: [
              { path: 'vorlage', element: <StartPage /> },
              { path: 'buchstaben', element: <LettersPage /> },
              { path: 'uebergaenge', element: <JoinsPage /> },
              { path: 'woerter', element: <WordsPage /> },
            ],
          },
          // Retired URLs → the view that absorbed each of them, so older
          // bookmarks, notes and work-item links keep working. The chart editor
          // and the Diagnose modal live inside the Buchstaben view now; the
          // Belege list and the Werkbank spine became the Tafelwörter view; the
          // pair matrix became the Übergänge view.
          { path: 'chart', element: <Navigate to={paths.admin.letters} replace /> },
          { path: 'vergleich', element: <Navigate to={paths.admin.letters} replace /> },
          { path: 'paare', element: <Navigate to={paths.admin.joins} replace /> },
          { path: 'belege', element: <Navigate to={paths.admin.words} replace /> },
          { path: 'werkbank', element: <Navigate to={paths.admin.words} replace /> },
          // The one retired URL that names a subject — it keeps it (`?g=`).
          { path: 'edit/:glyphKey', element: <LegacyEditRedirect /> },
        ],
      },
    ],
  },
];
