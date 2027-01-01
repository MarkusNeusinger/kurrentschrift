### Changed

- **The outage mails are switched on.** The owner ran `infra/monitoring/setup.sh` on
  2027-01-01, and a test mail from Google Cloud and one about a failed deploy both
  arrived. `infra/monitoring/README.md` says so, and now warns against following the
  repair steps in the issue that the trial alarm opens: a retry of that old build
  would put old code live.
