// The three signs of the start page — missing, proposed by the machine, done by
// hand — as shapes first: an empty, a half and a full circle with a tick read
// without any colour (design-system.md §2). Every sign stands beside its word,
// and the legend above the pictures is the one place that explains them.

import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import ContrastIcon from '@mui/icons-material/Contrast';
import RadioButtonUncheckedIcon from '@mui/icons-material/RadioButtonUnchecked';
import { Box, Typography } from '@mui/material';

import { de } from '@/locales/admin';
import { paper } from '@/styles/paper';

import type { StepState } from './ownWords';

const ICONS = { missing: RadioButtonUncheckedIcon, machine: ContrastIcon, hand: CheckCircleIcon } as const;

export function StepSign({ state, label }: { state: StepState; label: string }) {
  const Icon = ICONS[state];
  return (
    <Box component="span" sx={{ display: 'inline-flex', alignItems: 'center', gap: 0.5 }}>
      <Icon
        aria-hidden
        sx={{ fontSize: '1.125rem', color: state === 'missing' ? paper.sepia : paper.viridianText }}
      />
      <Typography variant="caption" component="span" sx={{ color: paper.inkSoft, whiteSpace: 'nowrap' }}>
        {label}
      </Typography>
    </Box>
  );
}

const STATES = ['missing', 'machine', 'hand'] as const;

export function StepLegend() {
  const t = de.admin.ownWords;
  return (
    <Box
      component="ul"
      aria-label={t.legendAria}
      sx={{ display: 'flex', flexWrap: 'wrap', columnGap: 2, rowGap: 0.5, m: 0, p: 0, listStyle: 'none' }}
    >
      {STATES.map((state) => (
        <li key={state}>
          <StepSign state={state} label={t.states[state]} />
        </li>
      ))}
    </Box>
  );
}
