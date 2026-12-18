#!/usr/bin/env node
// touch-targets — the standing check under design-system.md §9.3 (binding since
// 2026-09-03): an interactive target measures at least 44px in its smaller edge.
//
// It sweeps EVERY interactive element on every public route. An earlier version
// checked a hand-kept inventory of the controls wearing `hitArea()`, which was
// the wrong shape: a list can pass while the rule is broken somewhere it does
// not name, and it did.
//
// The rule has exactly ONE exception — a link in RUNNING PROSE — and the sweep
// draws it from two signals together, because neither alone is enough:
//   · the link is underlined (the theme gives every `MuiLink`
//     `underline: 'always'`; chrome that only looks like a link opts out with
//     `textDecoration: none`), AND
//   · it does not sit in a `<nav>`. The Schriftkunde jump list is underlined
//     too, but it is navigation, not prose, and it must meet the floor.
//
// The probe is the real hit area, not a computed size: for each axis where the
// element is drawn under 44px it asks `document.elementFromPoint` at the
// inclusive edge of the 44px square — 22px from the centre, less a hundredth of
// a pixel so the probe sits inside rather than on the exclusive boundary — and
// requires the element itself to answer. That catches the one way this rule
// breaks silently: an `overflow: hidden` clips the `hitArea()` pseudo-element,
// the drawing is unchanged, and the target shrinks back. A computed-size check
// would sail past it. Axes where the box already exceeds 44px are not probed —
// there nothing is load-bearing, and a neighbour may legitimately win the point.
//
// Invisible does not mean uninteractive: MUI's Switch and Checkbox put a native
// `opacity: 0` input over the drawn control, and that input IS the target. They
// are measured like everything else and `elementFromPoint` decides.
//
// Every screen state then gets a second pass at the END of the page (see
// END_SWEEP below): scrolled to the bottom, is any target on screen covered by
// a floating layer? The first pass cannot see that by construction — it probes
// in one synchronous sweep, and a layer that appears on scroll is still hidden
// at that moment. That blindness was measured: on 2026-12-10 the back-to-top
// button covered the footer's Impressum link on three routes at 390px, centre
// included, while this script reported all 45 of their targets green.
//
//   node scripts/touch-targets.mjs                        # localhost:3000, 390px
//   node scripts/touch-targets.mjs --base https://kurrentschrift.ink
//   node scripts/touch-targets.mjs --admin                # the workbench routes
//
// Needs a reachable API: half these controls only exist once the engine has
// written something. Like `type-floor.mjs` this is a local check, not a CI gate.
//
// `--admin` swaps the public route list for the workbench one. It is a separate
// run on purpose — see ADMIN_ROUTES below for the false green that made it one.

import { setTimeout as sleep } from 'node:timers/promises';

import { launchChrome, openPage, splitFlag } from './browser.mjs';

/** The binding floor in CSS px (design-system.md §9.3). */
const TOUCH_TARGET = 44;

