// Tile 2 — Maschinenleser: verified crawler and AI assistant reads per UTC
// day (GET /stats/machine-readers, api/machine_reads_query.py; plan §4, §7).
//
// Decay (plan §7): `not_configured` (no dataset) and `unavailable` (BigQuery
// silent, no permission) → „nicht verfügbar"; an empty dataset → a strip of
// floors and „Noch keine Abrufe gezählt."; no verdict wired yet (every read
// unverified) → ONE neutral line over those reads, nothing called
// unconfirmed. The plan's „nach Anbieter: …" for that case contradicts §11 E4
// (vendors are the owner's, `GET /stats/detail`); E4 holds, so the neutral
// line rests on `totals.unverified` and names no vendor (§10 PR 5).

import { Link } from '@mui/material';
import { Link as RouterLink } from 'react-router-dom';

import { statistik } from '@/locales/de/statistik';
import { paths } from '@/routes/paths';

import { formatCount } from './format';
import { machineDayValue, readMachineReaders, type MachineReadersView } from './readers';
import { DailyTable, DayStrip, Headline, SideLine, StripPlaceholder, Tile, TileMessage } from './TileParts';
import { useTileRead } from './useTileRead';

const t = statistik;
const m = statistik.machineReaders;

export function MachineReadersTile() {
  const read = useTileRead('machine-readers', readMachineReaders);
  return (
    <Tile id="maschinenleser" title={m.title} busy={read.phase === 'loading'}>
      {read.phase === 'loading' && (
        <>
          <TileMessage>{t.loading}</TileMessage>
          <StripPlaceholder />
        </>
      )}
      {(read.phase === 'failed' || (read.phase === 'done' && read.answer.status !== 'ok')) && (
        <TileMessage>{t.unavailable}</TileMessage>
      )}
      {read.phase === 'done' && read.answer.status === 'ok' && <MachineNumbers view={read.answer.data} />}
    </Tile>
  );
}

function MachineNumbers({ view }: { view: MachineReadersView }) {
  const dates = view.points.map((p) => p.date);
  const values = view.points.map((p) => machineDayValue(p, view.neutral));
  const { totals } = view;
  const nothing = view.verified === 0 && totals.unverified === 0;
  return (
    <>
      {view.neutral ? (
        <Headline text={m.neutralHeadline} days={view.days} value={totals.unverified} />
      ) : (
        <Headline text={m.headline} days={view.days} value={view.verified} />
      )}
      {nothing && <SideLine>{m.empty}</SideLine>}
      {!view.neutral && !nothing && (
        <SideLine hint={m.audiencesHint} hintLabel={m.audiencesHintLabel}>
          {m.audiencesLead}
          {m.forPerson} {formatCount(totals.for_person)} · {m.indexTraining} {formatCount(totals.index_training)} ·{' '}
          {m.search} {formatCount(totals.search)}
        </SideLine>
      )}
      {!view.neutral && totals.unverified > 0 && (
        <SideLine hint={m.unverifiedHint} hintLabel={m.unverifiedHintLabel}>
          {m.unverifiedLine}
          {formatCount(totals.unverified)}
        </SideLine>
      )}
      <DayStrip title={m.title} dates={dates} values={values} />
      <DailyTable
        columns={
          view.neutral
            ? [{ label: m.neutral }]
            : [{ label: m.forPerson }, { label: m.indexTraining }, { label: m.search }, { label: m.unverified }]
        }
        rows={view.points.map((p) => ({
          date: p.date,
          cells: view.neutral ? [p.unverified] : [p.for_person, p.index_training, p.search, p.unverified],
        }))}
        dayNote={t.daily.daysUtc}
      />
      <SideLine>
        <Link component={RouterLink} to={`${paths.impressum}#geteilte-links`}>
          {t.howCounted}
        </Link>
      </SideLine>
    </>
  );
}
