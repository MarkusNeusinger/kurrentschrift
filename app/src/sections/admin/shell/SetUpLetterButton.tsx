// The way to a letter the Vorlage still owes a written word.
//
// It is the Vorlage of the HAND's script, and that need not be the open one:
// the pages about a hand stand beside any Vorlage. So the button opens the
// right one first — a Sütterlin „y" set up in the Kurrent plate would leave the
// word blocked and put a wrong letter into the other script.

import { Button } from '@mui/material';
import { Link as RouterLink } from 'react-router-dom';

import { useAdmin } from '@/context/adminState';
import { de, fmt } from '@/locales/admin';
import { lettersUrl, textForKey } from '@/sections/admin/shell/focus';
import { TOUCH_TARGET } from '@/styles/hitArea';

export function SetUpLetterButton({ glyphKey, hand }: { glyphKey: string; hand: string }) {
  const { sourceId, ownVorlage, switchSource } = useAdmin();
  return (
    <Button
      size="small"
      component={RouterLink}
      to={lettersUrl(glyphKey, hand)}
      // Not before it is known where the letter belongs.
      disabled={ownVorlage === null}
      onClick={() => {
        if (ownVorlage !== null && ownVorlage.id !== sourceId) switchSource(ownVorlage.id);
      }}
      sx={{ minHeight: TOUCH_TARGET }}
    >
      {fmt(de.admin.eigenhand.nachfahren.tafelFehltAction, { key: textForKey(glyphKey) || glyphKey })}
    </Button>
  );
}