// Routes whose controls change with the screen's state get several PHASES, and
// every phase is swept. The quiz is the reason: its setup chips vanish the
// moment the round starts, and its results screen is three states further on —
// sweeping only the middle state would leave two whole control sets unmeasured
// while the run still claimed to have covered the site.
// Every phase declares `ready`: the state it is supposed to measure, as a
// predicate. `goto()` only waits for <main> to mount, and a phase's own action
// may take a while to have an effect, so sweeping after a fixed delay would let
// a slow API leave the screen empty while the run still reported it measured —
// the exact "claims coverage it does not have" failure this file exists to
// prevent. A phase whose `ready` never comes true fails the run.
const PHASES = {
  '/quiz': [
    {
      name: 'Einrichtung',
      // Wait for the start button WITHOUT clicking it: its presence is what
      // says the word bank arrived and the setup chips are on screen.
      ready: "[...document.querySelectorAll('button')].some((b) => /Quiz starten/.test(b.innerText))",
    },
    {
      name: 'Runde',
      action:
        "(() => { const b = [...document.querySelectorAll('button')].find((x) => /Quiz starten/.test(x.innerText)); if (!b) return false; b.click(); return true; })()",
      // The play panel is up once its „beenden" affordance exists.
      ready: "[...document.querySelectorAll('button')].some((b) => b.innerText.trim() === 'beenden')",
    },
    {
      name: 'Auswertung',
      // One attempt only: the action below already loops inside the page for as
      // long as a round takes. Retrying it from out here would multiply a
      // 40-second play-out by the retry budget and look like a hang.
      attempts: 1,
      // Results are only worth measuring once they carry the pills — an empty
      // evaluation would sweep a screen without the targets this round is for.
      ready: "[...document.querySelectorAll('button')].some((b) => /Einstellungen ändern/.test(b.innerText)) && /verwechselt|Mühe/.test(document.body.innerText)",
      // A round has no fixed length — it runs until „beenden", and `finish()`
      // only shows results once at least one question has been seen. So:
      // answer, then quit. (Playing to an end that does not exist was the
      // earlier version's mistake; it timed out and skipped the screen.)
      //
      // It must answer WRONGLY at least once. The answer grid is shuffled, so
      // picking the first button is a coin toss, and a CORRECT pick
      // auto-advances after 650ms — quitting then leaves `misses`/`confusions`
      // empty and the results screen renders without the very pills this round
      // is here to measure. So: keep answering until a wrong pick registers
      // (the grid marks it with ✕), and only then quit.
      action: `(async () => {
        const nap = (ms) => new Promise((r) => setTimeout(r, ms));
        const byText = (re) => [...document.querySelectorAll('button')].find((b) => re.test(b.innerText));
        const missMarked = () => [...document.querySelectorAll('main button')].some((b) => b.innerText.includes('✕'));
        if (byText(/Einstellungen ändern/)) return true;

        let missed = false;
        for (let question = 0; question < 12 && !missed; question += 1) {
          const answer = [...document.querySelectorAll('main button')].find(
            (b) => !b.disabled && b.innerText.trim().length > 0 && b.innerText.trim().length <= 12 && !/beenden|Weiter/.test(b.innerText),
          );
          if (!answer) { await nap(400); continue; }
          answer.click();
          await nap(900);
          if (missMarked()) { missed = true; break; }
          // Right answer: the panel has already auto-advanced to the next one.
        }
        if (!missed) return false;

        const quit = byText(/^beenden$/);
        if (!quit) return false;
        quit.click();
        await nap(900);
        // Results are only useful to this sweep if they actually carry pills.
        return !!byText(/Einstellungen ändern/) && /verwechselt|Mühe/.test(document.body.innerText);
      })()`,
    },
  ],
};

const DEFAULT_ROUTES = [
  '/',
  '/schriftkunde',
  '/lesen',
  '/lesen/vergleichen',
  '/quiz',
  '/tafel',
  '/tafel?g=n',
  '/schreiben',
  '/schreiben/uebungsblatt',
  '/federprobe',
  '/impressum',
  '/gibt-es-nicht-404',
];

