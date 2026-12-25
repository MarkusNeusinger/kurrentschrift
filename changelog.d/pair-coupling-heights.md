### Added

- **Every harvested join now carries its coupling heights and what it does to
  the two letters.** `tools.pairlab.harvest --store-occurrences` stores
  `tail_adapt`, `head_adapt`, the heights at which the ink leaves the one letter
  and reaches the other, and the stroke ends of the two ductus fits in
  `pair_instances.measurements`. The pair rebuild pools them as median, MAD and
  their own count, because touching letters show no ink to read a height off
  and a fit that did not converge measured none.
  The pair lens and the compare tab's „Gemessen" sheet print them, read-only.
  No migration: the columns are JSONB, and aggregates from an older harvest
  simply show no such line.
- **`tools.pairlab.harvest --no-drafts` refreshes the statistics without
  touching `glyph_pairs`.** Every `--apply` run also upserted one unapproved
  draft per pair, which would replace a stored override and take its approval
  away. The new flag writes the occurrences and nothing else, and refuses to run
  without `--store-occurrences` or together with `--approve`.

### Fixed

- **The specimen's coupling heights left out the word's vertical
  registration.** `real_depart_y` and `real_arrive_y` sat up to 0.125 x-heights
  off the frame of the fitted heights that pairlab prints beside them, by a
  different amount per specimen. Both are in the registered word frame now;
  geometry, chamfers and every other harvested number are unchanged.
