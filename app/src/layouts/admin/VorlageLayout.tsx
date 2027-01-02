// The frame of the „Vorlage" area: one row that says which part of the chart's
// world is open, over the picker and its three views.
//
// It also holds the gate that used to stand in front of the WHOLE admin. The
// three views read the chart's boxes and templates the moment they mount, so
// they wait for the source; the written words and the Bögen belong to a hand
// and never needed it — waiting there cost every visit to the start page a
// round of plate reads first.

import { Box, ToggleButton, ToggleButtonGroup } from '@mui/material';
import { Link as RouterLink, Outlet, useLocation } from 'react-router-dom';

import { BootStatus } from '@/components/BootStatus';
import { useAdmin } from '@/context/adminState';
import { de } from '@/locales/admin';
import { paths } from '@/routes/paths';
import { TOUCH_TARGET } from '@/styles/hitArea';

const VIEWS = [
  { to: paths.admin.vorlage, label: de.admin.shell.viewPicker },
  { to: paths.admin.letters, label: de.admin.shell.viewLetters },
  { to: paths.admin.joins, label: de.admin.shell.viewJoins },
  { to: paths.admin.words, label: de.admin.shell.viewWords },
] as const;

export function VorlageLayout() {
  const { source, loadError, waking } = useAdmin();
  const { pathname } = useLocation();
  const open = VIEWS.find((view) => pathname.startsWith(view.to))?.to ?? null;

  return (
    <>
      <Box
        component="nav"
        aria-label={de.admin.shell.vorlageNavAria}
        // The views below carry their own padding, so this row only sets the
        // side gutter and its own distance to the header. It scrolls inside
        // itself on the narrowest phones instead of widening the page.
        sx={{ px: { xs: 2, md: 3 }, pt: 2, overflowX: 'auto', flexShrink: 0 }}
      >
        {/* The repo's link row (EigenhandView): real links in a toggle group,
            `aria-current` for the open one and `aria-pressed` taken off again,
            because an <a> may not carry it. */}
        <ToggleButtonGroup size="small" exclusive value={open}>
          {VIEWS.map((view) => (
            <ToggleButton
              key={view.to}
              value={view.to}
              component={RouterLink}
              to={view.to}
              aria-current={view.to === open ? 'page' : undefined}
              aria-pressed={undefined}
              sx={{ textTransform: 'none', px: { xs: 1.25, sm: 1.5 }, minHeight: TOUCH_TARGET, whiteSpace: 'nowrap' }}
            >
              {view.label}
            </ToggleButton>
          ))}
        </ToggleButtonGroup>
      </Box>

      {loadError ? (
        <BootStatus
          variant="error"
          title={de.common.boot.apiUnreachable}
          message={
            <>
              {loadError} {de.common.boot.apiUnreachableDevHint}{' '}
              <code>uv run uvicorn api.main:app --reload --port 8000</code>.
            </>
          }
          onRetry={() => window.location.reload()}
          retryLabel={de.common.boot.retry}
        />
      ) : source ? (
        <Outlet />
      ) : (
        <BootStatus
          variant="loading"
          message={waking ? de.common.boot.apiColdStart : de.common.boot.loadingSource}
        />
      )}
    </>
  );
}
