### Fixed

- **The deploy alarm no longer cries early, and no longer misses a failure.** The
  sibling repo took it over and found six gaps. A build may now start 45 minutes late
  before it counts as missing (ten before; Cloud Build has been 34 late there). A
  daily run catches a merge whose message carries a CI skip marker, which starts
  neither a build nor the watch. One failed call to GitHub at the deadline no longer
  ends the run without an alarm. A second build that Cloud Build refuses outright is
  reported although it shares its address with the first. A look back from an older
  commit no longer closes main's open issue. And the issue says what to do when only
  the report of a finished build got lost.
- **A later run of `infra/monitoring/setup.sh` leaves the mails where they go.**
  Without an address it moved every alert to the account that ran it. That is now
  only what a first run does.
