-- Base view of the machine-read telemetry: one row per machine read, deduplicated by its line id.
--
-- Reads the Log Analytics linked dataset `machine_reads_logs` (the `machine-reads` log bucket, which the sink
-- fills with `jsonPayload.log_type="machine_read"` lines of `kurrentschrift-api` and `kurrentschrift-app`).
-- Cloud Logging may deliver a line twice; both copies carry the line's `line_id` (api/machine_reads.py, nginx's
-- `$request_id`), so the earliest row per id counts. On a crawler hop the API's line carries nginx's id too
-- (`X-Hop-Id`, read only beside the hop proof): when both wrote the same hop — the API finished after nginx's
-- read timeout, or the connection broke after the API answered — nginx's line wins, because its status is the
-- one the crawler got. A query on `_AllLogs` directly (PR 5) must deduplicate the same way.
--
-- The lines are content-free by construction: closed sets, a status and validated ids (the Tafel's
-- `source_id`, a `glyph_key`) only, never an IP address, a user agent, a query string, a raw path or a requested
-- word (docs/proposals/statistik-seite.md §4). nginx writes an empty `verified_category` for an unverified
-- request, which NULLIF folds into the same NULL the API's omitted field reads as; nginx never writes
-- `source_id` or `glyph_key`. `verified_category` is Cloudflare's category string, or `verified` when the zone
-- runs the Free-plan rule pair (infra/cloudflare/README.md), or `other` for a string Cloudflare added later.
--
-- The deduplication spans the whole bucket, which defeats partition pruning: filter a large query on
-- `_AllLogs.timestamp` before the QUALIFY instead of reading through this view.
--
-- Ported from anyplot (`api/telemetry/views/01_reads.sql`), project renamed, catalogue and MCP columns replaced
-- by this site's two ids. Run by the owner after the merge (statistics plan §9 S8).
CREATE OR REPLACE VIEW `kurrentschrift.machine_reads.reads` AS
SELECT
  timestamp AS ts,
  LAX_INT64(json_payload.schema) AS schema_version,
  JSON_VALUE(json_payload.writer) AS writer,
  JSON_VALUE(json_payload.service) AS service,
  JSON_VALUE(json_payload.revision) AS revision,
  JSON_VALUE(json_payload.source) AS source,
  JSON_VALUE(json_payload.line_id) AS line_id,
  JSON_VALUE(json_payload.assistant) AS assistant,
  JSON_VALUE(json_payload.kind) AS kind,
  NULLIF(JSON_VALUE(json_payload.verified_category), '') AS verified_category,
  JSON_VALUE(json_payload.surface) AS surface,
  JSON_VALUE(json_payload.route) AS route,
  JSON_VALUE(json_payload.source_id) AS source_id,
  JSON_VALUE(json_payload.glyph_key) AS glyph_key,
  JSON_VALUE(json_payload.host) AS host,
  JSON_VALUE(json_payload.method) AS method,
  LAX_INT64(json_payload.status) AS status
FROM `kurrentschrift.machine_reads_logs._AllLogs`
WHERE JSON_VALUE(json_payload.log_type) = 'machine_read'
QUALIFY ROW_NUMBER() OVER (
  PARTITION BY JSON_VALUE(json_payload.line_id)
  ORDER BY IF(JSON_VALUE(json_payload.writer) = 'nginx', 0, 1), timestamp
) = 1;
