// The wall of tiles: the groups with their headings, and the words in them.
//
// On its own and memoised, because the open word lives in the address. Every
// step of the dialog in front is a new address and re-renders the page, and a
// wall of a few hundred pictures rebuilt behind it would cost a tablet a second
// per tap. Nothing the wall shows changes with the open word.

import { Box, Typography } from '@mui/material';
import { memo } from 'react';

import { useRovingList } from '@/hooks/useRovingList';
import { de, fmt } from '@/locales/admin';
import { display, paper } from '@/styles/paper';

import { OwnWordTile } from './OwnWordTile';
import { tileColumns, type Grouping, type WordGroup } from './ownWords';
import { sheetName } from './wordTexts';

// How many tiles stand side by side. A fixed number per window width instead of
// `auto-fill`, because the groups of „Nach Wort" have to know it: each is as
// wide as its copies need, so several words share a line, and never wider than
// the page.
const COLUMNS = { xs: 2, sm: 3, md: 4, lg: 5, xl: 6 } as const;
const GAP = { xs: 1, sm: 2 } as const;

const perWidth = (value: (count: number) => string): Record<string, string> =>
  Object.fromEntries(Object.entries(COLUMNS).map(([width, count]) => [width, value(count)]));

/** The heading of a group and the count beside it. */
function groupTexts(group: WordGroup, grouping: Grouping): { title: string; note: string } {
  const t = de.admin.ownWords;
  const shown = group.words.length;
  if (grouping === 'wort' && group.subject !== null) {
    return {
      title: group.subject,
      note:
        shown === group.total
          ? fmt(t.copiesMany, { n: group.total })
          : fmt(t.copiesSome, { n: group.total, shown }),
    };
  }
  const count =
    shown < group.total
      ? fmt(t.wordsSome, { n: shown, total: group.total })
      : shown === 1
        ? t.wordsOne
        : fmt(t.wordsMany, { n: shown });
  return group.subject === null ? { title: t.singleTitle, note: count } : { title: sheetName(group.subject), note: count };
}

export const OwnWordGrid = memo(function OwnWordGrid({
  groups,
  grouping,
  showPath,
  onOpen,
}: {
  groups: readonly WordGroup[];
  grouping: Grouping;
  showPath: boolean;
  /** Has to stay the same function while a word is open, or `memo` is no use. */
  onOpen: (key: string) => void;
}) {
  const roving = useRovingList({ orientation: 'horizontal', label: de.admin.ownWords.listAria });
  return (
    <Box
      {...roving.containerProps}
      sx={{
        display: 'grid',
        columnGap: GAP,
        rowGap: 3,
        gridTemplateColumns: perWidth((count) => `repeat(${count}, minmax(0, 1fr))`),
      }}
    >
      {groups.map((group) => {
        const { title, note } = groupTexts(group, grouping);
        const ownLine = grouping === 'bogen' || group.subject === null;
        const needed = group.words.reduce((sum, word) => sum + tileColumns(word), 0);
        const span = (count: number): number => (ownLine ? count : Math.min(needed, count));
        return (
          <Box
            key={group.key}
            component="section"
            sx={{ minWidth: 0, gridColumn: perWidth((count) => `span ${span(count)}`) }}
          >
            <Box sx={{ display: 'flex', flexWrap: 'wrap', alignItems: 'baseline', columnGap: 1.5, mb: 1 }}>
              <Typography
                component="h2"
                variant="h6"
                sx={{ fontFamily: display, fontWeight: 600, color: paper.ink, fontVariantNumeric: 'lining-nums' }}
              >
                {title}
              </Typography>
              <Typography variant="caption" sx={{ color: paper.inkSoft }}>
                {note}
              </Typography>
            </Box>
            <Box
              sx={{
                display: 'grid',
                gap: GAP,
                gridTemplateColumns: perWidth((count) => `repeat(${span(count)}, minmax(0, 1fr))`),
              }}
            >
              {group.words.map((word) => (
                <OwnWordTile
                  key={word.key}
                  word={word}
                  showPath={showPath}
                  title={grouping === 'bogen' ? 'word' : group.subject === null ? 'both' : 'sheet'}
                  onOpen={() => onOpen(word.key)}
                  rowProps={roving.rowProps(word.key)}
                />
              ))}
            </Box>
          </Box>
        );
      })}
    </Box>
  );
});