// The workbench, as a SEPARATE set behind `--admin` rather than as part of the
// default run — because an admin route measures the workbench only when the dev
// server carries `VITE_ADMIN_TOKEN` and the API behind it holds data. Without
// the token every admin read 401s, `AdminLayout` shows its boot-error screen,
// and the sweep measures THAT.
//
// Measured both ways on 2026-09-19, same build, same eleven routes: with the
// token and a seeded throwaway stack, ~420 targets (411 mid-round, 425 at the
// end — the count moves with what the stack holds); without it, 11 — one
// „Erneut versuchen" per route. Neither number is a false green in the literal
// sense (the boot button is itself under the floor, so the tokenless run goes
// red), but both readings are wrong about the same thing: the second run never
// saw a single control of the workbench while reporting eleven routes as
// measured. That is the failure this file exists to prevent, and the default
// run has no way to tell which of the two states it is in. So it does not
// guess. `/verify-frontend` runs `--admin` against its own seeded throwaway
// stack, where the premise holds and the run says so.
//
// The overviews carry both display modes, because they are different control
// sets: the list has an expander and an „Öffnen" per row, the gallery has the
// cards. The detail states are reached by `?g=`/`?l=`/`?r=`/`?w=`.
const ADMIN_ROUTES = [
  '/admin',
  '/admin/buchstaben',
  '/admin/buchstaben?ansicht=galerie',
  '/admin/buchstaben?g=a',
  '/admin/uebergaenge?l=a',
  '/admin/uebergaenge?l=a&r=b',
  '/admin/woerter',
  '/admin/woerter?w=lesen',
  '/admin/eigenhand',
  '/admin/eigenhand?reiter=streifen',
  // WITH a filter: the strips surface only draws its Kachel-Galerie — the
  // Roving-Liste of that page — once something selects, and the unfiltered
  // route above shows the whole-strip tiles instead.
  //
  // Named limitation, measured 2026-09-19: the Eigenhand page needs a HAND, and
  // a hand is a deliberate pick kept in `localStorage`. These scripts launch
  // Chrome on a fresh profile every run, so neither Eigenhand route ever
  // reaches its tiles here — the two rows above measure the page's chrome (the
  // tabs, the filter field, the hand picker) and nothing below it. The tiles
  // and the gallery are walked by hand in `/verify-frontend`, which drives a
  // persistent profile. Left in the list because the chrome is worth measuring
  // and because a route that silently vanished would be worse.
  '/admin/eigenhand?reiter=streifen&wort=e',
];

// The one KNOWN shortfall, named rather than silently skipped: the Schreibtafel
// renders the alphabet as SVG cells that tile their row edge to edge, each as
// wide as its letter's ink plus half a gap per side. 14 of the 62 therefore stay
// under the floor in width (measured at 390px: 32.3–77.2px wide, gaps of 0,
// 57.2–64.2px tall) — well past the 24px WCAG 2.2 SC 2.5.8 baseline. Neither
// remedy is free: an invisible overlay would reach into the neighbouring letter
// and steal its tap, and widening the cells reflows the reference grid the page
// exists to show. The author decided on 2026-09-03 to leave them and write the
// reason down; they are listed here so every run still counts them out loud.
// See design-system.md §9.3 „Benannte Ausnahme".
const KNOWN_SHORTFALL = {
  // Narrow on purpose, on two axes at once.
  //
  // WHICH elements: matched by the cell's own `rect.cellbg` background, not by
  // "is an SVG group" — a future undersized SVG control must FAIL rather than
  // inherit this exception. Must evaluate to a BOOLEAN; returning the element
  // would put a React fiber in the result and break serialisation.
  //
  // WHICH shortfall: only the documented one. What §9.3 excuses — the author
  // decided this on 2026-09-03 — is the narrow WIDTH of a cell that is
  // otherwise generous: 57–64px tall and well past the 24px WCAG 2.2 SC 2.5.8
  // baseline. A cell that lost its height, or shrank under that baseline, is a
  // new defect and must fail; otherwise this flag would quietly cover
  // regressions nobody agreed to. The exception lapses when the sheet is
  // re-laid out (see §9.3 „Wann die Ausnahme fällt").
  match: "el.tagName.toLowerCase() === 'g' && !!el.querySelector(':scope > rect.cellbg')",
  envelope: (floor) => `r.height >= ${floor} && r.width >= 24`,
  why: 'Schreibtafel-Zellen: schmale Breite bei voller Höhe — bewusst so (design-system.md §9.3)',
};

