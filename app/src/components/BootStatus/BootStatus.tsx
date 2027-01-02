// BootStatus — boot state (loading spinner / load error) shared by the public
// quiz/tafel and the admin's Vorlage area.
//
// A centered block WITHOUT its own <main>/background: every consumer renders it
// inside a layout that owns the paper atmosphere, the <main> landmark and the
// header, so the navigation stays usable during a cold-start boot or an error
// instead of vanishing with the page chrome. The admin used to have a second,
// page-filling look for the time its whole shell waited for the chart; since
// 2027-01-02 only the Vorlage area waits, and it waits inside the shell.
//
// „Erneut versuchen" measured 125.6×36.5 until 2026-09-19 — under the §9.3
// floor, and it is the only control on the screen when it appears. No route
// sweep had ever reached it: a boot error needs a failing API, which is
// precisely the state no standing check runs in. Found by sweeping the admin
// routes against a deliberately tokenless dev server.

import { Box, Button, CircularProgress, Typography } from '@mui/material';
import type { ReactNode } from 'react';

import { TOUCH_TARGET } from '@/styles/hitArea';

interface BootStatusProps {
  variant: 'loading' | 'error';
  title?: string;
  message?: ReactNode;
  onRetry?: () => void;
  retryLabel?: string;
}

export function BootStatus({ variant, title, message, onRetry, retryLabel }: BootStatusProps) {
  return (
    <Box
      sx={{
        // Tall enough to read as the page body between header and footer, but
        // no viewport-filling block — the surrounding layout owns those.
        minHeight: '55vh',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        textAlign: 'center',
        p: 4,
      }}
    >
      {variant === 'error' ? (
        <>
          <Typography variant="h6" gutterBottom>
            {title}
          </Typography>
          <Typography color="textSecondary" sx={{ mb: 2 }}>
            {message}
          </Typography>
          {onRetry && (
            <Button variant="outlined" onClick={onRetry} sx={{ minHeight: TOUCH_TARGET }}>
              {retryLabel}
            </Button>
          )}
        </>
      ) : (
        <>
          <CircularProgress />
          <Typography color="textSecondary" sx={{ mt: 2 }}>
            {message}
          </Typography>
        </>
      )}
    </Box>
  );
}
