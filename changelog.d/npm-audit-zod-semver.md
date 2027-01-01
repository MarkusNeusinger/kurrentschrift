### Security

- **Two advisories in the frontend's development tools are closed.** `zod`
  4.4.3 → 4.6.7 (GHSA-mrhx-c7xc-m3w5, high: memory exhaustion while validating
  oversized collections) and the two nested copies of `semver` 6.3.1 → 6.3.2
  (GHSA-rfgr-cjwv-66j6, moderate: a slow regular expression in range parsing).
  Both reach the repo only through `eslint-plugin-react-hooks`, so the site
  never carried them: the build is byte-identical before and after. `npm audit`
  is back to zero.