const SWEEP = (floor) => `(() => {
  const SEL = 'a[href], button, [role=button], [role=tab], [role=switch], input, select, textarea, [tabindex]:not([tabindex="-1"])';
  const reach = ${floor} / 2 - 0.01;
  const rows = [];
  const seen = new Set();
  for (const raw of document.querySelectorAll(SEL)) {
    if (raw.disabled) continue;
    const cs = getComputedStyle(raw);
    // NOTE: no opacity test. MUI's Switch/Checkbox lay a transparent native
    // input over the drawn control and that input is the real target; skipping
    // it would let the sweep claim coverage it does not have. Whether an
    // invisible element can actually be hit is exactly what the probe answers.
    if (cs.visibility === 'hidden' || cs.display === 'none') continue;

    // §9.2's exception, read off the page: a link in running prose is
    // underlined AND outside <nav>. The jump list is underlined but is
    // navigation, so it is measured.
    if (raw.tagName.toLowerCase() === 'a' && cs.textDecorationLine.includes('underline') && !raw.closest('nav')) continue;

    // A control wrapped in a <label> is activated by tapping ANYWHERE on the
    // label, so the label is the honest target — this is what makes MUI's
    // transparent Switch/Checkbox input measurable at all.
    //
    // Same reasoning one step further for a FIELD: MUI renders a select as a
    // combobox <div> plus a visually hidden <input> that exists only so the
    // control submits with a form. That shim is 21px tall and is nobody's
    // target — the field root around it is, and tapping anywhere in its padding
    // focuses the control. So an input is measured at its field. This is not an
    // exception to §9.3 but the same "measure where the finger lands" rule: a
    // field root that is itself under the floor still fails.
    const el = raw.closest('label') ?? raw.closest('.MuiInputBase-root') ?? raw;
    // A label may hold several listed controls; measure it once.
    if (seen.has(el)) continue;
    seen.add(el);

    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;

    // The exception applies only to elements it names AND only within the
    // geometry §9.3 actually excuses (see KNOWN_SHORTFALL.envelope).
    const known = (${KNOWN_SHORTFALL.match}) && (${KNOWN_SHORTFALL.envelope(floor)});
    const label = (el.innerText || el.getAttribute('aria-label') || el.tagName).trim().slice(0, 30).replace(/\\s+/g, ' ');
    const drawn = [Math.round(r.width * 10) / 10, Math.round(r.height * 10) / 10];
    if (Math.min(r.width, r.height) >= ${floor}) { rows.push({ label, drawn, ok: true, known }); continue; }

    el.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' });
    const b = el.getBoundingClientRect();
    const cx = b.left + b.width / 2, cy = b.top + b.height / 2;
    const hit = (x, y) => {
      const at = document.elementFromPoint(x, y);
      return !!at && (at === el || el.contains(at));
    };
    const probes = [];
    if (b.height < ${floor}) probes.push(['oben', hit(cx, cy - reach)], ['unten', hit(cx, cy + reach)]);
    if (b.width < ${floor}) probes.push(['links', hit(cx - reach, cy)], ['rechts', hit(cx + reach, cy)]);
    rows.push({ label, drawn, ok: probes.every((p) => p[1]), known, missed: probes.filter((p) => !p[1]).map((p) => p[0]) });
  }
  // Serialised here rather than handed back as an object: the Schreibtafel puts
  // 60+ rows in this array, and CDP's returnByValue gives up on a graph that
  // size with "Object reference chain is too long".
  return JSON.stringify(rows);
})()`;

