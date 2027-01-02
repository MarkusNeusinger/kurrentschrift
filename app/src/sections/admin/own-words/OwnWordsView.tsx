// The admin's start page: every word the author wrote and scanned, as a
// picture, with a sign for each thing that has been done to it.
//
// It answers the one question that nothing answered before — what is only a
// word, what has a proposal, what did I draw myself — at a glance and without a
// Vorlage: the page belongs to a hand. The Bögen beside it keep the numbers,
// the printer and the lists behind the measurements.
//
// What is on screen lives in the address: the filter, the order and the open
// word. So a Korb row opens its word here, a reload stays where it was, and the
// phone's back key closes the word instead of leaving the page.

import { Alert, Box, Button, CircularProgress, FormControlLabel, Switch, ToggleButton, ToggleButtonGroup, Typography } from '@mui/material';
import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link as RouterLink, useLocation, useNavigate, useSearchParams } from 'react-router-dom';

import { useAdmin } from '@/context/adminState';
import { getEigenhandStrips } from '@/lib/api';
import type { EigenhandStrip } from '@/lib/api';
import { de } from '@/locales/admin';
import { paths } from '@/routes/paths';
import { StripTraceEditor } from '@/sections/admin/eigenhand/StripTraceEditor';
import type { StripTraceTarget } from '@/sections/admin/eigenhand/stripBoxRows';
import { useEigenhandPfadBoxes } from '@/sections/admin/eigenhand/useEigenhandPfadBoxes';
import { apiErrorText, type ApiErrorText } from '@/sections/admin/shell/apiErrorText';
import { ErrorText } from '@/sections/admin/shell/ErrorText';
import {
  FOCUS_PARAMS,
  eigenhandUrl,
  readHandFocus,
  readOwnWordFocus,
  readStripBoxSpecimen,
  stripBoxSpecimen,
} from '@/sections/admin/shell/focus';
import { HandNotice, HandPicker } from '@/sections/admin/shell/HandScope';
import { useFileMark } from '@/sections/admin/shell/korbState';
import { ViewHeader } from '@/sections/admin/shell/Panel';
import { FilterChipRow } from '@/sections/admin/shell/WorkList';
import { TOUCH_TARGET } from '@/styles/hitArea';
import { paper } from '@/styles/paper';

import { OwnWordDialog } from './OwnWordDialog';
import { OwnWordGrid } from './OwnWordGrid';
import {
  GROUPINGS,
  WORD_FILTERS,
  buildOwnWords,
  filterCounts,
  groupWords,
  readFilter,
  readGrouping,
  withOwnWordsParam,
  withWord,
  withoutWord,
  type Grouping,
  type OwnWord,
  type WordFilter,
} from './ownWords';
import { StepLegend } from './StepSign';
import { FassungMediaCtx, useFassungMediaStore } from './useFassungMedia';
import type { PathLayer } from './WordPicture';

/** Where the words of a hand are on their strips. Read once: a new scan
 * arrives through a terminal, and the page is reloaded after that anyway. */
function useStripListing(hand: string): { strips: EigenhandStrip[] | null; error: ApiErrorText | null } {
  const [strips, setStrips] = useState<EigenhandStrip[] | null>(null);
  const [error, setError] = useState<ApiErrorText | null>(null);
  useEffect(() => {
    let cancelled = false;
    getEigenhandStrips(hand, {}, { retries: 3 })
      .then((list) => !cancelled && setStrips(list.strips))
      .catch((err: unknown) => !cancelled && setError(apiErrorText(err)));
    return () => {
      cancelled = true;
    };
  }, [hand]);
  return { strips, error };
}

const traceTarget = (word: OwnWord): StripTraceTarget => ({
  key: word.key,
  strip: word.strip,
  fassung: word.fassung,
  boxIndex: word.boxIndex,
  word: word.word,
  absetzerSoll: word.absetzerSoll,
});

