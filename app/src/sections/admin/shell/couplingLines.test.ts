// What the two read surfaces print about the join's effect on its letters
// (issue #274). Pinned because every rule here is a rule about NOT claiming a
// measurement: a missing side, a spread of one value, a thinner base than the
// row's own count.

import { describe, expect, it } from 'vitest';

import { couplingLines } from './couplingLines';

const stat = (median: number, mad: number, n: number) => ({ median, mad, n });

// The wording is compared with plain spaces; where the lines may break is its
// own test below.
const linesOf = (...args: Parameters<typeof couplingLines>): string[] =>
  couplingLines(...args).map((line) => line.replace(/\u00a0/g, ' '));

describe('couplingLines', () => {
  it('prints the ink, the fit and the adaptation in that order', () => {
    expect(
      linesOf(
        {
          tail_adapt: stat(0, 0, 3),
          head_adapt: stat(0.2, 0.05, 3),
          real_depart_y: stat(0.41, 0.03, 3),
          real_arrive_y: stat(0.6, 0.02, 3),
          target_exit_y: stat(0.44, 0.01, 3),
          target_entry_y: stat(0.72, 0.04, 3),
        },
        3,
      ),
    ).toEqual([
      'Kopplungshöhe in der Tinte (x-Höhen): Abgang 0.41 ± 0.03 · Ankunft 0.60 ± 0.02',
      'Duktus-Fit (x-Höhen): Strichende links 0.44 ± 0.01 · Strichanfang rechts 0.72 ± 0.04',
      'Für den Übergang umgeformt (x-Höhen): links 0.00 ± 0.00 · rechts 0.20 ± 0.05',
    ]);
  });

  it('says how many occurrences carry a number the row counts more of', () => {
    expect(linesOf({ real_depart_y: stat(0.41, 0.03, 2), real_arrive_y: stat(0.6, 0, 1) }, 3)).toEqual([
      'Kopplungshöhe in der Tinte (x-Höhen): Abgang 0.41 ± 0.03 (2 von 3) · Ankunft 0.60 (1 von 3)',
    ]);
  });

  it('gives a single value no spread — its MAD of 0 is computed, not measured', () => {
    expect(linesOf({ tail_adapt: stat(0.1, 0, 1) }, 1)).toEqual([
      'Für den Übergang umgeformt (x-Höhen): links 0.10',
    ]);
  });

  it('prints nothing for an aggregate from before these numbers were stored', () => {
    expect(linesOf({ gen_chamfer: { mean: 0.1, max: 0.2 } }, 4)).toEqual([]);
  });

  it('drops a stat the JSONB holds only half of', () => {
    const broken = { median: null, mad: 0.1, n: 2 } as unknown as ReturnType<typeof stat>;
    expect(linesOf({ real_depart_y: broken, real_arrive_y: stat(0.5, 0.1, 2) }, 2)).toEqual([
      'Kopplungshöhe in der Tinte (x-Höhen): Ankunft 0.50 ± 0.10',
    ]);
  });

  it('keeps each side in one piece where the line wraps', () => {
    const [line] = couplingLines({ real_depart_y: stat(0.41, 0.03, 2), real_arrive_y: stat(0.6, 0.02, 2) }, 3);
    expect(line).toContain('Abgang\u00a00.41\u00a0±\u00a00.03\u00a0(2\u00a0von\u00a03) · Ankunft');
  });
});