// The end-of-page pass. SWEEP probes target after target in one synchronous run
// (scrolling each small one into the middle of the screen first) — so a layer
// that floats over the page (`position: fixed`, like the back-to-top button) and
// only shows itself once the page has been scrolled is still hidden while it
// runs: its scroll listener cannot fire before the run is over. At the END of a
// page that layer is up, and whatever sits under it cannot be scrolled out from
// beneath it any more. So this pass runs there, without scrolling anything, over
// every target on screen, and asks whether a fixed layer answers where the
// target should:
//   · a 3×3 grid over each drawn box (corners and edge midpoints 2px inside),
//     so a layer over the END of a wide link counts as well as one over its
//     centre, and
//   · for targets that owe the floor, the edges of the 44px square on the axes
//     where they are drawn smaller — the probes SWEEP uses, now with the layer in
//     place.
// Links in running prose are included: §9.2 excuses their size, not their being
// hidden. Only a FIXED layer counts as covering. A sticky header over a target
// near the top is ordinary scrolling — scroll up and the target comes back —
// and a neighbour winning a point is SWEEP's business, not this pass's.
const END_SWEEP = (floor) => `(() => {
  const SEL = 'a[href], button, [role=button], [role=tab], [role=switch], input, select, textarea, [tabindex]:not([tabindex="-1"])';
  const reach = ${floor} / 2 - 0.01;
  const fixedLayer = (node) => {
    for (let n = node; n; n = n.parentElement) if (getComputedStyle(n).position === 'fixed') return n;
    return null;
  };
  const nameOf = (node) => (node.closest('[aria-label]')?.getAttribute('aria-label') || node.innerText || node.tagName).trim().slice(0, 30).replace(/\\s+/g, ' ');
  const rows = [];
  const seen = new Set();
  for (const raw of document.querySelectorAll(SEL)) {
    if (raw.disabled) continue;
    const cs = getComputedStyle(raw);
    if (cs.visibility === 'hidden' || cs.display === 'none') continue;
    const el = raw.closest('label') ?? raw.closest('.MuiInputBase-root') ?? raw;
    if (seen.has(el)) continue;
    seen.add(el);
    // A floating layer's own controls are what it is made of, not what it covers.
    if (fixedLayer(el)) continue;
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    if (r.bottom <= 0 || r.top >= innerHeight || r.right <= 0 || r.left >= innerWidth) continue;

    const covered = new Set();
    let by = '';
    const probe = (where, x, y) => {
      const at = document.elementFromPoint(x, y);
      if (!at || at === el || el.contains(at) || !fixedLayer(at)) return;
      covered.add(where);
      by = by || nameOf(at);
    };
    // Per line box, not per bounding box: a link that wraps has a bounding box
    // that takes in text that is not the link.
    const boxes = [...el.getClientRects()].filter((q) => q.width && q.height);
    for (const q of boxes.length ? boxes : [r]) {
      const d = Math.min(2, q.width / 4, q.height / 4);
      const xs = [[q.left + d, 'links'], [q.left + q.width / 2, ''], [q.right - d, 'rechts']];
      const ys = [[q.top + d, 'oben'], [q.top + q.height / 2, ''], [q.bottom - d, 'unten']];
      for (const [y, vy] of ys) for (const [x, vx] of xs) probe([vy, vx].filter(Boolean).join(' ') || 'Mitte', x, y);
    }
    const prose = raw.tagName.toLowerCase() === 'a' && cs.textDecorationLine.includes('underline') && !raw.closest('nav');
    if (!prose) {
      const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
      if (r.height < ${floor}) { probe('Fläche oben', cx, cy - reach); probe('Fläche unten', cx, cy + reach); }
      if (r.width < ${floor}) { probe('Fläche links', cx - reach, cy); probe('Fläche rechts', cx + reach, cy); }
    }
    const label = (el.innerText || el.getAttribute('aria-label') || el.tagName).trim().slice(0, 30).replace(/\\s+/g, ' ');
    rows.push({ label, drawn: [Math.round(r.width * 10) / 10, Math.round(r.height * 10) / 10], covered: [...covered], by });
  }
  return JSON.stringify(rows);
})()`;

/**
 * Scroll to the very end of the page and let it come to rest there. Content can
 * mount on its way into view and grow the page (the Schriftkunde specimen strips
 * do), so the scroll repeats until the height holds still; then whatever the
 * scroll set in motion — a layer fading in, a lift following the footer — gets
 * to finish, so the pass measures where it comes to rest.
 */
