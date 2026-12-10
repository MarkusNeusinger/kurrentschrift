"""The one comparator for the header secrets (`api/secret_compare.py`).

The HTTP halves — a non-ASCII `X-Admin-Token` is a 401, a non-ASCII
`X-Origin-Secret` a 403 and a `mismatch` on `/health` — live beside the gates
they guard (`tests/test_api_auth.py`, `tests/test_api_origin_gate.py`); this
suite pins the function itself.
"""

from __future__ import annotations

import secrets

import pytest

from api.secret_compare import secret_matches


SECRET = "s3cret-from-the-edge"

# What the app holds after one byte >= 0x80 arrived in a header: the wire bytes
# latin-1-decoded, so a `str` with a character above U+007F.
SEEN = (SECRET[:-1].encode() + b"\xe9").decode("latin-1")


def test_the_str_comparison_it_replaces_raises_on_a_non_ascii_header():
    """The proof that the HTTP tests measure something: a non-ASCII `str` is
    fatal to `compare_digest` and harmless to the encoded compare."""
    with pytest.raises(TypeError):
        secrets.compare_digest(SEEN, SECRET)

    assert secret_matches(SEEN, SECRET) is False
    assert secret_matches(SEEN, SEEN) is True


def test_the_right_value_matches_and_a_near_miss_does_not():
    assert secret_matches(SECRET, SECRET) is True
    assert secret_matches(SECRET[:-1], SECRET) is False
    assert secret_matches(SECRET + "x", SECRET) is False


@pytest.mark.parametrize(
    ("presented", "expected"),
    [(None, SECRET), ("", SECRET), (SECRET, None), (SECRET, ""), (None, None), ("", "")],
    ids=["no-header", "empty-header", "no-secret", "empty-secret", "neither", "both-empty"],
)
def test_a_missing_side_never_matches(presented: str | None, expected: str | None):
    """An unconfigured secret must not be satisfiable by an absent header,
    which is what a bare `compare_digest("", "")` would do. The admin gate
    still answers an unset token with its fail-closed 503 BEFORE it compares."""
    assert secret_matches(presented, expected) is False
