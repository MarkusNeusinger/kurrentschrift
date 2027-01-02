// The one admin header — and since the design round it is literally the public
// header's chrome: same wordmark (•kurrentschrift.ink, dot and TLD included),
// same height, same hairline, same Playfair area links with the viridian
// hover-underline. All three come from components/HeaderBar, so „entering the
// admin" cannot look like leaving the site and the two bars cannot drift apart
// again. The one deliberate difference is the content column: the public pages
// sit in a centred 1280 column, the workbench is full-bleed because it needs
// the width for chart crops, letter grids and pair matrices.
//
// It carries everything that is true for the WHOLE workbench and nothing that
// belongs to a single view: the three areas (Wörter · Bögen · Vorlage) and the
// way into the Auftragskorb — the open COUNT sits one row down in the
// Scope-Leiste, as words in the field that names the Vorlage the basket belongs
// to. The letter grid that used to sit here permanently moved into the
// Buchstaben view, where it belongs — see LetterPicker.
//
// WHICH Vorlage is being worked on moved one row down, into the Scope-Leiste:
// the chip and the bar's Vorlage field were the same link to the same picker,
// and saying it twice kept the phone header at three rows where V15 wants two.
// The bar rides in the header's own `below` slot, so header and scope stick as
// one block.

import FlagOutlinedIcon from '@mui/icons-material/FlagOutlined';
import { Box, IconButton, Tooltip } from '@mui/material';
import { useLocation } from 'react-router-dom';

import { HeaderBar, HeaderNavLink, Wordmark, adminTap } from '@/components/HeaderBar';
import { useAdmin } from '@/context/adminState';
import { de, fmt, styleLabel } from '@/locales/admin';
import { paths } from '@/routes/paths';
import { adminArea } from '@/sections/admin/shell/adminArea';
import { ScopeBar } from '@/sections/admin/shell/ScopeBar';
import { hitArea } from '@/styles/hitArea';

const AREAS = [
  { area: 'words', to: paths.admin.root, label: de.admin.shell.areaOwnWords },
  { area: 'sheets', to: paths.admin.eigenhand, label: de.admin.shell.areaSheets },
  // One entry for the whole teaching chart: its picker and the three views
  // behind it are told apart one row down, in the area's own row.
  { area: 'vorlage', to: paths.admin.vorlage, label: de.admin.shell.areaVorlage },
] as const;

export function AdminHeader({ openCount, onOpenKorb }: { openCount: number | null; onOpenKorb: () => void }) {
  const { source } = useAdmin();
  const { pathname } = useLocation();
  const area = adminArea(pathname);
  const t = de.admin.shell;
  // The basket belongs to the VORLAGE. The bar says so visibly; the icon
  // button says it in its name, so the two never disagree — and it names the
  // same two halves the bar does, style AND id: Kurrent alone is taught by two
  // charts here, so „der Vorlage Kurrent" would be the name of two baskets.
  //
  // The count rides along where it is known. The removed badge had it, and the
  // Scope-Leiste has it — but on a phone the bar scrolls its ACTIVE field into
  // view, and on the hand's pages that is the Hand field, so the Vorlage field
  // carrying „⚑ 3 offen" can be off screen. One name, both facts.
  const korbLabel = !source
    ? t.openKorb
    : openCount
      ? fmt(t.korbScopedOpen, { style: styleLabel(source.style_id), id: source.id, n: openCount })
      : fmt(t.korbScoped, { style: styleLabel(source.style_id), id: source.id });

  return (
    <HeaderBar
      maxWidth="none"
      // Above the workbench's own layers, still below the Korb drawer (1200)
      // and the LetterPicker popover (1300), which are meant to cover it.
      zIndex={1100}
      contentSx={{ flexWrap: 'wrap', justifyContent: 'flex-start' }}
      below={<ScopeBar openCount={openCount} />}
    >
      {/* The wordmark leaves the workbench (→ the public landing) — except for
          the rest of the tap burst that just opened admin: a 6th quick tap on
          the public wordmark lands here and must not lead straight back. */}
      <Wordmark
        to={paths.home}
        onClick={(e) => {
          if (adminTap()) e.preventDefault();
        }}
      />

      {/* The three areas. `order` puts them on their own full-width row on
          phones, under the wordmark instead of squeezed beside it. */}
      <Box
        component="nav"
        aria-label={t.areaNavAria}
        sx={{
          display: 'flex',
          alignItems: 'center',
          gap: { xs: 2, md: 3 },
          flex: { xs: '1 0 100%', sm: 1 },
          order: { xs: 3, sm: 0 },
          justifyContent: { xs: 'flex-start', sm: 'flex-end' },
          // At xs the links scroll instead of wrapping, so the header
          // stays TWO rows on a phone (V15) — with the Scope-Leiste under it
          // a third row would push the work off the screen.
          //
          // The 4px of `pb` are load-bearing, and they are why this row had no
          // overflow container before: the links' hover hairline sits 4px BELOW
          // the text, so an `overflow: auto` without that padding grows a
          // vertical scrollbar for exactly those four pixels — and
          // `overflowY: hidden` would clip the active link's underline instead.
          flexWrap: { xs: 'nowrap', sm: 'wrap' },
          overflowX: { xs: 'auto', sm: 'visible' },
          pb: { xs: '4px', sm: 0 },
          scrollSnapType: { xs: 'x proximity', sm: 'none' },
          '& > a': { scrollSnapAlign: { xs: 'start', sm: 'none' } },
          minWidth: 0,
          ml: { sm: 'auto' },
        }}
      >
        {AREAS.map((entry) => (
          <HeaderNavLink
            key={entry.area}
            label={entry.label}
            to={entry.to}
            // By area, not by prefix: every admin address starts with the first
            // entry's own.
            active={entry.area === area}
            exact={pathname === entry.to}
          />
        ))}
      </Box>

      <Tooltip title={korbLabel}>
        {/* At xs the nav drops to its own row, so nothing pushes the Korb
            right any more — `ml: auto` on this row does.
            The tooltip is a NAME for an icon-only button, not state: the same
            words are its `aria-label`, so nothing lives in the hover alone.
            30 × 30 painted, 44 × 44 caught — it stands alone at the end of the
            row, which is where an invisible hit area is the right tool (§9.3).

            The badge is gone. It set the count in MUI's 12 px badge type, under
            the §9 floor, and it said in colour what the Scope-Leiste right
            below now says in words („⚑ 3 offen" in the Vorlagen-Feld, V25).
            One flag, one count, and the count is readable. */}
        <IconButton
          size="small"
          aria-label={korbLabel}
          onClick={onOpenKorb}
          sx={[hitArea(), { ml: { xs: 'auto', sm: 0 } }]}
        >
          <FlagOutlinedIcon fontSize="small" />
        </IconButton>
      </Tooltip>
    </HeaderBar>
  );
}
