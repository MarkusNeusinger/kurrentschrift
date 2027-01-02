// One written word, large: the ink, the path over it, what is done and what is
// missing — and the ways on from here.
//
// It reads and opens, it changes nothing itself. Drawing happens in the strip
// editor that exists already; the steps a word goes through get their own place
// in here with the next packages (the „Wort" page of the 2027-01-02 concept).

import ChevronLeftIcon from '@mui/icons-material/ChevronLeft';
import ChevronRightIcon from '@mui/icons-material/ChevronRight';
import CloseIcon from '@mui/icons-material/Close';
import FlagOutlinedIcon from '@mui/icons-material/FlagOutlined';
import {
  Box,
  Button,
  ButtonBase,
  CircularProgress,
  Dialog,
  DialogContent,
  IconButton,
  ToggleButton,
  ToggleButtonGroup,
  Typography,
  useMediaQuery,
} from '@mui/material';
import { useTheme } from '@mui/material/styles';
import { useId, type KeyboardEvent } from 'react';

import { de, fmt } from '@/locales/admin';
import { ErrorText } from '@/sections/admin/shell/ErrorText';
import { SetUpLetterButton } from '@/sections/admin/shell/SetUpLetterButton';
import { subjectStep } from '@/sections/admin/shell/shortcuts';
import { useShortcutsEnabled } from '@/sections/admin/shell/subjectNav';
import { TOUCH_TARGET } from '@/styles/hitArea';
import { garamond, paper } from '@/styles/paper';

import { canTrace, windowOf, type OwnWord } from './ownWords';
import { StepSign } from './StepSign';
import { useFassungMedia } from './useFassungMedia';
import { WordPicture, type PathLayer } from './WordPicture';
import { lettersSentence, pathSentence, sheetName } from './wordTexts';

const LAYERS: readonly PathLayer[] = ['none', 'line', 'order'];

// Below this height a word can no longer be judged, so a long one scrolls
// sideways on a narrow screen instead of shrinking further.
const MIN_PICTURE_HEIGHT = 180;

const navButton = { width: TOUCH_TARGET, height: TOUCH_TARGET } as const;

/** Another copy of the same word, small, one tap away. */
function CopyButton({ word, onOpen }: { word: OwnWord; onOpen: () => void }) {
  const t = de.admin.ownWords;
  const media = useFassungMedia(word.strip, word.fassung, true);
  return (
    <ButtonBase
      onClick={onOpen}
      aria-label={fmt(t.copyAria, { wort: word.word, bogen: sheetName(word.sheet) })}
      sx={{
        flexDirection: 'column',
        minWidth: TOUCH_TARGET,
        border: '1px solid',
        borderColor: paper.line,
        borderRadius: 1,
        px: 1,
        py: 0.5,
        bgcolor: '#fff',
        '&:hover': { borderColor: paper.viridian },
      }}
    >
      <Box sx={{ height: 52, width: 140, display: 'flex', justifyContent: 'center' }}>
        {media.url && (
          <WordPicture
            word={word}
            url={media.url}
            paths={null}
            layer="none"
            sx={{ display: 'block', width: '100%', height: '100%' }}
          />
        )}
      </Box>
      <Typography variant="caption" sx={{ color: paper.inkSoft }}>
        {sheetName(word.sheet)}
      </Typography>
    </ButtonBase>
  );
}

