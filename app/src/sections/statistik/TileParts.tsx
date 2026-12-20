// The parts the three /statistik tiles share: the card, the headline with its
// number, a side line with its one InfoHint, the day strip and the collapsible
// „Tageswerte" table. Layout only; the words are in locales/de/statistik.ts.
//
// Plan §7 + design-system §9: the strip is a picture with ONE accessible name
// (no bar is focusable, no number lives in a tooltip), the numbers per day are
// visible text in the table, the table's opener is a native <details> summary
// with a 44-px target and the site's focus ring.

import type { ReactNode } from 'react';
import { Box, Table, TableBody, TableCell, TableHead, TableRow, Typography } from '@mui/material';

import { InfoHint } from '@/components/InfoHint';
import { fmt } from '@/locales';
import { statistik } from '@/locales/de/statistik';
import { focusRingSx } from '@/styles/focusRing';
import { TOUCH_TARGET } from '@/styles/hitArea';
import { display, paper } from '@/styles/paper';

import { formatCount, formatDayNumeric, formatDayShort } from './format';
import { STRIP, STRIP_FLOOR_PX, STRIP_HEIGHT, STRIP_MIN_BAR_PX, stripLabel, stripMarks, type StripMark } from './strip';

const t = statistik;

/** The card of one tile: `paper.hi` + hairline (design-system §5), titled by its h2. */
export function Tile({ id, title, busy, children }: { id: string; title: string; busy: boolean; children: ReactNode }) {
  const headingId = `${id}-titel`;
  return (
    <Box
      component="section"
      id={id}
      aria-labelledby={headingId}
      aria-busy={busy}
      sx={{ bgcolor: paper.hi, border: `1px solid ${paper.line}`, borderRadius: '3px', p: { xs: 2.5, md: 3.5 } }}
    >
      <Typography
        id={headingId}
        component="h2"
        variant="h4"
        sx={{ fontFamily: display, fontWeight: 600, color: paper.ink, mb: 1.25 }}
      >
        {title}
      </Typography>
      {children}
    </Box>
  );
}

/** „<what> · Summe der letzten 28 Tage · N" — the tile's main number, last, in ink. */
export function Headline({ text, days, value }: { text: string; days: number; value: number }) {
  return (
    <Typography variant="body1" sx={{ color: paper.inkSoft }}>
      {text} · {fmt(t.windowSum, { days })} ·{' '}
      <Box component="strong" sx={{ color: paper.ink, fontWeight: 600 }}>
        {formatCount(value)}
      </Box>
    </Typography>
  );
}

/** A secondary line under the headline, with at most ONE InfoHint (design-system §9.4). */
export function SideLine({ children, hint, hintLabel }: { children: ReactNode; hint?: string; hintLabel?: string }) {
  return (
    <Typography variant="body2" sx={{ color: paper.sepia, mt: 0.75 }}>
      {children}
      {hint && (
        <>
          {' '}
          <InfoHint label={hintLabel}>{hint}</InfoHint>
        </>
      )}
    </Typography>
  );
}

/** A sentence instead of numbers: loading, unavailable, nothing yet. */
export function TileMessage({ children }: { children: ReactNode }) {
  return (
    <Typography variant="body1" sx={{ color: paper.inkSoft }}>
      {children}
    </Typography>
  );
}

const markSx = (mark: StripMark) => {
  switch (mark.kind) {
    case 'bar':
      return { height: `max(${STRIP_MIN_BAR_PX}px, ${(mark.share * 100).toFixed(2)}%)`, bgcolor: STRIP.bar };
    case 'floor':
      return { height: STRIP_FLOOR_PX, bgcolor: STRIP.floor };
    case 'not-counted':
      return { height: 0, borderBottom: `${STRIP_FLOOR_PX}px dotted ${STRIP.floor}` };
  }
};

/**
 * The day strip. `values` null = not counted. The marks are aria-hidden
 * boxes inside ONE `role="img"`; the first and last day stand under it as a
 * visual axis (also hidden: the name carries the range).
 */
