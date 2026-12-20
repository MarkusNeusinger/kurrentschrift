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
  never adds it in, and names whose days it counts (UTC, or the Plausible
  site's zone); „today" comes from the answer's last day, not the browser's
  clock. A tile's day strip is one image with one accessible name in a
  single hue — a day with nothing is a solid floor, a day not counted a
  dotted one — and the numbers per day are visible text in a collapsible
  „Tageswerte" table with a 44-px opener. The answers are read tolerantly,
  so an older or newer API shape or a foreign body degrades to the tile's
  „nicht verfügbar" instead of an error; while no machine read carries
  Cloudflare's verdict yet, the tile counts the reads in one neutral line
  and names no vendor, which stay the owner's. The Impressum's counting
  paragraphs carry the anchors `zaehlung` and `geteilte-links` the tiles
  link to, and its visitor sentence now points to the page.
