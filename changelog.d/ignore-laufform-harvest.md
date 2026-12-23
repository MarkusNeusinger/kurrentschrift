### Security

- **git ignores the files a Laufform harvest writes.** `tools.laufform.harvest`
  writes its drafts, occurrences and word records into the directory it was
  started from, usually the repo root, and no ignore rule covered them. They are
  learned geometry, reserved outside the MIT grant, so one `git add -A` could
  have published them; none ever was. `.gitignore` now names `laufform_*.json`
  and `laufform_*.csv`, and `.gcloudignore` and `.dockerignore` do too, because a
  manual `gcloud builds submit` does not read `.gitignore`. A new test,
  `tests/test_tool_output_paths.py`, fails when a tool spells out a default path
  that git would offer for a commit.
