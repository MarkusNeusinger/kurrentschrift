// Tile 1 — Besuche: engaged visitors per day of the Plausible site's time
// zone (GET /stats/visitors, api/plausible_visitors.py; plan §6, §7).
//
// Decay (plan §7): loading → reserved strip + sentence; a failed fetch or a
// foreign body → „nicht verfügbar"; no key or Plausible silent
// (`not_configured`/`unavailable`) → the same sentence plus the public
// dashboard; a day before ENGAGED_SINCE or one the engaged query missed →
// a dotted floor and „nicht gezählt", out of both sums, headline unchanged;
// the first days with small numbers are no special case (§11 E9).

import { Link } from '@mui/material';
import { Link as RouterLink } from 'react-router-dom';

import { fmt } from '@/locales';
import { statistik } from '@/locales/de/statistik';
import { paths } from '@/routes/paths';

import { formatCount, formatDayLong } from './format';
import { readVisitors, type VisitorsView } from './readers';
import { DailyTable, DayStrip, Headline, SideLine, StripPlaceholder, Tile, TileMessage } from './TileParts';
import { useTileRead } from './useTileRead';

const t = statistik;

export function VisitorsTile() {
  const read = useTileRead('visitors', readVisitors);
  return (
    <Tile id="besuche" title={t.visitors.title} busy={read.phase === 'loading'}>
      {read.phase === 'loading' && (
        <>
          <TileMessage>{t.loading}</TileMessage>
          <StripPlaceholder />
        </>
      )}
      {read.phase === 'failed' && <TileMessage>{t.unavailable}</TileMessage>}
      {read.phase === 'done' && read.answer.status !== 'ok' && (
        <TileMessage>
          {t.unavailable}{' '}
          <Link href={t.dashboardUrl} target="_blank" rel="noopener noreferrer">
            {t.visitors.unavailableLink}
          </Link>
        </TileMessage>
      )}
      {read.phase === 'done' && read.answer.status === 'ok' && <VisitorsNumbers view={read.answer.data} />}
    </Tile>
  );
}

function VisitorsNumbers({ view }: { view: VisitorsView }) {
  const dates = view.points.map((p) => p.date);
  const engaged = view.points.map((p) => p.engaged);
  return (
    <>
      <Headline text={t.visitors.headline} days={view.days} value={view.totals.engaged} />
      <SideLine
        hint={view.engagedSince ? fmt(t.visitors.allHint, { since: formatDayLong(view.engagedSince) }) : undefined}
        hintLabel={t.visitors.allHintLabel}
      >
        {t.visitors.allLine}
        {formatCount(view.totals.visitors)}
      </SideLine>
      <DayStrip title={t.visitors.title} dates={dates} values={engaged} />
      <DailyTable
        columns={[{ label: t.visitors.engaged }, { label: t.visitors.all }]}
        // A day's visitors stand even where the ten seconds were not counted:
        // they were counted. Only the two SUMS leave such days out (the hint
        // on the side line says so).
        rows={view.points.map((p) => ({ date: p.date, cells: [p.engaged, p.visitors] }))}
        dayNote={view.timezone ? fmt(t.daily.daysZone, { zone: view.timezone }) : t.daily.daysUtc}
      />
      <SideLine>
        <Link component={RouterLink} to={`${paths.impressum}#zaehlung`}>
          {t.howCounted}
        </Link>
      </SideLine>
    </>
  );
}
