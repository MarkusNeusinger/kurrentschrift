// One noun for the line, kept from rotting back.
//
// Author decision 2026-09-18, Q8 (b) (`docs/proposals/admin-redesign.md` §5.0):
// the followed or traced line of a word is „Bahn" in EVERY German admin string,
// plate and strip alike. Before the rule the same line was „Pfad" on the
// Eigenhand page, „Nachfahrung" and „Pfad" on the two layer buttons, „Spur" in
// the Wörter intro and „Bahn" in the chips — a drift nobody notices while
// adding one string at a time, and the reason it is pinned here instead of
// reviewed by eye.
//
// What stays legal on purpose:
// * the locale KEYS (`pfadShow`, `layerPath`, the `belege` namespace) — they
//   point at `eigenhand_strips.pfade`, whose glossary name „Streifen-Pfad" is
//   the name of the FIELD and never a UI word;
// * a terminal command inside a German sentence — it is code, so
//   `tools.eigenhand.pfad` is copied verbatim or it does not run;
// * „Tintenpfad" as the follower's own name, which the Herkunfts-Chip is meant
//   to say where the row actually records it.

import { describe, expect, it } from 'vitest';

// The module under test, as its sibling — not through `@/locales/admin`, which
// the bundle guard in eslint.config.js reserves for admin directories. A test
// file is never reachable from `main.tsx`, so it cannot pull the admin strings
// into the public bundle the guard protects.
import { admin } from './admin';

// The retired names of the line. Case-insensitive, so „Pfade", „Schreibpfad"
// and „Nachfahrungen" are caught as well as the bare nouns.
const RETIRED = /nachfahrung|spur|pfad/i;

// Cut out before the check: module paths (`tools.eigenhand.pfad`,
// `tools/laufform/harvest.py`) and the follower's proper name.
const CODE = /\btools[./][\w./-]+|Tintenpfad/g;

// The six namespaces that talk about a drawn line. The rest of the catalog
// (chart editor, wizard, errors) never names one. `compare` carries no retired
// noun today and is listed anyway: it draws the same line over the same crops
// and reaches into `belege` for its tooltip, so leaving it out would keep one
// door unguarded for the sake of one array element.
const NAMESPACES = ['werkbank', 'words', 'belege', 'joins', 'eigenhand', 'compare'] as const;

/** Every string in the tree, each with the dotted path that leads to it. */
function strings(value: unknown, path: string): [string, string][] {
  if (typeof value === 'string') return [[path, value]];
  if (value !== null && typeof value === 'object') {
    return Object.entries(value as Record<string, unknown>).flatMap(([key, inner]) =>
      strings(inner, `${path}.${key}`),
    );
  }
  return [];
}

const walked = NAMESPACES.flatMap((namespace) => strings(admin[namespace], namespace));

describe('admin vocabulary', () => {
  it('names the line „Bahn" in every namespace that draws one', () => {
    for (const [key, value] of walked) {
      expect(value.replace(CODE, ''), key).not.toMatch(RETIRED);
    }
  });

  // The start page says „Weg", the author's own word for the line („weg
  // nachfahren", 2027-01-01), and is the first page of the rebuilt admin to do
  // so (Q8 b, addendum of 2027-01-02). One page, one noun: „Bahn" would be the
  // second name for the same line on one screen.
  it('names the line „Weg" on the written words, and only that', () => {
    const own = strings(admin.ownWords, 'ownWords');
    expect(own.length).toBeGreaterThan(40);
    expect(own.some(([, value]) => value.includes('Weg'))).toBe(true);
    for (const [key, value] of own) {
      expect(value, key).not.toMatch(RETIRED);
      expect(value, key).not.toMatch(/\bBahn/);
    }
  });

  it('actually walks the catalog, so the guard cannot pass on an empty sweep', () => {
    // A guard that reaches no string is green forever. Both halves are pinned:
    // the walk finds the strings, and the pattern recognises what it looks for.
    expect(walked.length).toBeGreaterThan(300);
    expect(walked.some(([key]) => key === 'eigenhand.pfadShow')).toBe(true);
    expect('Gespeicherte Spur zeigen').toMatch(RETIRED);
  });

  it('lets a terminal command and the follower keep their names', () => {
    expect('Lokal folgen: uv run python -m tools.eigenhand.pfad --apply.'.replace(CODE, '')).not.toMatch(RETIRED);
    expect('automatisch (Tintenpfad)'.replace(CODE, '')).not.toMatch(RETIRED);
  });

  // A different rot, same file, same reason: every command the admin prints
  // comes with a COPY button (`eigenhand/TerminalCommand.tsx`), so a
  // placeholder written the way a doc writes it — `<schreiber>` — is a shell
  // redirection the moment it is pasted, and one click would create a file
  // named after the rest of the argument instead of running anything. Angle
  // brackets stay allowed, quoted; unquoted they are the bug.
  //
  // The floor is three, not more: since the Übergabekarte the STEP commands
  // (setup --pull, universe --push, pull --sheet, sync --mit-streifen) are
  // emitted by the server (`core/eigenhand/faellig.py`), where
  // `tests/test_eigenhand_faellig.py` holds them to the same rule. What is left
  // here are the commands the browser builds itself. The floor only proves the
  // filter still finds them — a regex that matches nothing would pass silently.
  it('leaves no unquoted shell redirection in a command a reader can copy', () => {
    const commands = walked.filter(([, value]) => /(^|\s)(uv run|python -m|ADMIN_TOKEN=)/.test(value));
    expect(commands.length).toBeGreaterThanOrEqual(3);
    for (const [key, value] of commands) {
      const bare = value.replace(/"[^"]*"|'[^']*'/g, '');
      expect(bare, key).not.toMatch(/[<>]/);
    }
  });
});
