### Fixed

- **Four tests hold a rule instead of the counts of one day.** Each of them
  went red on a correct routine change, and all but the last left no correct
  way to green but editing the test. The sister project had the same problem
  on a larger scale and turned its catalogue counts into rules in November.
  - A new everyday word brings a second everyday wave to the strip plan. The
    test accepted exactly one; it now requires that the everyday strips are
    those of all everyday waves, in order.
  - A quiz word that is removed or gets a corrected Fuge stays on the strips
    that were already planned with it. The test compared every planned word
    with today's curation; it now compares the words that are still curated,
    and a difference on purpose is named in the test. The forms on the frozen
    strips are now pinned like the strips themselves, so a removed word cannot
    lose its Fuge unnoticed.
  - A new public page needs a new migration for the shared-links counter. The
    test compared the page list with the applied migration 0033; it now reads
    the list written out in the newest migration that sets the constraint.
  - A new public page also adds a probe to the daily bot-serving check. The
    test wanted the new count written into the workflow's comment; it now only
    requires that the job timeout covers every probe, and it notices a probe
    it cannot count. Three lower bounds in the same file that stood exactly on
    the day's count are gone too.
- **The daily bot-serving check has room for its real worst case.** The sum
  behind its timeout left out the seconds that `curl` waits between two
  attempts, the checkout and the alarm step. With a few more pages, a server
  that hangs on every probe would have had the run cancelled without an alarm.
  The timeout goes from 68 to 90 minutes; a normal run takes as long as before.
