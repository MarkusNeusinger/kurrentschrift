# Monitoring — how an outage or a failed deploy reaches the owner

> **Status (2027-01-01): set up, and both mail paths tried out.** The owner ran
> `setup.sh`. Google's probes reach the site and the API through Cloudflare and get
> a 200. The test mail was there within six minutes of the run, the mail about a
> failed deploy within four minutes of starting the trial below.
>
> English, like the other READMEs outside `docs/`
> (`docs/reference/sprachregelung.md` §1).

## What sends a mail

| What went wrong | Who notices | How fast |
|---|---|---|
| The site does not answer | uptime check on `https://kurrentschrift.ink/index.html` | 10 to 15 minutes |
| The API is down, or its database is | uptime check on `https://api.kurrentschrift.ink/health/ready` | 10 to 15 minutes |
| Pages load, but requests fail with a 5xx | alert on Cloud Run's request count: more than six errors of one service in ten minutes | a few minutes |
| A merge did not reach production | `.github/workflows/deploy-watch.yml`, which opens an issue assigned to the owner | when the builds of both services are over; after 45 minutes if one never starts, after 110 if one never ends |
| Crawlers get a broken page | `.github/workflows/bot-serving-check.yml`, the same way | once a day |

The first three are set up by `setup.sh` and send a second mail when it is over.
The two issues close themselves.

Deploy Watch runs after every push to main and every morning. The morning run is
for a merge whose message carries `[skip ci]`: that starts neither a build nor a
workflow, and since a pull request's description becomes the message here, quoted
release notes are enough. As long as a deploy is missing, that run is red each
morning, but it mails again only if something new has happened.

Both uptime checks go through Cloudflare like a visitor, so they also see a
broken edge or an origin gate that refuses everybody. They ask from three
regions every five minutes; an alert needs two regions to fail, and to fail
again on the next round. One lost packet, a restart or a deploy sends nothing.

The count of server errors cannot tell visitors from machines. The smoke test of a
failed deploy asks a revision that nobody else gets, and with the database gone the
uptime check's own 503s count too. One cause can therefore send two mails.

## Setting it up

Once, and only after `/health/ready` is live (the script checks that first). In
[Cloud Shell](https://shell.cloud.google.com/?project=kurrentschrift):

```bash
git clone --depth 1 https://github.com/MarkusNeusinger/kurrentschrift.git
bash kurrentschrift/infra/monitoring/setup.sh --test-mail
```

The mails go to the account that runs the script first. Another address can be given
as the last argument, then or later; a run without one leaves the mails where they
go. `--test-mail` adds an alert that fires at once, because Google
has no other way to try a mail address out. When the mail has arrived (from
`alerting-noreply@google.com`), run the script again without the flag, which
removes the test alert:

```bash
bash kurrentschrift/infra/monitoring/setup.sh
```

Then look at the [uptime checks](https://console.cloud.google.com/monitoring/uptime?project=kurrentschrift):
every region should be green. If they fail while the site opens in a browser:

- A `403` is Cloudflare. Security → Events names the rule. Google's checks always
  come as `GoogleStackdriverMonitoring-UptimeChecks`, which the zone let through
  on 2026-12-25.
- An SSL handshake error is the certificate check. Google documents that it can
  refuse valid certificates of a certain kind (AIA), and does not say whether ours
  is one. Clear "Validate SSL certificates" in both checks and delete the two
  `--validate-ssl=true` in the script. Do not write `--validate-ssl=false`:
  `gcloud` 594 reads any value as true.

**Change a threshold in `setup.sh`, not in the console.** Each run overwrites what
it finds under the same name. Cloud Shell keeps the first clone, so after the change
is merged:

```bash
git -C kurrentschrift pull && bash kurrentschrift/infra/monitoring/setup.sh
```

The two GitHub alarms need no setup, but one test, because the mail depends on the
account's own settings. Start
[Deploy Watch](https://github.com/MarkusNeusinger/kurrentschrift/actions/workflows/deploy-watch.yml)
by hand with `56c0860`, a deploy that failed on 2026-12-10. It opens the issue, and
the mail should follow within minutes. Nothing is broken then, so leave the steps in
that issue alone: a retry of the old build would put the code of that day live. A
second run with `main` closes the issue. No mail? In the
[notification settings](https://github.com/settings/notifications), "Email" has to be
on under "Participating, @mentions and custom", and the repository must not be set to
"Ignore" in its Watch menu.

## When a mail comes

1. Open the site and <https://api.kurrentschrift.ink/health>. If `/health` answers
   and `/health/ready` does not, the API runs and the database is missing: look at
   the Cloud SQL instance, which this site shares with anyplot.ai.
2. Was something deployed just before? An open issue named "A deploy to production
   failed" says so. The way back is the previous revision: Cloud Run → service →
   Revisions → Manage traffic.
3. Otherwise read the logs of the service that the mail names (Cloud Run → Logs,
   severity Error).

## What it costs

Nothing today. Two checks from three regions are about 54,000 runs a month, and a
project has one million free. Alert policies cost nothing until September 2027 at
the earliest; from then on the two on uptime checks stay free, and the one on
server errors costs less than a dollar a month
([Google's prices](https://cloud.google.com/products/observability/pricing), read
on 2026-12-25).

## What it does not see

- A page that loads and is broken in the browser. The check reads the HTML and runs
  no script.
- A service that cannot start does not appear among the server errors, because
  Cloud Run counts only requests that reached a container. The uptime checks cover
  that.
- Cloudflare's Always Online could answer with an archived copy while the origin
  cannot be reached at all. It must stay off (Caching → Configuration).
