### Added

- **The workbench opens with the author's own written words.** `/admin` shows
  every scanned word as its picture with the traced path over it, and under it
  the state of path and letters: missing, proposed by the machine, or done by
  hand. Filters name what is still open, and the words lie by sheet or with all
  copies of one word together. A click opens the word large and hands over to
  the strip editor. Until now the scans sat four clicks deep in a list
  without pictures, so what still had to be curated was not visible anywhere.
- **The strip read counts the letter boundaries of each word.**
  `letter_spans_n` and `letter_spans_authored_n` say how many letters a word has
  been split into and how many of those were placed by hand. Counts only: the
  boundaries themselves stay with the path.

### Changed

- **The workbench has three entries instead of four: Wörter, Bögen and
  Vorlage.** The chart picker moved to `/admin/vorlage` and carries letters,
  joins and chart words as one group; the chart words keep `/admin/woerter` and
  are now called „Tafelwörter“, because „Wörter“ are the written ones. The pages
  about a hand no longer wait for the chart, and the occurrence statistics load
  on the first visit to the chart instead of on every start.
- **The pages about a hand no longer depend on the open chart.** They show the
  hand that was picked, after a reload too, or the only one there is. Before,
  they stood empty as soon as a chart of another script had been open last in
  that browser. A task filed on a written word goes into the basket of its own
  script, and the button for a missing letter opens the chart of that script.
- **The words of the open blind test show neither path nor quality.** All seven
  words of its sheet look alike everywhere in the workbench until the test has
  its entry in the journal, so that nobody can judge them before it.

### Fixed

- **The workbench no longer scrolls sideways on a phone.** A visually hidden
  hint in the scope bar lay outside the bar's own scroll area and widened every
  page with the shortcut switch by 228 px. It now stays inside the bar and is
  still read by a screen reader.
- **The back key no longer throws away a path being drawn by hand.** In the
  strip editor it used to leave the page under the drawing without a word. It
  now closes the editor, through the same question as the close button.
- **A path over an own-hand strip lies on the middle of its pixels.** The
  picture was laid half a pixel too far right and down, so the follower's paths
  stood beside the ink by that much, and a path drawn by hand would have been
  stored that far off its own ink.
- **Two buttons of the sheets page were below the 44 px touch size**, and the
  labels of the scope bar sat above its middle.
