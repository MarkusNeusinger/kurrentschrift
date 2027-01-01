"""Which route takes how large a request body, and why — the table `api/body_limit.py` applies.

Every body takes the default of 64 KiB (`DEFAULT_MAX_BODY_BYTES`) unless its
route is named here. A route named here takes more, and only from the admin:
the bound checks the gate's own credential before it grants the larger size, so
a caller without it is held to the default on every route (the reasoning is in
`api/body_limit.py`). Every route listed is admin-gated; a public route that
needed more than the default would need a different answer than this table.

Two kinds of bound:

* **Derived** — the route's schema caps the one field that grows, so the bound
  is that field at its cap as the route's writer encodes it, plus the default as
  room for everything beside it. A test builds each of these bodies and holds it
  under its bound (`tests/test_api_body_limit.py`), so a schema that grows moves
  its bound with it or fails there.
* **Open** — the schema leaves the size open (lists and maps without a cap, or
  a cap so far above the platform's own 32 MiB request limit that it bounds
  nothing). For those the admin's bound IS the platform's own cap,
  `MAX_OPEN_BODY_BYTES`: the bound refuses the admin nothing Cloud Run would
  have taken, so no admin tool loses a payload it could send before.

`tests/test_api_body_limit.py` also walks the app's routes and fails on a route
that takes a body without an explicit decision: named here, or listed there as
one that keeps the default, with the reason.
"""

from __future__ import annotations

import json
import math

from pydantic import BaseModel

from api.body_limit import DEFAULT_MAX_BODY_BYTES, PLATFORM_MAX_BODY_BYTES
from api.routers.eigenhand import MAX_STRIP_BYTES
from api.schemas import LaufformUpsert, LesartFormsIn
from core.lesarten import WORD_MAX


def max_items(model: type[BaseModel], field: str) -> int:
    """The `max_length` a schema field declares — read off the model, so the bound follows the schema."""
    for constraint in model.model_fields[field].metadata:
        cap = getattr(constraint, "max_length", None)
        if cap is not None:
            return int(cap)
    raise LookupError(f"{model.__name__}.{field} declares no max_length")


# The longest text `json.dumps` writes for one float: seventeen significant
# digits, a sign, a point and a three-digit exponent (`-2.2250738585072014e-308`).
# The harvest tools write their numbers with the default `json.dumps`.
LONGEST_FLOAT_CHARS = 24

# One strip image at its cap (`MAX_STRIP_BYTES`, 8 MiB), base64-encoded the way
# `tools.eigenhand.sync --mit-streifen` sends it, plus room for the fields beside
# it (row, size, resolution, crop origin, hash). A real strip is ~350 KB.
MAX_STRIP_BODY_BYTES = 4 * math.ceil(MAX_STRIP_BYTES / 3) + DEFAULT_MAX_BODY_BYTES

# One batch of the dictionary load at its cap (`LesartFormsIn.words`, 20 000
# pairs), every word at the route's `WORD_MAX` and every letter of it the
# costliest one `tools.lesarten.sync` can write: its `json.dumps` keeps
# `ensure_ascii`, so a letter outside the Basic Multilingual Plane (`𝔞`, which
# the route accepts — it counts code points) becomes a surrogate pair of two
# `\uXXXX` escapes, twelve bytes. Each pair is followed by the list's `, `.
# ≈ 15 MiB; a real batch is ~400 KB (`api/schemas.py`).
WIDEST_LETTER = "\U0001d51e"  # 𝔞, MATHEMATICAL FRAKTUR SMALL A
MAX_FORMS_BODY_BYTES = (
    max_items(LesartFormsIn, "words") * (len(json.dumps([WIDEST_LETTER * WORD_MAX, False])) + len(", "))
    + DEFAULT_MAX_BODY_BYTES
)

# One Laufform at its cap (`LaufformUpsert.anchors`, 4096 points), every
# coordinate at its longest as the harvest writes it (`[x, y], ` per point).
# A real one is 120 anchors, ~2 KB.
MAX_LAUFFORM_BODY_BYTES = (
    max_items(LaufformUpsert, "anchors") * (2 * LONGEST_FLOAT_CHARS + len("[, ], ")) + DEFAULT_MAX_BODY_BYTES
)

# Open schemas: the platform's own cap. A smaller number would be a new refusal
# for an admin tool that sends one batch — the harvests with `replace: true`
# after their drafts, the Bestand sync and its archive restore — and none of
# them splits its batch, so it would break the run halfway (Copilot review,
# PR #709). What the bound is for — the anonymous body — stays at 64 KiB on
# these routes as on every other. The cost of a large ADMIN body is unchanged
# from before the bound: parsing costs this process about twelve times a body's
# size (measured 2026-12-10: a 9.2 MiB word-trace push lifted it by 112 MiB),
# so a body much past 8 MiB would crowd the one 512 MiB instance (~254 MiB p99,
# `api/cloudbuild.yaml`). The real bodies are far inside that: the word traces
# of the Sütterlin plate are 1.7 MB as the harvest sends them, their
# occurrences 0.63 MB, the joins 0.11 MB, the Übergangsraum 24 KB, one Fassung
# of the Bestand sync ~2.5 KB.
MAX_OPEN_BODY_BYTES = PLATFORM_MAX_BODY_BYTES

BODY_BOUNDS: dict[tuple[str, str], int] = {
    # Derived.
    ("PUT", "/eigenhand/strips/{hand}/{strip}/{fassung}"): MAX_STRIP_BODY_BYTES,
    ("POST", "/lesarten/dictionary/generations/{gen}/forms"): MAX_FORMS_BODY_BYTES,
    ("PUT", "/sources/{source_id}/templates/{glyph_key}/laufform"): MAX_LAUFFORM_BODY_BYTES,
    # Open — the harvest batches (`tools.laufform.harvest`, `tools.pairlab.harvest`).
    ("PUT", "/sources/{source_id}/instances"): MAX_OPEN_BODY_BYTES,
    ("PUT", "/sources/{source_id}/pair-instances"): MAX_OPEN_BODY_BYTES,
    ("PUT", "/sources/{source_id}/word-instances"): MAX_OPEN_BODY_BYTES,
    # Open — the wizard's strokes: eraser, ink brush and patches, the drawn Weg.
    ("PUT", "/sources/{source_id}/bboxes/{glyph_key}"): MAX_OPEN_BODY_BYTES,
    ("POST", "/sources/{source_id}/templates/{glyph_key}/trace"): MAX_OPEN_BODY_BYTES,
    ("POST", "/sources/{source_id}/templates/{glyph_key}/trace-preview"): MAX_OPEN_BODY_BYTES,
    # Open — the own hand: the Bestand sync grows with the campaign, a Bogen's
    # layout and the Übergangsraum are maps, the Streifen-Pfade lists of paths.
    ("POST", "/eigenhand/fassungen"): MAX_OPEN_BODY_BYTES,
    ("PUT", "/eigenhand/sheets/{hand}/{sheet}"): MAX_OPEN_BODY_BYTES,
    ("PUT", "/eigenhand/uebergangsraum"): MAX_OPEN_BODY_BYTES,
    ("PUT", "/eigenhand/strips/{hand}/{strip}/{fassung}/pfade"): MAX_OPEN_BODY_BYTES,
    ("PATCH", "/eigenhand/strips/{hand}/{strip}/{fassung}/pfade/{box}"): MAX_OPEN_BODY_BYTES,
}
