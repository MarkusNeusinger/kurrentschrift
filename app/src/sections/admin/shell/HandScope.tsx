// What the two pages about a hand — the written words and the Bögen — have in
// common: the picker for WHICH hand, and what stands there while there is none.
//
// The hand itself is admin state (context/AdminContext.tsx, `ownHandId`); these
// are the only two places it is changed, and they offer every hand the server
// knows, of any script.

import { Alert, Box, Button, CircularProgress, MenuItem, TextField, Typography } from '@mui/material';

import { useAdmin } from '@/context/adminState';
import { de, fmt, styleLabel } from '@/locales/admin';
import { TerminalCommand } from '@/sections/admin/eigenhand/TerminalCommand';
import { apiErrorText } from '@/sections/admin/shell/apiErrorText';
import { ErrorText } from '@/sections/admin/shell/ErrorText';
import { TOUCH_TARGET } from '@/styles/hitArea';
import { paper } from '@/styles/paper';

/** The hand picker. `onPicked` runs after the scope changed, for what the page
 * in front of it has to drop — its filters, its open word. */
export function HandPicker({ onPicked }: { onPicked?: () => void }) {
  const { ownHandId, ownHandChoices, setHand } = useAdmin();
  return (
    <TextField
      select
      size="small"
      label={de.admin.eigenhand.hand}
      value={ownHandId ?? ''}
      // No free-text fallback: a hand is created by its setup, never by typing
      // an id into this field, and the list is the authoritative set of picks.
      disabled={!ownHandChoices.length}
      onChange={(event) => {
        setHand(event.target.value);
        onPicked?.();
      }}
      sx={{ minWidth: '14rem' }}
    >
      {ownHandChoices.map((id) => (
        <MenuItem key={id} value={id}>
          {id}
        </MenuItem>
      ))}
    </TextField>
  );
}

/**
 * Why no hand is in front of the reader — or nothing, where one is.
 *
 * Four answers that used to look alike: the reads failed, they are still out,
 * there is no hand yet, or there are several and none was picked. An empty page
 * for any of them would read as „you have written nothing".
 *
 * `offerVorlageSetup` adds a fifth on the Bögen page: a hand is open, but the
 * VORLAGE's script has none. That is the one way to a second script, so the
 * page sheets are printed on says how its hand begins.
 */
export function HandNotice({ offerVorlageSetup = false }: { offerVorlageSetup?: boolean }) {
  const { ownHandId, ownHandChoices, handChoices, handsLoaded, handsError, waking, source, loadError } = useAdmin();
  const t = de.admin.eigenhand;

  // The two reads behind the picker are admin-gated and a 401 is not retried,
  // so their failure is permanent — and until it is named, a disabled picker
  // looks exactly like „there is no hand".
  if (handsError !== null) {
    return (
      <Alert
        severity="warning"
        sx={{ mb: 3 }}
        action={
          <Button color="inherit" onClick={() => window.location.reload()} sx={{ minHeight: TOUCH_TARGET }}>
            {de.common.boot.retry}
          </Button>
        }
      >
        <ErrorText error={apiErrorText(handsError)} prefix={t.handsError} />
      </Alert>
    );
  }

  // With several hands the answer can hang on the Vorlage, which may still be
  // on its way (`resolveOwnHand`).
  const undecided = ownHandId === null && ownHandChoices.length > 1 && source === null && loadError === null;
  if (!handsLoaded || undecided) {
    return (
      <Box role="status" sx={{ display: 'flex', alignItems: 'center', gap: 1.5, mb: 3 }}>
        <CircularProgress size={18} />
        <Typography variant="body2" sx={{ color: paper.inkSoft }}>
          {waking ? de.common.boot.apiColdStart : t.handsLoading}
        </Typography>
      </Box>
    );
  }

  // It names the command, not the printer: a hand is minted by its setup, which
  // writes the server record the picker reads.
  const noneForVorlage = source !== null && handChoices.length === 0;
  if (!ownHandChoices.length || (offerVorlageSetup && noneForVorlage)) {
    return (
      <Box sx={{ mb: 3 }}>
        <TerminalCommand
          lead={source ? fmt(t.noHandsForStyle, { schrift: styleLabel(source.style_id) }) : t.noHands}
          command={fmt(t.noHandsCommand, { style: source?.style_id ?? '<stil>' })}
        />
      </Box>
    );
  }

  if (ownHandId !== null) return null;
  return (
    <Typography variant="body2" role="status" sx={{ mb: 3, color: paper.inkSoft }}>
      {t.handChoose}
    </Typography>
  );
}