async function settleAtEnd(cdp) {
  let height = -1;
  for (let attempt = 0; attempt < 10; attempt += 1) {
    const now = await cdp.evaluate(
      "(() => { window.scrollTo({ top: document.documentElement.scrollHeight, behavior: 'instant' }); return document.documentElement.scrollHeight; })()",
    );
    if (now === height) break;
    height = now;
    await sleep(600);
  }
  for (let attempt = 0; attempt < 20; attempt += 1) {
    const running = await cdp.evaluate(
      "document.getAnimations().filter((a) => a.playState === 'running' && Number.isFinite(a.effect?.getComputedTiming().endTime)).length",
    );
    if (!running) break;
    await sleep(150);
  }
  await sleep(200);
}

function parseArgs(argv) {
  const opts = { base: 'http://localhost:3000', width: 390, height: 844, routes: DEFAULT_ROUTES };
  for (let i = 0; i < argv.length; i += 1) {
    const [flag, inline] = splitFlag(argv[i]);
    const value = inline ?? argv[++i];
    switch (flag) {
      case '--base':
        opts.base = value.replace(/\/+$/, '');
        break;
      case '--width':
        opts.width = Number(value);
        break;
      case '--height':
        opts.height = Number(value);
        break;
      case '--routes':
        opts.routes = value.split(',');
        break;
      case '--admin':
        // A flag, not a value — put the argument back if one followed.
        opts.routes = ADMIN_ROUTES;
        if (inline === undefined) i -= 1;
        break;
      default:
        throw new Error(`unknown argument: ${flag}`);
    }
  }
  return opts;
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  const port = 9722 + Math.floor(Math.random() * 200);
  const chrome = await launchChrome(port, { ...opts, label: 'touch-targets' });
  let checked = 0;
  let known = 0;
  let checkedAtEnd = 0;
  const failures = [];
  const covered = [];
  const unreachable = [];

  try {
    const cdp = await openPage(port, opts);
    console.log(`touch targets ${TOUCH_TARGET}px · ${opts.base} · ${opts.width}x${opts.height}\n`);

    for (const route of opts.routes) {
      await cdp.goto(opts.base + route);
      const phases = PHASES[route] ?? [{ name: '' }];

      for (const phase of phases) {
        if (phase.action) {
          let done = false;
          const attempts = phase.attempts ?? 24;
          for (let attempt = 0; !done && attempt < attempts; attempt += 1) {
            done = await cdp.evaluate(phase.action);
            if (!done && attempt + 1 < attempts) await sleep(500);
          }
          if (!done) {
            // A declared phase that cannot be reached is a FAILED run, not a
            // skipped one: silently passing here is exactly how the sweep used
            // to claim full coverage while a whole screen went unmeasured.
            unreachable.push(`${route} · ${phase.name}`);
            console.log(`  FAIL  ${route} · ${phase.name} — Zustand nicht erreicht, NICHT gemessen`);
            continue;
          }
        }

        // Wait for the state ITSELF, not for a fixed delay: `goto()` returns as
        // soon as <main> exists, and a slow API can leave the screen's controls
        // absent long past any sleep we would pick.
        if (phase.ready) {
          let up = false;
          for (let attempt = 0; !up && attempt < 40; attempt += 1) {
            up = await cdp.evaluate(phase.ready);
            if (!up) await sleep(500);
          }
          if (!up) {
            unreachable.push(`${route} · ${phase.name}`);
            console.log(`  FAIL  ${route} · ${phase.name} — Zustand nicht bereit, NICHT gemessen`);
            continue;
          }
        }
        // Engine-written surfaces (replay buttons, tafel cells) arrive late and
        // have no single readiness marker; this settles them.
        await sleep(1200);

        const rows = JSON.parse(await cdp.evaluate(SWEEP(TOUCH_TARGET)));
        const bad = rows.filter((r) => !r.ok && !r.known);
        const shortfall = rows.filter((r) => !r.ok && r.known);
        checked += rows.length;
        known += shortfall.length;

        const where = phase.name ? `${route} · ${phase.name}` : route;
        const note = shortfall.length ? ` (+${shortfall.length} bekannt)` : '';
        if (bad.length === 0) {
          console.log(`  ok    ${where.padEnd(34)} ${rows.length} Ziele${note}`);
        } else {
          console.log(`  FAIL  ${where.padEnd(34)} ${rows.length} Ziele${note}`);
          for (const r of bad) {
            failures.push({ route: where, ...r });
            console.log(`          ${r.drawn[0]}×${r.drawn[1]} — „${r.label}" verfehlt: ${r.missed.join('/')}`);
          }
        }

        // The same screen state once more, at the end of the page (END_SWEEP).
        await settleAtEnd(cdp);
        const atEnd = JSON.parse(await cdp.evaluate(END_SWEEP(TOUCH_TARGET)));
        // Back to the top, so the route's next screen state starts where it did
        // before this pass existed — not with the page's floating layers up.
        await cdp.evaluate("window.scrollTo({ top: 0, behavior: 'instant' })");
        const hidden = atEnd.filter((r) => r.covered.length > 0);
        checkedAtEnd += atEnd.length;
        const end = `${where} · Seitenende`;
        if (hidden.length === 0) {
          console.log(`  ok    ${end.padEnd(34)} ${atEnd.length} Ziele frei`);
          continue;
        }
        console.log(`  FAIL  ${end.padEnd(34)} ${atEnd.length} Ziele, ${hidden.length} verdeckt`);
        for (const r of hidden) {
          covered.push({ route: end, ...r });
          console.log(`          ${r.drawn[0]}×${r.drawn[1]} — „${r.label}" verdeckt von „${r.by}": ${r.covered.join('/')}`);
        }
      }
    }
  } finally {
    chrome.kill();
  }

  console.log(`\n${checked} interaktive Ziele geprüft (Fließtext-Links nach §9.2 ausgenommen).`);
  console.log(`${checkedAtEnd} Ziele am Seitenende auf schwebende Verdeckung geprüft (Fließtext-Links eingeschlossen).`);
  if (known) console.log(`${known} benannte Ausnahme(n) darunter: ${KNOWN_SHORTFALL.why}`);
  if (unreachable.length) {
    console.log(`${unreachable.length} deklarierte(r) Zustand/Zustände nicht erreicht: ${unreachable.join(', ')}`);
  }
  // Never claim "all reach the floor" while a known shortfall was just counted —
  // the two lines together would contradict each other.
  const floorHeld = failures.length === 0 && unreachable.length === 0;
  console.log(
    floorHeld && known === 0
      ? `Alle erreichen den ${TOUCH_TARGET}px-Boden.`
      : floorHeld
        ? `Alle ÜBRIGEN erreichen den ${TOUCH_TARGET}px-Boden.`
        : `${failures.length} unter dem ${TOUCH_TARGET}px-Boden — design-system.md §9.3.`,
  );
  // Same honesty for the end-of-page pass: a state that was never reached was
  // never looked at, so the all-clear names its scope.
  console.log(
    covered.length > 0
      ? `${covered.length} Ziel(e) am Seitenende von einem schwebenden Element verdeckt — design-system.md §9.3.`
      : unreachable.length > 0
        ? 'In den erreichten Zuständen verdeckt am Seitenende kein schwebendes Element ein Ziel.'
        : 'Am Seitenende verdeckt kein schwebendes Element ein Ziel.',
  );
  process.exitCode = floorHeld && covered.length === 0 ? 0 : 1;
}

main().catch((error) => {
  console.error(String(error?.message ?? error));
  process.exitCode = 2;
});
