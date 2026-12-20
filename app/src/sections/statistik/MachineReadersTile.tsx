// Tile 2 — Maschinenleser: verified crawler and AI assistant reads per UTC
// day (GET /stats/machine-readers, api/machine_reads_query.py; plan §4, §7).
//
// Decay (plan §7): `not_configured` (no dataset) and `unavailable` (BigQuery
// silent, no permission) → „nicht verfügbar"; an empty dataset → a strip of
// floors and „Noch keine Abrufe gezählt.". The main number is ALWAYS the
// verified sum of the three audiences the public query counts; the unverified
// reads stand on a line of their own, worded as the claim they are. There is
// no neutral „no verdict yet" mode: the verdict was wired together with the
// first machine-read line (PR 3), so no window of the data lacks it, and the
// vendors stay the owner's (§11 E4).

import { statistik } from '@/locales/de/statistik';

import { formatCount } from './format';
import { machineDayValue, readMachineReaders, type MachineReadersView } from './readers';
import { DailyTable, DayStrip, Headline, HowCounted, SideLine, StripPlaceholder, Tile, TileMessage } from './TileParts';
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
  const { totals } = view;
  return (
    <>
      <Headline text={m.headline} days={view.days} value={view.verified} />
      {view.verified === 0 && totals.unverified === 0 && <SideLine>{m.empty}</SideLine>}
      {view.verified > 0 && (
        <SideLine hint={m.audiencesHint} hintLabel={m.audiencesHintLabel}>
          {m.audiencesLead}
          {m.forPerson} {formatCount(totals.for_person)} · {m.indexTraining} {formatCount(totals.index_training)} ·{' '}
          {m.search} {formatCount(totals.search)}
        </SideLine>
      )}
      {totals.unverified > 0 && (
        <SideLine hint={m.unverifiedHint} hintLabel={m.unverifiedHintLabel}>
          {m.unverifiedLine}
          {formatCount(totals.unverified)}
        </SideLine>
      )}
      <DayStrip title={m.title} dates={dates} values={view.points.map(machineDayValue)} />
      <DailyTable
        columns={[
          { label: m.columns.forPerson },
          { label: m.columns.indexTraining },
          { label: m.columns.search },
          { label: m.unverified },
        ]}
        rows={view.points.map((p) => ({ date: p.date, cells: [p.for_person, p.index_training, p.search, p.unverified] }))}
        dayNote={t.daily.daysUtc}
      />
      {/* The machine-read sentence stands in the same Impressum paragraph as the share sentence. */}
      <HowCounted anchor="geteilte-links" />
    </>
  );
}
