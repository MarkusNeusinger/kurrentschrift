### Changed

- **A confirmed complaint closes with the test that now guards it.** When an
  item of the Auftragskorb was reproduced in full or in part and is closed as
  `done`, its `resolution` also carries `Test:` — a new pytest or vitest case
  that is red without the fix, or an existing wordbench sample ID with its
  value before and after where no test case is possible, or `keiner:` with the
  reason. The test case comes first because CI never runs the bench, so only a
  test fails on its own when the complaint returns. It stays a convention of
  the `/work-basket` skill: no new field, no migration, and the API does not
  check it.
