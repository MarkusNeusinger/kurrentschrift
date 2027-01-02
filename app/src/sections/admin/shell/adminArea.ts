// Which of the admin's three areas an address belongs to.
//
// One function because three readers need the same answer: the header (which
// entry is lit), the Scope-Leiste (is this page about a hand or about a
// Vorlage) and the layout (do the plate's occurrences have to be loaded at
// all). Three `startsWith` chains would be three chances to forget a route.

import { paths } from '@/routes/paths';

/** `words`: the written words, the start page. `sheets`: the Bögen. `vorlage`:
 * everything that belongs to one teaching chart — the picker and its three
 * views, and every retired address until its redirect lands. */
export type AdminArea = 'words' | 'sheets' | 'vorlage';

export function adminArea(pathname: string): AdminArea {
  const path = pathname.length > 1 ? pathname.replace(/\/+$/, '') : pathname;
  if (path === paths.admin.root) return 'words';
  if (path === paths.admin.eigenhand || path.startsWith(`${paths.admin.eigenhand}/`)) return 'sheets';
  return 'vorlage';
}

/** The two areas that are about the author's own hand. */
export const isHandArea = (area: AdminArea): boolean => area !== 'vorlage';
