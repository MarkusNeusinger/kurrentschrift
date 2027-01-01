// The Tintentreue-Verteilung: in how many word boxes of this hand the Bahn
// follows the ink, partly follows it or does not, and how many nothing has
// judged.
//
// It reads the one hand-wide box read the Nachfahr-Liste and the gallery read
// (`useEigenhandPfadBoxes`) and counts it with a pure helper
// (`tintentreueDistribution.ts`); nothing is judged here. The step words come
// from the server and are shown untranslated, the colour comes from the ONE
// chip that colours a step (`AmpelChip.tsx`), and every count stands beside its
// word, so hue is never the only channel (design-system §2).
//
// Links go into the Nachfahr-Liste only where an existing list axis selects
// EXACTLY the counted boxes — the list deliberately has no axis per step, and
// a superset behind a number would contradict the number. Where there is none,
// the panel's closing link opens the list in its Schwere order, which puts the
// red boxes first anyway.

import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material';
import { useMemo, useState } from 'react';
import { Link as RouterLink } from 'react-router-dom';

import { InfoHint } from '@/components/InfoHint';
import { de, fmt } from '@/locales/admin';
import { StepChip } from '@/sections/admin/eigenhand/AmpelChip';
import {
  DISTRIBUTION_STEPS,
  listLinkUrl,
  tintentreueDistribution,
  type Group,
  type Reason,
} from '@/sections/admin/eigenhand/tintentreueDistribution';
import { useEigenhandPfadBoxes } from '@/sections/admin/eigenhand/useEigenhandPfadBoxes';
import { ErrorText } from '@/sections/admin/shell/ErrorText';
import { Panel } from '@/sections/admin/shell/Panel';
import { eigenhandUrl } from '@/sections/admin/shell/focus';
import { TOUCH_TARGET } from '@/styles/hitArea';
import { paper } from '@/styles/paper';

const percent = (count: number, total: number): string =>
  total === 0 ? '0' : Math.round((count / total) * 100).toString();

const inflected = (forms: { one: string; many: string }, count: number): string =>
  fmt(count === 1 ? forms.one : forms.many, { count });

/** „ · davon 1 von Hand gezeichnet", or nothing where no Bahn was drawn. */
const drawnNote = ({ drawn }: Group): string =>
  drawn === 0 ? '' : fmt(de.admin.eigenhand.tintentreueDistribution.drawn, { count: drawn });

const reasonName = (reason: Reason): string =>
  reason.unmeasuredDrawings
    ? fmt(de.admin.eigenhand.tintentreueDistribution.unmeasured, { name: reason.name })
    : reason.name;

function GroupLink({ group, name }: { group: Group; name: string }) {
  const t = de.admin.eigenhand.tintentreueDistribution;
  if (!group.link) return null;
  return (
    <Button
      size="small"
      component={RouterLink}
      to={listLinkUrl(group.link)}
      aria-label={fmt(t.linkAria, { name, boxes: inflected(t.boxes, group.count) })}
      sx={{ minHeight: TOUCH_TARGET, textTransform: 'none', flexShrink: 0 }}
    >
      {t.link}
    </Button>
  );
}

