### Changed

- **The daily bot check asks as Yandex and Baidu too, and names a Cloudflare
  challenge.** nginx fetches every prerendered page from
  `api.kurrentschrift.ink` through the edge, with the crawler's user agent but
  from a Google address. On anyplot's zone two managed rules took that for a
  forged crawler and challenged it, and its check stayed green because it asked
  as Googlebot. `.github/workflows/bot-serving-check.yml` now probes both, says
  "Cloudflare challenged nginx's hop" instead of reporting a broken page, and
  otherwise follows anyplot's version again: the `/.well-known/llms.txt`
  redirect, the three user agents missing from the list (`Amzn-User`,
  `meta-externalagent`, `xAI-Bot`), one run at a time, and no alarm issue
  opened or closed from a branch.

### Fixed

- **A single probe that times out no longer ends the daily bot check
  unnamed.** GitHub runs a step with `bash -e`, so a failed `curl` in an
  assignment stopped the run on the spot: no error line said which probe it
  was, and every later check was left out.
