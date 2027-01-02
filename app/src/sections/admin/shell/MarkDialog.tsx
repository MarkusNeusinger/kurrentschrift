// Filing one Auftrag (optimierungs-werkbank.md §4/§5). For a LETTER the dialog
// asks the one pre-sort question the doctrine puts on the human — "does the
// letter look wrong on its own too?": yes means the chart ductus is the
// problem, which is the author's own ground truth and belongs in the wizard,
// not in the basket; no means it only breaks inside words, which is algorithm
// territory (Laufform / fit / join grammar / placement) and gets filed. Every
// other triage step stays the working session's duty, not the admin's.
//
// The specimen reference is optional: a complaint about a FREELY TYPED
// combination or word is exactly as legitimate as one about a harvested
// occurrence — the engine writes any text, so any text can look wrong — and
// then there simply is no plate to point at. The row says so instead of
// inventing a reference.

import {
  Alert,
  Box,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  TextField,
  Typography,
} from '@mui/material';
import { useState } from 'react';

import { createWorkItem } from '@/lib/api';
import type { SourceOut } from '@/lib/api';
import { de, fmt, styleLabel } from '@/locales/admin';

import { landmarkNoteHead, landmarkRowLabel, penaltyNoteHead, targetLabel, workItemBodyOf, type Mark } from './model';

// The pre-sort question points at the letter's own chart form. It is only
// answerable where that form is visible or one click away — which it is
// everywhere in the redesigned admin, since the Buchstaben view shows the Tafel
// crop beside the written form.

interface Props {
  mark: Mark;
  sourceId: string;
  // The Vorlage whose basket this goes into, where that is not the open one —
  // the item would otherwise vanish from every list in sight without a word.
  otherVorlage?: SourceOut;
  onClose: () => void;
  onFiled: () => void;
  // "Yes, it is wrong on its own" — straight into the wizard, nothing filed.
  onOpenWizard: (glyphKey: string) => void;
}

export function MarkDialog({ mark, sourceId, otherVorlage, onClose, onFiled, onOpenWizard }: Props) {
  const t = de.admin.werkbank;
  // Only the letter level has the pre-sort question; pair and word marks are
  // always complaints about generated output and go straight to the note. So
  // does a deduction from the Abzugs-Linse, although it files as a letter
  // item: the lens shows the letter on its own, so „does it look wrong on its
  // own?" would always be answered yes and route every flag to the wizard —
  // the Entlastungsregel says the author does not have to diagnose the stage.
  const [presorted, setPresorted] = useState(mark.target.kind !== 'letter');
  const [note, setNote] = useState('');
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(false);

  const submit = () => {
    setSaving(true);
    setError(false);
    createWorkItem(sourceId, workItemBodyOf(mark, note.trim()))
      .then(() => {
        onFiled();
        onClose();
      })
      .catch(() => {
        setSaving(false);
        setError(true);
      });
  };

  return (
    <Dialog open onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>{t.dialogTitle}</DialogTitle>
      <DialogContent>
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1.5, pt: 0.5 }}>
          <Typography variant="body2">
            <strong>{`${t.dialogTarget}: `}</strong>
            {targetLabel(mark.target)}
            <Typography component="span" variant="caption" color="textSecondary">
              {/* A landmark is read on a STORED ROW, so „frei eingetippt" would
                  be a lie about where it came from — it names the row instead. */}
              {mark.target.kind === 'landmark'
                ? ` · ${landmarkRowLabel(mark.target.variant)}`
                : mark.target.kind === 'penalty'
                  ? ` · ${landmarkRowLabel(0)}`
                  : mark.specimen
                    ? ` · ${t.dialogSeenIn} ${mark.specimen.word} (${mark.specimen.id})`
                    : ` · ${t.dialogNoSpecimen}`}
            </Typography>
          </Typography>

          {otherVorlage && (
            <Typography variant="caption" color="textSecondary">
              {fmt(t.dialogOtherVorlage, { style: styleLabel(otherVorlage.style_id), id: otherVorlage.id })}
            </Typography>
          )}

          {/* The measured numbers the lens will file with the item, shown
              before it is filed — the author should see what the row will
              carry, not trust that something useful travels. */}
          {(mark.target.kind === 'landmark' || mark.target.kind === 'penalty') && (
            <Typography
              variant="caption"
              color="textSecondary"
              sx={{ display: 'block', whiteSpace: 'pre-line', fontVariantNumeric: 'tabular-nums' }}
            >
              {mark.target.kind === 'landmark' ? landmarkNoteHead(mark.target) : penaltyNoteHead(mark.target)}
            </Typography>
          )}

          {!presorted && mark.target.kind === 'letter' ? (
            <>
              <Typography variant="body2">{t.presortQuestion}</Typography>
              <Typography variant="caption" color="textSecondary">
                {t.presortHint}
              </Typography>
              <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                <Button
                  variant="outlined"
                  onClick={() => {
                    onOpenWizard(mark.target.kind === 'letter' ? mark.target.glyphKey : '');
                    onClose();
                  }}
                >
                  {t.presortYes}
                </Button>
                <Button variant="contained" onClick={() => setPresorted(true)}>
                  {t.presortNo}
                </Button>
              </Box>
            </>
          ) : (
            <>
              <TextField
                multiline
                minRows={2}
                size="small"
                label={t.noteLabel}
                value={note}
                onChange={(e) => setNote(e.target.value)}
              />
              {error && <Alert severity="error">{t.submitFailed}</Alert>}
            </>
          )}
        </Box>
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>{t.cancel}</Button>
        {presorted && (
          <Button variant="contained" onClick={submit} disabled={saving}>
            {t.submit}
          </Button>
        )}
      </DialogActions>
    </Dialog>
  );
}