export function OwnWordDialog({
  word,
  hand,
  position,
  total,
  copies,
  layer,
  onLayer,
  onPrev,
  onNext,
  onOpenCopy,
  onTrace,
  onFileTask,
  onClose,
}: {
  word: OwnWord;
  hand: string;
  /** Its place among the words on the page, from 1 — or null where the filter
   * does not show it, as a link from the Korb can lead to. */
  position: number | null;
  total: number;
  /** The other copies of the same word, on any sheet. */
  copies: readonly OwnWord[];
  layer: PathLayer;
  onLayer: (layer: PathLayer) => void;
  /** Absent at either end of the page. */
  onPrev?: () => void;
  onNext?: () => void;
  onOpenCopy: (key: string) => void;
  onTrace: () => void;
  /** Absent while it is not known yet whose basket the task belongs in. */
  onFileTask?: () => void;
  onClose: () => void;
}) {
  const t = de.admin.ownWords;
  const titleId = useId();
  const media = useFassungMedia(word.strip, word.fassung, true);
  const [, , width, height] = windowOf(word);
  const drawable = word.path !== 'missing' && !word.held;
  const theme = useTheme();
  // On a phone the margins around a dialog are width the word can use.
  const compact = useMediaQuery(theme.breakpoints.down('sm'));

  // The admin's one shortcut steps to the next subject, and here that is the
  // next word. Everywhere else an open dialog silences it (`useSubjectStepper`)
  // because something else lies underneath; this dialog IS the subject.
  const shortcuts = useShortcutsEnabled();
  const onKeyDown = (event: KeyboardEvent): void => {
    const step = shortcuts ? subjectStep(event) : null;
    const go = step === -1 ? onPrev : step === 1 ? onNext : undefined;
    if (!go) return;
    event.preventDefault();
    go();
  };

  return (
    <Dialog
      open
      onClose={onClose}
      onKeyDown={onKeyDown}
      fullScreen={compact}
      fullWidth
      maxWidth="lg"
      aria-labelledby={titleId}
    >
      <Box sx={{ display: 'flex', alignItems: 'flex-start', gap: 1, px: { xs: 2, sm: 3 }, pt: 1.5 }}>
        <Box sx={{ flex: 1, minWidth: 0 }}>
          <Typography
            id={titleId}
            component="h2"
            sx={{ fontFamily: garamond, fontSize: '1.9rem', fontWeight: 600, lineHeight: 1.25, color: paper.ink }}
          >
            {word.word}
          </Typography>
          <Typography variant="caption" sx={{ color: paper.inkSoft }}>
            {fmt(t.place, { bogen: sheetName(word.sheet), strip: word.strip, fassung: word.fassung })}
          </Typography>
        </Box>
        <IconButton onClick={onClose} aria-label={t.close} sx={{ ...navButton, mr: -1 }}>
          <CloseIcon />
        </IconButton>
      </Box>

      <DialogContent sx={{ px: { xs: 2, sm: 3 }, pt: 1 }}>
        <Box sx={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', columnGap: 2, rowGap: 1, mb: 1 }}>
          {drawable && (
            <ToggleButtonGroup
              size="small"
              exclusive
              value={layer}
              aria-label={t.layerAria}
              onChange={(_, next: PathLayer | null) => next && onLayer(next)}
            >
              {LAYERS.map((one) => (
                <ToggleButton
                  key={one}
                  value={one}
                  sx={{ textTransform: 'none', px: 1.5, minHeight: TOUCH_TARGET, whiteSpace: 'nowrap' }}
                >
                  {t.layers[one]}
                </ToggleButton>
              ))}
            </ToggleButtonGroup>
          )}
          <Box sx={{ display: 'flex', alignItems: 'center', ml: 'auto' }}>
            <IconButton onClick={onPrev} disabled={!onPrev} aria-label={t.prev} sx={navButton}>
              <ChevronLeftIcon />
            </IconButton>
            {position !== null && (
              <Typography variant="caption" sx={{ color: paper.inkSoft, fontVariantNumeric: 'tabular-nums' }}>
                {fmt(t.position, { nr: position, total })}
              </Typography>
            )}
            <IconButton onClick={onNext} disabled={!onNext} aria-label={t.next} sx={navButton}>
              <ChevronRightIcon />
            </IconButton>
          </Box>
        </Box>

        <Box
          sx={{
            overflowX: 'auto',
            bgcolor: '#fff',
            border: '1px solid',
            borderColor: 'divider',
            borderRadius: 1,
            p: 1,
          }}
        >
          {media.url ? (
            <WordPicture
              word={word}
              url={media.url}
              paths={media.paths}
              layer={drawable ? layer : 'none'}
              label={fmt(t.pictureAria, { wort: word.word })}
              sx={{
                display: 'block',
                width: '100%',
                minWidth: Math.round((width / height) * MIN_PICTURE_HEIGHT),
                maxHeight: '52vh',
              }}
            />
          ) : (
            <Box sx={{ minHeight: MIN_PICTURE_HEIGHT, display: 'grid', placeItems: 'center' }}>
              {media.imageError ? (
                <Box sx={{ textAlign: 'center' }}>
                  <Typography variant="body2" component="div" role="alert">
                    <ErrorText error={media.imageError} prefix={t.pictureError} />
                  </Typography>
                  <Button onClick={media.retry} sx={{ minHeight: TOUCH_TARGET }}>
                    {de.common.boot.retry}
                  </Button>
                </Box>
              ) : (
                <CircularProgress size={24} />
              )}
            </Box>
          )}
        </Box>
        {drawable && layer === 'order' && (
          <Typography variant="caption" sx={{ display: 'block', mt: 0.5, color: paper.inkSoft }}>
            {t.orderHint}
          </Typography>
        )}
        {/* One message and one button are enough while the picture is missing
            too: trying again asks for both. */}
        {drawable && media.pathError && !media.imageError && (
          <Box sx={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', columnGap: 1, mt: 0.5 }}>
            <Typography variant="caption" component="div" role="alert" sx={{ color: 'warning.main' }}>
              <ErrorText error={media.pathError} prefix={t.pathError} />
            </Typography>
            <Button onClick={media.retry} sx={{ minHeight: TOUCH_TARGET }}>
              {de.common.boot.retry}
            </Button>
          </Box>
        )}

        {word.held ? (
          <Typography variant="body2" sx={{ mt: 2 }}>
            {t.testHint}
          </Typography>
        ) : (
          <Box component="dl" sx={{ m: 0, mt: 2, display: 'grid', gridTemplateColumns: 'auto 1fr', columnGap: 1.5, rowGap: 0.5 }}>
            <Box component="dt">
              <StepSign state={word.path} label={t.stepPath} />
            </Box>
            <Box component="dd" sx={{ m: 0 }}>
              <Typography variant="body2">{pathSentence(word)}</Typography>
              {word.missingLetters.length > 0 && (
                <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5, ml: -0.5 }}>
                  {word.missingLetters.map((key) => (
                    <SetUpLetterButton key={key} glyphKey={key} hand={hand} />
                  ))}
                </Box>
              )}
            </Box>
            <Box component="dt">
              <StepSign state={word.letters} label={t.stepLetters} />
            </Box>
            <Typography component="dd" variant="body2" sx={{ m: 0 }}>
              {lettersSentence(word)}
            </Typography>
          </Box>
        )}

        {copies.length > 0 && (
          <Box sx={{ mt: 2 }}>
            <Typography variant="caption" component="h3" sx={{ color: paper.sepia, mb: 0.5 }}>
              {t.copiesTitle}
            </Typography>
            <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
              {copies.map((copy) => (
                <CopyButton key={copy.key} word={copy} onOpen={() => onOpenCopy(copy.key)} />
              ))}
            </Box>
          </Box>
        )}

        <Box sx={{ mt: 2.5, mb: 1, display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 1 }}>
          {canTrace(word) && (
            <Button variant="outlined" onClick={onTrace} sx={{ minHeight: TOUCH_TARGET }}>
              {word.path === 'hand' ? t.traceAgain : t.trace}
            </Button>
          )}
          <Button
            variant="text"
            startIcon={<FlagOutlinedIcon />}
            onClick={onFileTask}
            disabled={!onFileTask}
            sx={{ minHeight: TOUCH_TARGET }}
          >
            {t.fileTask}
          </Button>
          {canTrace(word) && word.path === 'machine' && (
            <Typography variant="caption" sx={{ color: paper.inkSoft, flexBasis: '100%' }}>
              {t.traceHint}
            </Typography>
          )}
        </Box>
      </DialogContent>
    </Dialog>
  );
}