export function OwnWordsView() {
  const t = de.admin.ownWords;
  const { ownHandId, ownHandChoices, setHand } = useAdmin();
  const navigate = useNavigate();
  const location = useLocation();
  const [params, setParams] = useSearchParams();

  // A link names the hand of its word, and every hand has a strip of that
  // number: the page switches to it before it shows anything, and then takes it
  // out of the address, so that the picker is not overruled afterwards.
  const linked = readHandFocus(params);
  const switching = linked !== null && ownHandChoices.includes(linked);
  useEffect(() => {
    if (!switching) return;
    if (linked !== ownHandId) setHand(linked);
    const next = new URLSearchParams(params);
    next.delete(FOCUS_PARAMS.hand);
    setParams(next, { replace: true, state: location.state });
  }, [switching, linked, ownHandId, setHand, params, setParams, location.state]);

  return (
    <Box sx={{ p: { xs: 2, md: 3 } }}>
      <ViewHeader title={t.title} intro={t.intro} />
      {ownHandChoices.length > 1 && (
        <Box sx={{ mb: 2 }}>
          {/* The filter and the open word belong to the hand just left. */}
          <HandPicker onPicked={() => navigate(paths.admin.root, { replace: true })} />
        </Box>
      )}
      <HandNotice />
      {/* Keyed by hand: pictures, lists and the open word of one never stand
          under the other's name. */}
      {ownHandId !== null && !switching && <OwnWords key={ownHandId} hand={ownHandId} />}
    </Box>
  );
}

