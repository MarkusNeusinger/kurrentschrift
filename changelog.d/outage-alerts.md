### Added

- **A failed deploy opens an issue for the owner.** `.github/workflows/deploy-watch.yml`
  waits for the two Cloud Build runs after every push to main and keeps one issue:
  opened when a build fails, hangs or never starts, closed when both services are
  deployed again. `tools/deploywatch` judges the newest build of each service, so a
  docs merge on top of a failed deploy does not read as fine. On 2026-12-10 an API
  deploy had failed and nothing said so.
- **`GET /health/ready` says whether the API can do its job.** It asks the database
  and answers 200, or 503 after five seconds at the latest. `/health` only says that
  the process runs, and stays as it is for the deploy's smoke test.
- **The outage mails, as a script the owner runs once.** `infra/monitoring/setup.sh`
  creates two uptime checks (site, API with database) and three alerts in Google
  Cloud Monitoring, sends a test mail on request, and brings an earlier run up to
  date instead of adding to it. Neither check is counted as a crawler in the
  page statistics.

### Fixed

- **The bot-serving alarm reaches somebody.** Its issue was opened without an
  assignee in a repository nobody watches, so GitHub had nobody to mail. It is now
  assigned to the owner, and the check no longer takes a stranger's issue of the same
  title for its own.
- **The browser checks wait for a slow Chrome.** On the CI runners it takes between
  one and more than fifteen seconds to start, and the limit was fifteen, so the "App
  image" job could fail on any pull request. It is sixty now, and a Chrome that ends
  before it is up is reported at once with its exit code.
