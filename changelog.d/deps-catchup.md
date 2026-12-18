### Security

- **Eight dependency bumps that Dependabot left behind, landed in one lock
  refresh.** aiohttp 3.14.5 (with yarl 1.25.1), certifi 2026.11.20,
  dnspython 2.9.2, Mako 1.4.3, multidict 6.9.1 and pyasn1 0.6.5 in `uv.lock`;
  cross-spawn 7.1.2 and undici 8.14.1 in `app/package-lock.json`. Their
  Dependabot PRs had gone red on the since-retired Stand-block date check and
  did not answer a rebase request; multidict stays on 6.x, the version its
  PR asked for, rather than the 7.x major the resolver would pick.
