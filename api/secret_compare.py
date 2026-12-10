"""One constant-time comparison for every shared secret that arrives in a header.

`secrets.compare_digest` accepts two `str` only while both are ASCII; give it a
character above U+007F and it raises `TypeError`. That matters here because a
header value reaches the application latin-1-decoded straight off the wire, so
a caller can put one byte >= 0x80 into `X-Admin-Token` or `X-Origin-Secret` and
turn a cheap 401 or 403 into an unhandled 500: a rejection made expensive,
available to anyone without a credential, and written to the log as an error
with a full traceback every time. `/health` reports the origin gate's verdict
for the request it was asked with, so it answered such a byte with a 500 too.

Encoding both sides first removes the restriction and the whole class of
problem; a configured secret with a non-ASCII character no longer raises either.
It lives in one module because the same header pattern appears at three call
sites (`api/auth.py`, and two in `api/origin_gate.py`), and a comparator that is
correct in two of them is the sort of thing nobody notices.

`presented` is deliberately allowed to be `None` or empty: an absent header is
not a value to compare, it is simply no credential, and it must not be reported
as a coincidental match against an unset secret.

Ported from the sister project anyplot (`api/secret_compare.py`), where the
same comparator guards the same two headers and a third, its cache token.
"""

from __future__ import annotations

import secrets


def secret_matches(presented: str | None, expected: str | None) -> bool:
    """Whether the caller presented exactly `expected`, in constant time.

    False whenever either side is missing, so an unconfigured secret can never
    be satisfied by an absent header — which is what a bare
    `compare_digest("", "")` would do.
    """
    if not presented or not expected:
        return False
    return secrets.compare_digest(presented.encode("utf-8"), expected.encode("utf-8"))