export function TintentreuePanel({ hand }: { hand: string }) {
  const t = de.admin.eigenhand.tintentreueDistribution;
  const { fassungen, error } = useEigenhandPfadBoxes(hand);
  const distribution = useMemo(() => (fassungen === null ? null : tintentreueDistribution(fassungen)), [fassungen]);
  const [perFassung, setPerFassung] = useState(false);

  // „vorläufig" belongs in the head, where it qualifies every number below —
  // and it is stated as long as ANY counted box was graded under borrowed
  // bounds, never inferred from the calibration the plan expects.
  const actions =
    distribution && distribution.provisional !== null ? (
      <Stack direction="row" spacing={0.5} sx={{ alignItems: 'center' }}>
        {distribution.provisional && (
          <Typography variant="caption" sx={{ color: paper.ink, fontWeight: 600 }}>
            {t.provisional}
          </Typography>
        )}
        <InfoHint title={t.thresholdsTitle} label={t.thresholdsAria}>
          <Stack spacing={0.75}>
            <Typography variant="body2">
              {distribution.thresholdDates.length === 1
                ? fmt(t.thresholdDate, { date: distribution.thresholdDates[0] })
                : fmt(t.thresholdDates, { dates: distribution.thresholdDates.join(', ') })}
            </Typography>
            {distribution.provisional && (
              <Typography variant="body2">{de.admin.eigenhand.nachfahren.ampelVorlaeufigHint}</Typography>
            )}
            <Typography variant="body2">{t.oneHand}</Typography>
          </Stack>
        </InfoHint>
      </Stack>
    ) : undefined;

  return (
    <Panel title={t.title} caption={t.caption} actions={actions}>
      {error && fassungen === null ? (
        <Alert severity="warning">
          <ErrorText error={error} prefix={t.loadError} />
        </Alert>
      ) : distribution === null ? (
        <Stack direction="row" spacing={1} sx={{ alignItems: 'center' }}>
          <CircularProgress size={16} />
          <Typography variant="body2" sx={{ color: paper.inkSoft }}>
            {t.loading}
          </Typography>
        </Stack>
      ) : distribution.boxes === 0 ? (
        // Nothing to count is said as such: four zeroes would read as „the
        // hand is written and nothing follows".
        <Typography variant="body2" sx={{ color: paper.ink }}>
          {distribution.fassungen === 0 ? t.emptyNoStrips : t.emptyNoBoxes}
        </Typography>
      ) : (
        <Stack spacing={2}>
          <Typography variant="body2" sx={{ color: paper.ink }}>
            {fmt(t.summary, {
              boxes: inflected(t.boxes, distribution.boxes),
              fassungen: inflected(t.fassungen, distribution.fassungen),
              judged: distribution.judged,
            })}
          </Typography>
          {distribution.judged === 0 && (
            <Typography variant="body2" sx={{ color: paper.inkSoft }}>
              {t.nothingJudged} {de.admin.eigenhand.nachfahren.notRankedHint}
            </Typography>
          )}

          <Box component="ul" sx={{ m: 0, p: 0, listStyle: 'none', display: 'grid', gap: 1.5 }}>
            {distribution.steps.map((row) => (
              <Box component="li" key={row.step}>
                {/* `gap`, not Stack's margins: on a phone the count wraps below
                    its chip and would keep the margin as an indent. */}
                <Box sx={{ display: 'flex', alignItems: 'center', flexWrap: 'wrap', columnGap: 1.5, rowGap: 0.5 }}>
                  <StepChip step={row.step} />
                  <Typography variant="body2" sx={{ color: paper.ink, fontVariantNumeric: 'tabular-nums' }}>
                    {fmt(t.count, {
                      boxes: inflected(t.boxes, row.count),
                      share: percent(row.count, distribution.boxes),
                    })}
                    {drawnNote(row)}
                  </Typography>
                  <GroupLink group={row} name={row.name} />
                </Box>
                {/* „folgt" carries one reason, „nichts fällt auf", and listing
                    it would only repeat the step. The other three name WHY:
                    the sensor that decided a measured step, or the grey state's
                    own reason. */}
                {row.step !== 'folgt' && row.reasons.length > 0 && (
                  <Box sx={{ mt: 0.5, pl: 1 }}>
                    <Typography variant="caption" sx={{ display: 'block', color: paper.inkSoft }}>
                      {row.step === 'nicht beurteilt' ? t.greyReasons : t.decidedBy}
                    </Typography>
                    <Box component="ul" sx={{ m: 0, pl: 2.5, display: 'grid', gap: 0.25 }}>
                      {row.reasons.map((reason) => (
                        <Box
                          component="li"
                          key={reason.name}
                          sx={{ display: 'flex', alignItems: 'center', gap: 1, flexWrap: 'wrap' }}
                        >
                          <Typography variant="body2" sx={{ color: paper.ink, fontVariantNumeric: 'tabular-nums' }}>
                            {fmt(t.reason, { name: reasonName(reason), count: reason.count })}
                            {/* The unmeasured drawings say it in their name. */}
                            {!reason.unmeasuredDrawings && drawnNote(reason)}
                          </Typography>
                          <GroupLink group={reason} name={reasonName(reason)} />
                        </Box>
                      ))}
                    </Box>
                  </Box>
                )}
              </Box>
            ))}
          </Box>

          <Stack direction="row" spacing={1} sx={{ flexWrap: 'wrap', rowGap: 1, alignItems: 'center' }}>
            <Button
              size="small"
              variant="outlined"
              component={RouterLink}
              to={eigenhandUrl('streifen')}
              sx={{ minHeight: TOUCH_TARGET, textTransform: 'none' }}
            >
              {t.toList}
            </Button>
            <Button
              size="small"
              aria-expanded={perFassung}
              onClick={() => setPerFassung((open) => !open)}
              sx={{ minHeight: TOUCH_TARGET, textTransform: 'none' }}
            >
              {perFassung ? t.perFassungHide : fmt(t.perFassungShow, { count: distribution.fassungen })}
            </Button>
          </Stack>

          {perFassung && (
            // Its own horizontal scroll on a phone: six columns do not fit 390
            // px, and the page itself must not scroll sideways.
            <Box sx={{ overflowX: 'auto' }}>
              <Table size="small" aria-label={t.perFassungAria}>
                <TableHead>
                  <TableRow>
                    <TableCell>{t.columnFassung}</TableCell>
                    <TableCell align="right">{t.columnBoxes}</TableCell>
                    {DISTRIBUTION_STEPS.map((step) => (
                      <TableCell key={step} align="right">
                        {step}
                      </TableCell>
                    ))}
                  </TableRow>
                </TableHead>
                <TableBody>
                  {distribution.perFassung.map((row) => (
                    <TableRow key={`${row.strip}/${row.fassung}`}>
                      <TableCell>{`${row.strip} · ${row.fassung}`}</TableCell>
                      <TableCell align="right" sx={{ fontVariantNumeric: 'tabular-nums' }}>
                        {row.boxes}
                      </TableCell>
                      {DISTRIBUTION_STEPS.map((step) => (
                        <TableCell key={step} align="right" sx={{ fontVariantNumeric: 'tabular-nums' }}>
                          {row.steps[step]}
                        </TableCell>
                      ))}
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </Box>
          )}
        </Stack>
      )}
    </Panel>
  );
}
