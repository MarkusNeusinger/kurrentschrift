### Security

- **The code is scanned with CodeQL, on every PR and once a week.**
  `.github/workflows/codeql.yml` analyses the `actions`, `javascript-typescript`
  and `python` code on every PR into `main`, every push to `main`, weekly and
  on demand, and reports to the repository's code scanning, where until now
  there was none. It follows the workflow the sibling repository anyplot runs:
  an advanced setup rather than the default one a settings switch would give,
  so the scan is reviewed in a PR and SHA-pinned like every other action here.
  The two setups exclude each other, so the default setup stays off. Unlike
  anyplot, which leaves its thousands of generated plot scripts out, the
  workflow excludes no path: the one generated set here, the prerendered
  crawler pages, is what the site really serves.
