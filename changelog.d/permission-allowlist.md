### Changed

- **Working on Todoist tasks no longer asks for permission each time.**
  `.claude/settings.json` allows reading, adding, changing, rescheduling and
  completing tasks and their comments, under the name the connector has in a
  cloud session and under its local one. Deleting, and every change to
  projects, sections and labels, still asks. The six entries for scheduled
  tasks carried a server name that no longer exists and now match again.
