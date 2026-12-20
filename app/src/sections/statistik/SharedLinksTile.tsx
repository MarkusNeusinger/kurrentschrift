// Tile 3 — Geteilte Links: preview images fetched by messengers and social
// networks per UTC day (GET /stats/shared-links, api/shared_links.py; plan §5,
// §7). A fetch is not a share — one service caches the preview, another
// fetches it several times —, so the headline says „Vorschau-Abrufe".
//
// Decay (plan §7): the table missing (`unavailable`) or no database
// (`not_configured`) → „nicht verfügbar"; `ok` with nothing → floors and
// „Im Zeitraum noch nicht geteilt.". The verified fetches are the main
// number; the unverified stand beside it and are never added in (a forged
// fetch moves only them).

import { fmt } from '@/locales';
import { statistik } from '@/locales/de/statistik';

import { formatCount } from './format';
import { readSharedLinks, type SharedLinksView } from './readers';
import { DailyTable, DayStrip, Headline, HowCounted, SideLine, StripPlaceholder, Tile, TileMessage } from './TileParts';
import { useTileRead } from './useTileRead';

const t = statistik;
const s = statistik.sharedLinks;

const platformName = (key: string): string => s.platforms[key] ?? key;
const pageName = (key: string, route: string): string => s.pages[key] ?? (route || key);

/** „Telegram 3 (1 ohne Bestätigung)" — the unverified beside an entry, never in its number. */
const entry = (name: string, verified: number, unverified: number): string =>
  `${name} ${formatCount(verified)}${unverified > 0 ? ` (${fmt(s.alsoUnverified, { n: formatCount(unverified) })})` : ''}`;

export function SharedLinksTile() {
  const read = useTileRead('shared-links', readSharedLinks);
  return (
    <Tile id="geteilt" title={s.title} busy={read.phase === 'loading'}>
      {read.phase === 'loading' && (
        <>
          <TileMessage>{t.loading}</TileMessage>
          <StripPlaceholder />
        </>
      )}
      {(read.phase === 'failed' || (read.phase === 'done' && read.answer.status !== 'ok')) && (
        <TileMessage>{t.unavailable}</TileMessage>
      )}
      {read.phase === 'done' && read.answer.status === 'ok' && <SharedNumbers view={read.answer.data} />}
    </Tile>
  );
}

function SharedNumbers({ view }: { view: SharedLinksView }) {
  const dates = view.daily.map((d) => d.date);
  const nothing = view.verified === 0 && view.unverified === 0;
  return (
    <>
      <Headline text={s.headline} days={view.days} value={view.verified} />
      {nothing && <SideLine>{s.empty}</SideLine>}
      {view.platforms.length > 0 && (
        <SideLine>
          {s.platformsLead}
          {view.platforms.map((p) => entry(platformName(p.platform), p.verified, p.unverified)).join(' · ')}
        </SideLine>
      )}
      {view.pages.length > 0 && (
        <SideLine>
          {s.pagesLead}
          {view.pages.map((p) => entry(pageName(p.page, p.route), p.verified, p.unverified)).join(' · ')}
        </SideLine>
      )}
      {view.unverified > 0 && (
        <SideLine hint={s.unverifiedHint} hintLabel={s.unverifiedHintLabel}>
          {s.unverifiedLine}
          {formatCount(view.unverified)}
        </SideLine>
      )}
      <DayStrip title={s.title} dates={dates} values={view.daily.map((d) => d.verified)} />
      <DailyTable
        columns={[{ label: s.verified }, { label: s.unverified }]}
        rows={view.daily.map((d) => ({ date: d.date, cells: [d.verified, d.unverified] }))}
        dayNote={t.daily.daysUtc}
      />
      <HowCounted anchor="geteilte-links" />
    </>
  );
}