export function DayStrip({
  title,
  dates,
  values,
}: {
  title: string;
  dates: readonly string[];
  values: readonly (number | null)[];
}) {
  const marks = stripMarks(values);
  return (
    <Box sx={{ mt: 2 }}>
      <Box
        role="img"
        aria-label={stripLabel(title, dates, values)}
        data-strip
        sx={{ display: 'flex', alignItems: 'flex-end', gap: { xs: '1px', sm: '3px' }, height: STRIP_HEIGHT }}
      >
        {marks.map((mark, i) => (
          <Box key={dates[i] ?? i} data-mark={mark.kind} sx={{ flex: '1 1 0', minWidth: 0, ...markSx(mark) }} />
        ))}
      </Box>
      {dates.length > 0 && (
        <Box aria-hidden="true" sx={{ display: 'flex', justifyContent: 'space-between', mt: 0.5 }}>
          <Typography variant="caption" sx={{ color: paper.sepia }}>
            {formatDayNumeric(dates[0])}
          </Typography>
          <Typography variant="caption" sx={{ color: paper.sepia }}>
            {formatDayNumeric(dates[dates.length - 1])}
          </Typography>
        </Box>
      )}
    </Box>
  );
}

/** What a loading tile reserves: the strip's height, so nothing jumps when the numbers come. */
export function StripPlaceholder() {
  return <Box aria-hidden="true" sx={{ mt: 2, height: STRIP_HEIGHT + 26 }} />;
}

export type DailyColumn = { label: string };
export type DailyRow = { date: string; cells: readonly (number | null)[] };

/**
 * The collapsible „Tageswerte": every day's numbers as text, oldest first like
 * the strip, the last row marked „heute" (the answer's last day, never the
 * browser's), and a caption that says whose days they are.
 */
export function DailyTable({ columns, rows, dayNote }: { columns: readonly DailyColumn[]; rows: readonly DailyRow[]; dayNote: string }) {
  if (rows.length === 0) return null;
  const last = rows.length - 1;
  return (
    <Box component="details" sx={{ mt: 1.5 }}>
      <Box
        component="summary"
        sx={[
          {
            display: 'list-item',
            width: 'fit-content',
            minHeight: TOUCH_TARGET,
            lineHeight: `${TOUCH_TARGET}px`,
            cursor: 'pointer',
            typography: 'body2',
            color: paper.viridianText,
            borderRadius: '2px',
          },
          focusRingSx,
        ]}
      >
        {t.daily.summary}
      </Box>
      <Table size="small" sx={{ mt: 0.5, '& td, & th': { px: 1, borderColor: paper.line } }}>
        <Box component="caption" sx={{ captionSide: 'top', textAlign: 'left', px: '0 !important', pt: 0, color: paper.sepia, typography: 'caption' }}>
          {dayNote}
        </Box>
        <TableHead>
          <TableRow>
            <TableCell component="th" scope="col" sx={{ color: paper.ink, fontWeight: 600 }}>
              {t.daily.day}
            </TableCell>
            {columns.map((c) => (
              <TableCell key={c.label} component="th" scope="col" align="right" sx={{ color: paper.ink, fontWeight: 600 }}>
                {c.label}
              </TableCell>
            ))}
          </TableRow>
        </TableHead>
        <TableBody>
          {rows.map((r, i) => (
            <TableRow key={r.date}>
              <TableCell component="th" scope="row" sx={{ color: paper.inkSoft, fontWeight: 400, whiteSpace: 'nowrap' }}>
                {formatDayShort(r.date)}
                {i === last && ` · ${t.daily.today}`}
              </TableCell>
              {r.cells.map((v, j) => (
                <TableCell
                  key={columns[j]?.label ?? j}
                  align="right"
                  sx={{ color: v === null ? paper.sepia : paper.inkSoft, fontVariantNumeric: 'tabular-nums' }}
                >
                  {v === null ? t.daily.notCounted : formatCount(v)}
                </TableCell>
              ))}
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </Box>
  );
}
