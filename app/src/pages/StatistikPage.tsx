// Thin route mount for `/statistik` — the UI lives in sections/statistik.
// `noindex` like the error pages: the page is about the website, not about
// the script (docs/proposals/statistik-seite.md §7).

import { usePageMeta } from '@/hooks/usePageMeta';
import { de } from '@/locales';
import { StatistikView } from '@/sections/statistik/StatistikView';

// Default export for React.lazy route splitting (routes/sections).
export default function StatistikPage() {
  usePageMeta(de.seo.statistik);
  return <StatistikView />;
}
