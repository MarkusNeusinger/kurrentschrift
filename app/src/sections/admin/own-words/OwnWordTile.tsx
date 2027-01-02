// One written word on the start page: its picture, the word, and the two signs
// that say what has been done to it. The whole tile is one button.

import { Box, ButtonBase, Typography } from '@mui/material';
import { useRef } from 'react';

import { de } from '@/locales/admin';
import { useNearViewport } from '@/sections/admin/eigenhand/useNearViewport';
import { cardSurface, garamond, paper } from '@/styles/paper';

import { tileColumns, type OwnWord } from './ownWords';
import { StepSign } from './StepSign';
import { useFassungMedia } from './useFassungMedia';
import { WordPicture } from './WordPicture';
import { sheetName, tileLabel } from './wordTexts';

/** What the heading above a tile leaves for the tile to say. Under „Bogen 1" it
 * is the word, under „Garten" the sheet, under „Einmal geschrieben" both. */
export type TileTitle = 'word' | 'sheet' | 'both';

export function OwnWordTile({
  word,
  showPath,
  title,
  onOpen,
  rowProps,
}: {
  word: OwnWord;
  showPath: boolean;
  title: TileTitle;
  onOpen: () => void;
  /** This tile's place in the page's one tab stop (`useRovingList`). */
  rowProps: Record<string, string>;
}) {
  const t = de.admin.ownWords;
  const ref = useRef<HTMLDivElement | null>(null);
  const near = useNearViewport(ref);
  const media = useFassungMedia(word.strip, word.fassung, near);
  const sheet = (
    <Typography variant="caption" component="span" sx={{ color: paper.inkSoft, whiteSpace: 'nowrap' }}>
      {sheetName(word.sheet)}
    </Typography>
  );

  return (
    <Box ref={ref} {...rowProps} sx={{ minWidth: 0, gridColumn: `span ${tileColumns(word)}` }}>
      <ButtonBase
        onClick={onOpen}
        aria-label={tileLabel(word)}
        sx={{
          display: 'block',
          width: '100%',
          height: '100%',
          textAlign: 'left',
          border: '1px solid',
          borderColor: paper.line,
          borderRadius: 1,
          overflow: 'hidden',
          bgcolor: cardSurface,
          transition: 'border-color .2s',
          '&:hover': { borderColor: paper.viridian },
        }}
      >
        {/* White like every work surface (design-system.md §2), and as tall
            before the picture arrives as after, so nothing below it jumps. */}
        <Box
          sx={{
            height: { xs: 92, sm: 120 },
            bgcolor: '#fff',
            borderBottom: '1px solid',
            borderColor: 'divider',
            p: 0.5,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          {media.url ? (
            <WordPicture
              word={word}
              url={media.url}
              paths={media.paths}
              layer={showPath ? 'line' : 'none'}
              sx={{ display: 'block', width: '100%', height: '100%' }}
            />
          ) : (
            media.imageError && (
              <Typography variant="caption" sx={{ color: 'warning.main', px: 1 }}>
                {t.pictureError}
              </Typography>
            )
          )}
        </Box>
        <Box sx={{ px: 1.25, pt: 0.75, pb: 1 }}>
          {title === 'sheet' ? (
            sheet
          ) : (
            <Box component="span" sx={{ display: 'flex', flexWrap: 'wrap', alignItems: 'baseline', columnGap: 1 }}>
              <Typography
                component="span"
                sx={{
                  fontFamily: garamond,
                  fontSize: '1.25rem',
                  fontWeight: 600,
                  lineHeight: 1.3,
                  color: paper.ink,
                  overflowWrap: 'anywhere',
                }}
              >
                {word.word}
              </Typography>
              {title === 'both' && sheet}
            </Box>
          )}
          {word.held ? (
            <Typography variant="caption" component="span" sx={{ color: paper.inkSoft }}>
              {t.filters.test}
            </Typography>
          ) : (
            <Box component="span" sx={{ display: 'flex', flexWrap: 'wrap', columnGap: 1.5, rowGap: 0.25 }}>
              <StepSign state={word.path} label={t.stepPath} />
              <StepSign state={word.letters} label={t.stepLettersShort} />
            </Box>
          )}
          {/* Bare ink under the sign for a path would read as „there is none". */}
          {showPath && word.path !== 'missing' && media.pathError && !media.imageError && (
            <Typography variant="caption" component="span" sx={{ display: 'block', color: 'warning.main' }}>
              {t.pathErrorShort}
            </Typography>
          )}
        </Box>
      </ButtonBase>
    </Box>
  );
}
