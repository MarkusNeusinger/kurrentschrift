#!/usr/bin/env bash
# Sets up the outage mails in Google Cloud Monitoring: two uptime checks, three
# alert policies, one e-mail address. What they watch: README.md beside this file.
#
#   bash infra/monitoring/setup.sh [E-MAIL]              set up, or bring up to date
#   bash infra/monitoring/setup.sh --test-mail [E-MAIL]  the same, plus an alert that fires at once
#
# Run by the owner in Cloud Shell, where `gcloud` is logged in. Without an
# address the first run sends the mails to the account that runs it, and a later
# one leaves them where they go: the repository is public, so no address is
# written down here. Running it again is safe. Everything else is found by its
# display name and overwritten with what this file says, so change a threshold
# here and not in the console.
set -euo pipefail
# Without it a failure inside `$(…)` would go unnoticed: Bash switches `-e` off
# in there.
shopt -s inherit_errexit

PROJECT="${PROJECT:-kurrentschrift}"

# Minutes between two rounds, seconds a probe may take. At least three regions
# are required; an alert needs two of them to fail, so that one lost packet
# somewhere wakes nobody.
PERIOD=5
TIMEOUT=10
REGIONS="europe,usa-virginia,usa-iowa"

die() {
  echo "error: $*" >&2
  exit 1
}

test_mail=false
if [ "${1:-}" = "--test-mail" ]; then
  test_mail=true
  shift
