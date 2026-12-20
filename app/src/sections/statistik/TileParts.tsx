// The parts the three /statistik tiles share: the card, the headline with its
// number, a side line with its one InfoHint, the day strip and the collapsible
// „Tageswerte" table. Layout only; the words are in locales/de/statistik.ts.
//
// Plan §7 + design-system §9: the strip is a picture with ONE accessible name
// (no bar is focusable, no number lives in a tooltip), the numbers per day are
// visible text in the table, the table's opener is a native <details> summary
// with a 44-px target and the site's focus ring.

import type { ReactNode } from 'react';
import { Box, Link, Table, TableBody, TableCell, TableHead, TableRow, Typography } from '@mui/material';
import { Link as RouterLink } from 'react-router-dom';

import { InfoHint } from '@/components/InfoHint';
import { fmt } from '@/locales';
import { statistik } from '@/locales/de/statistik';
import { paths } from '@/routes/paths';
import { focusRingSx } from '@/styles/focusRing';
import { hitArea, TOUCH_TARGET } from '@/styles/hitArea';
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

/**
 * „<what> · Summe der letzten 28 Tage · N" — the tile's main number, last, in
 * ink. `note` qualifies the window („an 3 von 28 Tagen gezählt"); a `value`
 * of null is a sum that does not exist and reads „nicht gezählt".
 */
export function Headline({ text, days, value, note }: { text: string; days: number; value: number | null; note?: string }) {
  return (
    <Typography variant="body1" sx={{ color: paper.inkSoft }}>
      {text} · {fmt(t.windowSum, { days })}
      {note ? `, ${note}` : ''} ·{' '}
      <Box component="strong" sx={{ color: paper.ink, fontWeight: 600 }}>
        {value === null ? t.visitors.notCounted : formatCount(value)}
      </Box>
    </Typography>
  );
}

/**
 * A secondary line under the headline, with at most ONE InfoHint
 * (design-system §9.4). A line WITH a hint is padded to 44 px, so two such
 * lines in a row keep their InfoHints' 44-px hit areas apart (§9.3: where
 * neighbours stand close, the element grows, not its hit area).
 */
export function SideLine({
  children,
  hint,
  hintLabel,
  spaced = false,
}: {
  children: ReactNode;
  hint?: string;
  hintLabel?: string;
  /** Extra room above — for a line with a hit-area link right under the Tageswerte opener. */
  spaced?: boolean;
}) {
  return (
    <Typography
      variant="body2"
      sx={{ color: paper.sepia, mt: spaced ? 1.5 : hint ? 0 : 0.75, ...(hint ? { py: `${(TOUCH_TARGET - 27) / 2}px` } : {}) }}
    >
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

/**
 * The tile's last line: the Impressum paragraph that says how it counts. A
 * link standing alone, not in running text, so it owes the 44-px floor like
 * the footer links (design-system §9.3) — `hitArea()`, with room above so its
 * hit area stays clear of the Tageswerte opener.
 */
export function HowCounted({ anchor }: { anchor: 'zaehlung' | 'geteilte-links' }) {
  return (
    <SideLine spaced>
      <Link component={RouterLink} to={`${paths.impressum}#${anchor}`} sx={hitArea()}>
        {t.howCounted}
      </Link>
    </SideLine>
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
 * the strip, the days as the answer names them (never the browser's clock),
 * and a caption that says whose days they are. No row is called „heute": a
 * kept answer can still be yesterday's window for a while after midnight
 * (api/stats_cache.py), so the last day is shown by its date alone.
 */
export function DailyTable({ columns, rows, dayNote }: { columns: readonly DailyColumn[]; rows: readonly DailyRow[]; dayNote: string }) {
  if (rows.length === 0) return null;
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
      {/* Five columns (the machine readers) must fit a 390-px phone without a
          scroll box: tighter cells under `sm`, and the German column heads
          may hyphenate (the document is lang="de"). */}
      <Table
        size="small"
        sx={{
          mt: 0.5,
          '& td, & th': { px: { xs: 0.5, sm: 1 }, borderColor: paper.line },
          '& thead th': { hyphens: 'auto', overflowWrap: 'break-word' },
        }}
      >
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
          {rows.map((r) => (
            <TableRow key={r.date}>
              <TableCell component="th" scope="row" sx={{ color: paper.inkSoft, fontWeight: 400, whiteSpace: 'nowrap' }}>
                {formatDayShort(r.date)}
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
