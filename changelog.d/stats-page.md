### Added

- **„Die Seite in Zahlen" at `/statistik`.** A deliberately low-key public
  page — linked only from the footer (next to „Impressum") and from the
  Impressum's counting sentence, `noindex`, in no sitemap and no
  `llms.txt`, with nginx sending `/stats` there by 301. Three tiles over the
  last 28 days in the order Besuche · Maschinenleser · Geteilte Links, each
  fetching its own `/stats/*` route and loading and failing on its own, so
  the header and intro stand at once and one broken read never takes a
  neighbour down. Every tile says exactly what its number is (daily
  visitors summed, verified machine reads by audience, preview fetches
  rather than shares), keeps the unverified count on a line of its own and
  never adds it in, worded as the claim it is, and names whose days it
  counts (UTC, or the Plausible site's zone) with the dates taken from the
  answer, never from the browser's clock. The visitor sums say over how
  many days they run while the window is only partly counted, and read
  „nicht gezählt" when no day is. A tile's day strip is one image with one
  accessible name in a single hue — a day with nothing is a solid floor, a
  day not counted a dotted one — and the numbers per day are visible text
  in a collapsible „Tageswerte" table with a 44-px opener that fits a
  390-px phone. The answers are read tolerantly (a missing count is
  nothing counted, an unknown field is ignored), and a body without this
  API's `status` — an error body, a proxy's page — degrades to the tile's
  „nicht verfügbar" instead of an error. No vendor is named; those stay
  the owner's. The Impressum's counting
  paragraphs carry the anchors `zaehlung` and `geteilte-links` the tiles
  link to, and its visitor sentence now points to the page.
