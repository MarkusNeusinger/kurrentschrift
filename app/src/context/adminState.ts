// The admin context object, the shape it carries and the hook that reads it —
// beside `AdminContext.tsx`, which holds the provider components.
//
// The split is not cosmetic: a module that exports both a component and a hook
// takes no Fast-Refresh update, so editing the provider used to force a full
// reload of the workbench (react-refresh/only-export-components). Consumers
// import `useAdmin` from here; the provider stays where its name says.
import { createContext, useContext } from 'react';

import type { BboxOut, GlyphSummary, SourceOut } from '@/lib/api';

export interface AdminState {
  sourceId: string;
  source: SourceOut | null;
  // All chart sources, for the sidebar switcher.
  sources: SourceOut[];
  switchSource: (id: string) => void;
  // The own hand beside the open VORLAGE — what the plate views read and what
  // the Scope-Leiste names there. It is always a hand of the Vorlage's script
  // (admin-redesign.md V19, resolved in shell/handScope.ts) and null while that
  // script has none, which the bar says as an em-dash.
  handId: string | null;
  // The hands of THIS Vorlage's script. Empty where the script has none yet,
  // which is when the Bögen page says how one begins.
  handChoices: string[];
  // The hand of the two pages that are about a hand, the written words and the
  // Bögen: it does not follow the Vorlage (`resolveOwnHand`). Null while the
  // reads are out, where no hand exists, and where one of several has to be
  // picked first.
  ownHandId: string | null;
  // Every hand the admin knows, of any script — what the picker on those two
  // pages offers.
  ownHandChoices: string[];
  // The Vorlage of THAT hand's script, which need not be the open one: where
  // the two pages file an Auftrag and send the author to set up a letter
  // (`vorlageOfStyle`). Null while the Vorlagen are loading.
  ownVorlage: SourceOut | null;
  setHand: (id: string) => void;
  // Whether the two hand reads have ANSWERED. Without it `handId: null` and an
  // empty `handChoices` are indistinguishable from „this script has no hand" —
  // and both surfaces say that out loud (the bar's em-dash, the Eigenhand
  // page's sentence), which would be a claim about data never read. Every
  // surface that makes such a claim waits for this, the way the Korb badge
  // stays blank while its own count is unknown.
  handsLoaded: boolean;
  // Why they did not answer, for the one page whose subject they are. Kept RAW:
  // the German reading of an error lives in `shell/apiErrorText.ts`, which
  // reads the admin catalog — and this module is on the public /quiz's import
  // path, where those ~66 kB may not go (`no-restricted-imports`). The
  // Eigenhand page does the translating. The bar stays silent either way: an
  // error banner does not belong under the header of a workbench that
  // otherwise works.
  handsError: unknown;
  bboxesByKey: Record<string, BboxOut>;
  glyphsByKey: Record<string, GlyphSummary>;
  // Which letters have a stored Laufform (template variant 100). Derived from
  // the same read as `glyphsByKey`, but from the RAW rows — the map above is
  // keyed by glyph_key alone and therefore cannot carry two variants of one
  // letter. A surface without images (the Buchstaben work list) has no other
  // way to know: the card wall discovers it by rendering variant 100 and
  // catching the „not available" answer.
  laufformKeys: Set<string>;
  // Re-reads the template rows behind `glyphsByKey` and `laufformKeys`. The two
  // are a snapshot of the boot read, and a Laufform apply writes exactly the
  // rows they are derived from — so the apply calls this, or the work list
  // keeps saying „ohne Laufform" about a letter that now has one.
  refreshGlyphs: () => Promise<void>;
  loadError: string | null;
  // True while the boot load is retrying through a Cloud Run cold start.
  waking: boolean;
  activeGlyph: string | null;
  visibleGlyphs: Set<string>;
  cropCacheBust: number;
  setActiveGlyph: (key: string | null) => void;
  toggleVisible: (key: string) => void;
  setOnlyVisible: (keys: string[]) => void;
  upsertBbox: (key: string, bbox: BboxOut) => void;
  removeBbox: (key: string) => void;
  markGlyphTraced: (key: string, summary: GlyphSummary) => void;
  removeGlyph: (key: string) => void;
  refreshCrop: () => void;
  // Glyph currently open in the Einrichtungs-Wizard / the Diagnose modal, or
  // null when closed. Both modals are mounted once in AppLayout and driven from
  // here so any surface (chart toolbar, sidebar) can open them by glyph key.
  wizardGlyph: string | null;
  openWizard: (key: string) => void;
  closeWizard: () => void;
  diagnoseGlyph: string | null;
  openDiagnose: (key: string) => void;
  closeDiagnose: () => void;
}

export const AdminCtx = createContext<AdminState | null>(null);

export function useAdmin(): AdminState {
  const v = useContext(AdminCtx);
  if (!v) throw new Error('useAdmin must be used inside <AdminProvider>');
  return v;
}