fi
[ $# -le 1 ] || die "one e-mail address at most"
EMAIL="${1:-}"

an_address() {
  [[ "$EMAIL" == ?*@?*.?* ]] || die "'$EMAIL' is no e-mail address: bash $0 you@example.org"
}
[ $# -eq 0 ] || an_address

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

# gcloud, for this project, and never with a question.
gc() {
  gcloud "$@" --project="$PROJECT" --quiet
}

# The one resource of that display name, or nothing. Display names are not
# unique in Cloud Monitoring, and picking one of two would leave the other to
# go on sending mails.
only_one() {
  [ "$(wc -l <<< "$2")" -le 1 ] || die "more than one '$1' in $PROJECT; delete the extra ones in the console first"
  echo "$2"
}

# A check on something that is already broken would start with an alarm. This
# also catches the script being run before the API with /health/ready is live.
answers() {
  local url="$1" text="$2" body
  body=$(curl -fsS --max-time "$TIMEOUT" "$url") || die "$url does not answer right now"
  [[ "$body" == *"$text"* ]] || die "$url answers, but without '$text'"
}

# Prints the id of the uptime check, which the alert's filter needs.
uptime_check() {
  local name="$1" host="$2" path="$3" text="$4" found
  found=$(gc monitoring uptime list-configs --filter="displayName=\"$name\"" --format="value(name.basename())")
  found=$(only_one "$name" "$found")
  if [ -n "$found" ]; then
    # For a check that sends a header one day: this command (594) writes the
    # whole check anew and loses a header whose value did not change.
    gc monitoring uptime update "$found" --path="$path" --validate-ssl=true --set-status-codes=200 \
      --matcher-type=contains-string --matcher-content="$text" \
      --period="$PERIOD" --timeout="$TIMEOUT" --set-regions="$REGIONS" >&2
    echo "$found"
    return
  fi
  gc monitoring uptime create "$name" \
    --resource-type=uptime-url --resource-labels="host=$host,project_id=$PROJECT" \
    --protocol=https --port=443 --path="$path" --request-method=get --validate-ssl=true --status-codes=200 \
    --matcher-type=contains-string --matcher-content="$text" \
    --period="$PERIOD" --timeout="$TIMEOUT" --regions="$REGIONS" --format="value(name.basename())"
}

# The policy on stdin, created or replaced.
policy() {
  local name="$1" found
  cat > "$work/policy.json"
  found=$(gc monitoring policies list --filter="displayName=\"$name\"" --format="value(name)")
  found=$(only_one "$name" "$found")
  if [ -n "$found" ]; then
    gc monitoring policies update "$found" --policy-from-file="$work/policy.json" > /dev/null
  else
    gc monitoring policies create --policy-from-file="$work/policy.json" > /dev/null
  fi
  echo "alert ready: $name"
}

# Google's own condition for a failed uptime check: count the regions whose
# newest probe failed. Longer than one round (7 > 5 minutes), so every failed
# probe has been repeated before a mail goes out.
unreachable() {
  local name="$1" check="$2" text="$3"
  policy "$name" << JSON
{
  "displayName": "$name",
  "severity": "CRITICAL",
  "combiner": "OR",
  "notificationChannels": ["$channel"],
  "documentation": {"mimeType": "text/markdown", "content": "$text"},
  "alertStrategy": {"autoClose": "1800s", "notificationPrompts": ["OPENED", "CLOSED"]},
  "conditions": [{
    "displayName": "Two regions get no good answer",
    "conditionThreshold": {
      "filter": "metric.type=\"monitoring.googleapis.com/uptime_check/check_passed\" AND metric.label.check_id=\"$check\" AND resource.type=\"uptime_url\"",
      "aggregations": [{
        "alignmentPeriod": "1200s",
        "perSeriesAligner": "ALIGN_NEXT_OLDER",
        "crossSeriesReducer": "REDUCE_COUNT_FALSE",
        "groupByFields": ["resource.label.*"]
      }],
      "comparison": "COMPARISON_GT",
      "thresholdValue": 1,
      "duration": "420s",
      "trigger": {"count": 1}
    }
  }]
}
JSON
}

SITE_CHECK="Kurrentschrift site"
API_CHECK="Kurrentschrift API with database"
TEST_ALERT="Kurrentschrift test mail"

answers "https://kurrentschrift.ink/index.html" '<div id="root">'
answers "https://api.kurrentschrift.ink/health/ready" '"status":"ready"'

gc services enable monitoring.googleapis.com

# Without an address: the one the alerts have, or a run from another account
# would quietly take the mails along. Only a first run falls back to the account.
# Below, every alert gets one channel, so a second one added in the console must
# not be dropped without a word.
if [ -z "$EMAIL" ]; then
  channel=$(gc monitoring policies list --filter='displayName ~ "^Kurrentschrift"' \
    --flatten="notificationChannels[]" --format="value(notificationChannels)" | sed '/^$/d' | sort -u)
  [ "$(wc -l <<< "$channel")" -le 1 ] ||
    die "the alerts do not all go to one channel; name the address they should go to: bash $0 you@example.org"
  if [ -n "$channel" ]; then
    EMAIL=$(gc beta monitoring channels describe "$channel" --format="value(labels.email_address)")
  else
    EMAIL=$(gcloud config get-value account 2>/dev/null)
  fi
  an_address
fi
echo "project $PROJECT, mails to $EMAIL"

channel=$(gc beta monitoring channels list --type=email --filter="labels.email_address=\"$EMAIL\"" --format="value(name)")
channel=$(only_one "$EMAIL" "$channel")
if [ -z "$channel" ]; then
  channel=$(gc beta monitoring channels create --type=email --display-name="Kurrentschrift outages" \
    --channel-labels="email_address=$EMAIL" --format="value(name)")
fi
echo "mail channel ready"

# /index.html and not /: the same file through the same gate, on a path that no
# link of ours names. app/nginx.conf knows this check by path and user agent and
# keeps it out of the crawler statistics ($own_uptime_check), so a new path here
# is a new path there.
site=$(uptime_check "$SITE_CHECK" kurrentschrift.ink /index.html '<div id="root">')
echo "uptime check ready: $SITE_CHECK"
api=$(uptime_check "$API_CHECK" api.kurrentschrift.ink /health/ready '"status":"ready"')
echo "uptime check ready: $API_CHECK"

unreachable "Kurrentschrift: the site is down" "$site" \
  "https://kurrentschrift.ink does not answer. Logs: Cloud Run, service kurrentschrift-app. If the service looks healthy, look at Cloudflare."
unreachable "Kurrentschrift: the API or its database is down" "$api" \
  "https://api.kurrentschrift.ink/health/ready does not answer with ready. If https://api.kurrentschrift.ink/health still answers, the API runs and the database is what is missing. Logs: Cloud Run, service kurrentschrift-api."

# More than six errors in ten minutes, counted per service over all revisions.
# Six is what one failing probe of a deploy's smoke test makes: `--retry 5` in
# api/cloudbuild.yaml and app/cloudbuild.yaml, against a revision no visitor gets.
# The metric only knows requests that reached a container, so a service that
# cannot start shows up in the uptime check and not here.
policy "Kurrentschrift: server errors" << JSON
{
  "displayName": "Kurrentschrift: server errors",
  "severity": "ERROR",
  "combiner": "OR",
  "notificationChannels": ["$channel"],
  "documentation": {"mimeType": "text/markdown", "content": "More than six requests in ten minutes ended with a 5xx. The smoke test of a failed deploy and the uptime checks count as well, so look first for an open issue named 'A deploy to production failed' and for a mail about the database. Logs: Cloud Run, the service named above, severity Error."},
  "alertStrategy": {"autoClose": "1800s", "notificationPrompts": ["OPENED", "CLOSED"]},
  "conditions": [{
    "displayName": "More than six 5xx answers in ten minutes",
    "conditionThreshold": {
      "filter": "metric.type=\"run.googleapis.com/request_count\" AND resource.type=\"cloud_run_revision\" AND metric.label.response_code_class=\"5xx\"",
      "aggregations": [{
        "alignmentPeriod": "600s",
        "perSeriesAligner": "ALIGN_SUM",
        "crossSeriesReducer": "REDUCE_SUM",
        "groupByFields": ["resource.label.service_name"]
      }],
      "comparison": "COMPARISON_GT",
      "thresholdValue": 6,
      "duration": "60s",
      "evaluationMissingData": "EVALUATION_MISSING_DATA_INACTIVE",
      "trigger": {"count": 1}
    }
  }]
}
JSON

if $test_mail; then
  # True as long as the site is up, so it fires within minutes.
  policy "$TEST_ALERT" << JSON
{
  "displayName": "$TEST_ALERT",
  "severity": "WARNING",
  "combiner": "OR",
  "notificationChannels": ["$channel"],
  "documentation": {"mimeType": "text/markdown", "content": "Nothing is wrong. This mail shows that alerts arrive. Run setup.sh once more without --test-mail to remove the test alert."},
  "conditions": [{
    "displayName": "The site is up",
    "conditionThreshold": {
      "filter": "metric.type=\"monitoring.googleapis.com/uptime_check/check_passed\" AND metric.label.check_id=\"$site\" AND resource.type=\"uptime_url\"",
      "aggregations": [{
        "alignmentPeriod": "1200s",
        "perSeriesAligner": "ALIGN_NEXT_OLDER",
        "crossSeriesReducer": "REDUCE_COUNT_TRUE",
        "groupByFields": ["resource.label.*"]
      }],
      "comparison": "COMPARISON_GT",
      "thresholdValue": 0,
      "duration": "0s",
      "trigger": {"count": 1}
    }
  }]
}
JSON
  echo "A test mail should arrive within about 15 minutes. Then run this script again without --test-mail."
else
  leftover=$(gc monitoring policies list --filter="displayName=\"$TEST_ALERT\"" --format="value(name)")
  for name in $leftover; do
    gc monitoring policies delete "$name"
    echo "test alert removed"
  done
fi

echo "done: https://console.cloud.google.com/monitoring/uptime?project=$PROJECT"