function OwnWords({ hand }: { hand: string }) {
  const t = de.admin.ownWords;
  const media = useFassungMediaStore(hand);
  const { strips, error: stripsError } = useStripListing(hand);
  const { fassungen, error: stateError, reload } = useEigenhandPfadBoxes(hand);
  const [params, setParams] = useSearchParams();
  const navigate = useNavigate();
  const location = useLocation();
  const fileMark = useFileMark();
  const { ownVorlage } = useAdmin();
  const [showPath, setShowPath] = useState(true);
  const [layer, setLayer] = useState<PathLayer>('line');
  // The ONE word being drawn, never the whole page as a queue: a saved path
  // replaces the machine's proposal, and that is said in the dialog of each
  // word — „weiter" in the editor would walk past it.
  const [tracing, setTracing] = useState<StripTraceTarget | null>(null);

  const filter = readFilter(params);
  const grouping = readGrouping(params);
  const words = useMemo(
    () => (strips && fassungen ? buildOwnWords(hand, strips, fassungen) : null),
    [hand, strips, fassungen],
  );
  const counts = useMemo(() => filterCounts(words ?? []), [words]);
  const groups = useMemo(() => groupWords(words ?? [], grouping, filter), [words, grouping, filter]);

  const focus = readOwnWordFocus(params);
  const focusKey = focus && stripBoxSpecimen(focus.strip, focus.fassung, focus.box);
  const open = focusKey === null ? null : (words?.find((word) => word.key === focusKey) ?? null);

  // The order ‹ › walks: the one that was on screen when the dialog came up. A
  // path saved from it takes its word out of „Vorschlag", and in the live list
  // that word would then stand nowhere — with no way on to the next.
  const [walk, setWalk] = useState<readonly string[] | null>(null);
  if (open !== null && walk === null) setWalk(groups.flatMap((group) => group.words.map((word) => word.key)));
  if (focusKey === null && walk !== null) setWalk(null);
  const order = walk ?? [];
  const index = open ? order.indexOf(open.key) : -1;

  // Opening a word is a step the back key can take back; walking from word to
  // word is not, or closing would mean going back through all of them.
  const bare = withoutWord(params).toString();
  const openWord = useCallback(
    (key: string): void => {
      const search = withWord(new URLSearchParams(bare), key).toString();
      void navigate({ search }, { state: { openedHere: true } });
    },
    [navigate, bare],
  );
  const openedHere = (location.state as { openedHere?: boolean } | null)?.openedHere === true;
  const stepTo = (key: string): void => setParams(withWord(params, key), { replace: true, state: location.state });
  const closeWord = (): void => {
    if (openedHere) void navigate(-1);
    else setParams(withoutWord(params), { replace: true });
  };

  const error = stripsError ?? (fassungen === null ? stateError : null);
  if (error) {
    return (
      <Alert
        severity="warning"
        action={
          <Button color="inherit" onClick={() => window.location.reload()} sx={{ minHeight: TOUCH_TARGET }}>
            {de.common.boot.retry}
          </Button>
        }
      >
        <ErrorText error={error} prefix={t.loadError} />
      </Alert>
    );
  }
  if (words === null) {
    return (
      <Box role="status" sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
        <CircularProgress size={18} />
        <Typography variant="body2" sx={{ color: paper.inkSoft }}>
          {t.loading}
        </Typography>
      </Box>
    );
  }
  if (words.length === 0) {
    return (
      <Box>
        <Typography variant="body1" sx={{ mb: 1 }}>
          {t.empty}
        </Typography>
        <Button component={RouterLink} to={eigenhandUrl()} variant="outlined" sx={{ minHeight: TOUCH_TARGET }}>
          {t.emptyAction}
        </Button>
      </Box>
    );
  }

  return (
    <FassungMediaCtx.Provider value={media}>
      {stateError && (
        <Alert severity="warning" sx={{ mb: 2 }}>
          <ErrorText error={stateError} prefix={t.refreshError} />
        </Alert>
      )}
      {focusKey !== null && open === null && (
        <Alert
          severity="info"
          sx={{ mb: 2 }}
          action={
            <Button color="inherit" onClick={closeWord} sx={{ minHeight: TOUCH_TARGET }}>
              {t.close}
            </Button>
          }
        >
          {t.notFound}
        </Alert>
      )}

      <Box sx={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', columnGap: 3, rowGap: 1.25, mb: 1 }}>
        <FilterChipRow
          label={t.filterAria}
          // One of them is always on, so a click only ever moves it. „Test"
          // stands there only while there is one.
          chips={WORD_FILTERS.filter((token) => token !== 'test' || counts.test > 0 || filter === 'test').map(
            (token) => ({ token, label: t.filters[token], count: counts[token], active: token === filter }),
          )}
          onToggle={(token) => setParams(withOwnWordsParam(params, 'filter', token as WordFilter), { replace: true })}
        />
        <Box sx={{ ml: { lg: 'auto' } }}>
          <StepLegend />
        </Box>
      </Box>
      <Box sx={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', columnGap: 2, rowGap: 0.5, mb: 2 }}>
        <ToggleButtonGroup
          size="small"
          exclusive
          value={grouping}
          aria-label={t.groupingAria}
          onChange={(_, next: Grouping | null) =>
            next && setParams(withOwnWordsParam(params, 'grouping', next), { replace: true })
          }
        >
          {GROUPINGS.map((one) => (
            <ToggleButton
              key={one}
              value={one}
              sx={{ textTransform: 'none', px: 1.5, minHeight: TOUCH_TARGET, whiteSpace: 'nowrap' }}
            >
              {t.groupings[one]}
            </ToggleButton>
          ))}
        </ToggleButtonGroup>
        <FormControlLabel
          sx={{ mr: 0, minHeight: TOUCH_TARGET }}
          control={<Switch checked={showPath} onChange={(event) => setShowPath(event.target.checked)} />}
          label={t.showPath}
          slotProps={{ typography: { variant: 'body2' } }}
        />
      </Box>

      {groups.length === 0 && (
        <Box>
          <Typography variant="body1" sx={{ mb: 1 }}>
            {t.filteredEmpty}
          </Typography>
          <Button
            variant="outlined"
            onClick={() => setParams(withOwnWordsParam(params, 'filter', WORD_FILTERS[0]), { replace: true })}
            sx={{ minHeight: TOUCH_TARGET }}
          >
            {t.filteredReset}
          </Button>
        </Box>
      )}
      <OwnWordGrid groups={groups} grouping={grouping} showPath={showPath} onOpen={openWord} />

      {open && (
        <OwnWordDialog
          word={open}
          hand={hand}
          position={index < 0 ? null : index + 1}
          total={order.length}
          copies={words.filter((word) => word.word === open.word && word.key !== open.key)}
          layer={layer}
          onLayer={setLayer}
          onPrev={index > 0 ? () => stepTo(order[index - 1]) : undefined}
          onNext={index >= 0 && index + 1 < order.length ? () => stepTo(order[index + 1]) : undefined}
          onOpenCopy={stepTo}
          onTrace={() => setTracing(traceTarget(open))}
          onFileTask={
            ownVorlage === null
              ? undefined
              : () =>
                  fileMark(
                    {
                      target: { kind: 'word', word: open.word },
                      specimen: { kind: 'strip', id: open.key, word: open.word },
                    },
                    ownVorlage,
                  )
          }
          onClose={closeWord}
        />
      )}
      {tracing && (
        <StripTraceEditor
          key={tracing.key}
          open
          hand={hand}
          targets={[tracing]}
          startKey={tracing.key}
          onClose={() => setTracing(null)}
          onSaved={(key) => {
            reload();
            const saved = readStripBoxSpecimen(key);
            if (saved) media.refreshPaths(saved.strip, saved.fassung);
          }}
        />
      )}
    </FassungMediaCtx.Provider>
  );
}
