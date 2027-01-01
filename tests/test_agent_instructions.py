"""The agent instructions must keep pointing at things that exist.

`CLAUDE.md` and `.github/copilot-instructions.md` both open with the claim
that they stay in sync, and both are read as binding shorthand — CLAUDE.md is
loaded into every Claude Code session, copilot-instructions.md into every
Copilot review. Until now nothing checked either claim, and the drift was
real: a `Pre-commit hooks: none configured yet` line survived nine months
after the hooks landed, table and router lists fell behind their migrations,
and a §-renumbering in a design doc would have broken both files silently.

Three cheap pins, none of which needs the DB or the network:

1. every backtick-quoted repo path in the five agent-facing files resolves;
2. every `file.md` §N reference resolves to a `## N.` heading in that file;
3. the rules that are supposed to be mirrored are present on BOTH sides.

(3) is deliberately a keyword pin, not a text diff: the two files address
different audiences and paraphrase each other, so requiring byte equality
would force false uniformity. What it does catch is a rule silently living
in only one of them — the failure mode the 2026-09-02 audit found five times
over.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from tests.checkout_files import checkout_files


REPO_ROOT = Path(__file__).resolve().parent.parent

CLAUDE_MD = REPO_ROOT / "CLAUDE.md"
COPILOT_MD = REPO_ROOT / ".github" / "copilot-instructions.md"

GUARDRAILS_MD = REPO_ROOT / ".claude" / "guardrails.md"

AGENT_FILES = [
    CLAUDE_MD,
    COPILOT_MD,
    GUARDRAILS_MD,
    REPO_ROOT / ".claude" / "commands" / "prime.md",
    REPO_ROOT / ".claude" / "commands" / "start.md",
]

_BACKTICKED = re.compile(r"`([^`\n]+)`")

# A backticked span is only treated as a path when it looks like one and
# carries no shell/placeholder syntax. Everything else in backticks is a
# command, an identifier, a header name or a value.
_PATH_SHAPED = re.compile(r"^[\w./@-]+$")
_FILE_SUFFIXES = {
    ".md",
    ".py",
    ".ts",
    ".tsx",
    ".json",
    ".yml",
    ".yaml",
    ".toml",
    ".cff",
    ".txt",
    ".lock",
    ".gz",
    ".conf",
    ".js",
    ".mjs",
    ".html",
}

# §-references name their file either as a backticked path or by bare
# basename ("architektur.md §8"); both forms are resolved against docs/. The
# gap is kept tiny on purpose — a wider one starts matching a § that belongs
# to a different document mentioned earlier in the same sentence.
#
# A reference may be a RANGE ("architektur.md §3–§6"), and a range asserts
# every section in it. Capturing only the first number would let a
# renumbering at the far end pass unnoticed while this file claims each §
# reference is pinned.
_SECTION_REF = re.compile(r"([\w-]+\.md)`?\s?§\s?(\d+)(?:\s?[–—-]\s?§?\s?(\d+))?")


def _cited_sections(text: str) -> list[tuple[str, str]]:
    """(document, section number) for every § reference, ranges expanded."""
    cited: list[tuple[str, str]] = []
    for doc_name, first, last in _SECTION_REF.findall(text):
        start = int(first)
        end = int(last) if last else start
        # A descending or absurd range is a typo, not a claim about sections;
        # fall back to the single number rather than inventing assertions.
        if not start <= end <= start + 40:
            end = start
        cited.extend((doc_name, str(n)) for n in range(start, end + 1))
    return cited


# Paths the guides name deliberately although they are absent: a gitignored
# local file, one named precisely to say it does not exist, and the two
# commit-class-3 directories that the licensing rules define ahead of the
# first file that will live in them.
_KNOWN_ABSENT = {"app/.env", "app/src/constants.ts", "/data/derived/from-cc-by/", "/data/derived/from-nc-sa/"}


def _looks_like_path(token: str) -> bool:
    """Only multi-segment paths are checked.

    A bare basename (`compose.py`, `SOURCE.md`) is prose shorthand in these
    files, not a location claim — pinning those would force every mention to
    carry a full path and make the guides harder to read, which is the
    opposite of the point.
    """
    if not _PATH_SHAPED.match(token) or token.startswith(("http", "@")):
        return False
    if token in _KNOWN_ABSENT:
        return False
    # The guides write repo-root paths with a leading slash (`/data/sources/`)
    # and sub-paths bare (`core/shaping.py`); normalise both to
    # repo-relative, then require at least two segments so that a bare
    # directory mentioned inside a sentence about its parent (`database/`
    # under core/) is not read as a top-level claim.
    normalised = token.strip("/")
    if "/" not in normalised:
        return False
    return token.endswith("/") or Path(token).suffix in _FILE_SUFFIXES


def _candidate_paths(text: str) -> set[str]:
    return {tok for tok in _BACKTICKED.findall(text) if _looks_like_path(tok)}


def _flat(text: str) -> str:
    """Lowercased with runs of whitespace collapsed.

    Both guides hard-wrap their prose, so a rule's phrase is regularly split
    across two lines; matching the raw text would report a rule as missing
    purely because of where the line broke.
    """
    return re.sub(r"\s+", " ", text).lower()


@pytest.mark.parametrize("path", AGENT_FILES, ids=lambda p: p.name)
def test_agent_file_exists(path: Path) -> None:
    assert path.is_file(), f"{path} is referenced as an agent instruction file"


@pytest.mark.parametrize("agent_file", AGENT_FILES, ids=lambda p: p.name)
def test_backticked_paths_resolve(agent_file: Path) -> None:
    """Every backticked repo path in the agent instructions exists.

    A path that has moved makes the instruction actively misleading — the
    agent follows it, finds nothing, and improvises.
    """
    missing = sorted(
        token
        for token in _candidate_paths(agent_file.read_text(encoding="utf-8"))
        if not (REPO_ROOT / token.strip("/")).exists()
    )
    assert not missing, f"{agent_file.name} points at paths that do not exist: {missing}"


@pytest.mark.parametrize("agent_file", AGENT_FILES, ids=lambda p: p.name)
def test_section_references_resolve(agent_file: Path) -> None:
    """Every `<doc>.md §N` reference hits a `## N.` heading in that doc.

    Renumbering a design doc otherwise breaks both agent files silently.
    """
    text = agent_file.read_text(encoding="utf-8")
    docs = {p.name: p for p in (REPO_ROOT / "docs").rglob("*.md")}

    broken: list[str] = []
    for doc_name, number in _cited_sections(text):
        doc = docs.get(doc_name)
        if doc is None:
            continue  # not a docs/ file; the path pin covers its existence
        headings = re.findall(r"^##+ (\d+)\.", doc.read_text(encoding="utf-8"), re.M)
        if number not in headings:
            broken.append(f"{doc_name} §{number}")

    assert not broken, f"{agent_file.name} cites sections that do not exist: {broken}"


# A figure its source prints on demand: a token cost ("≈ 15k") or the number of
# entries a register holds ("134 dated entries"). Not a section number or part
# of a name: "the §14 entries" and "top-10 entries" count nothing.
_COPIED_FIGURE = re.compile(r"(?<![\w§#.-])\d+(?:\.\d+)?k\b|(?<![\w§#.-])\d+ (?:\w+ )?entries\b")


@pytest.mark.parametrize("guide", [CLAUDE_MD, COPILOT_MD], ids=lambda p: p.name)
def test_the_reading_section_copies_no_figure(guide: Path) -> None:
    """The reading section points at a count or a cost; it never states one.

    `tools.docs_budget report` prints what a reading path costs, and the
    Kurzglossar and the journal carry their own entry counts. Nothing compares
    a copy in a guide with those, so it is wrong from the next entry on — while
    a session plans its context by it.
    """
    text = guide.read_text(encoding="utf-8")
    section = re.search(r"^## read these before substantive work$.*?(?=^## )", text, re.M | re.S | re.I)
    assert section, f"{guide.name}: the reading section was renamed — update this pin"
    copied = _COPIED_FIGURE.findall(_flat(section.group()))
    assert not copied, f"{guide.name} copies figures into its reading section: {copied}"


# Rules that must reach BOTH audiences. Each entry is a human-readable name
# plus the keywords that identify the rule in either file's own wording; a
# rule counts as present when every keyword appears (case-insensitively).
MIRRORED_RULES = {
    "never commit on main": ["never commit on `main`"],
    "changelog fragment per PR": ["changelog.d/", "changelog (fragment)"],
    "new terms go in the glossary": ["glossar.md"],
    # Two keywords, because the rule has two halves that rot separately.
    # The first is the carve-out itself; the second is the boundary that
    # keeps it narrow — and it has to be this exact phrase, not "schema
    # keys stay english", which both guides ALSO carry in the unrelated
    # "characters are data, not code" rule and would therefore stay green
    # with the whole carve-out deleted.
    "German Fachbegriff may be an identifier": ["no established english term", "carve-out is for identifiers only"],
    "closing keyword for issues": ["fixes #n"],
    "sibling-repo transfer": ["anyplot", "same round"],
    "use asymmetric findings": ["asymmetric finding"],
    "author authors in the prod admin": ["prod admin"],
    "prod-touching needs confirmation": ["cloud sql ddl"],
    "don't re-request a Copilot review": ["re-request a copilot review"],
    "manual author tasks go to Todoist": ["todoist"],
    "never echo secrets": ["never echo secret"],
    "archive snapshots are create-only": ["create freely, never destroy"],
    "hand-drawn strip paths are outside a snapshot": ["eigenhand_strips.pfade"],
    "a new GET route is classified": ["a new get route is entered there"],
    # "heredoc" and not "--no-verify": the latter also appears in the
    # pre-commit paragraph, so it would stay green if this rule vanished.
    "no heredoc/sed edits to tracked files": ["heredoc"],
    "perfect result over fast one": ["the perfect result"],
    "rejected measures name rescue paths": ["rescue path"],
    "pin BLAS threads": ["openblas_num_threads"],
    "no AI disclosure on the site": ["ki-gestützt entwickelt"],
    "legibility over period": ["legibility over period"],
    "copyleft word lists are server data": ["lesart_forms", "igerman98"],
    "never merge a PR yourself": ["never merge a pr yourself"],
    "see the live site start after an app merge": ["run boot-smoke -- --base https://kurrentschrift.ink"],
    "core PRs quote bench numbers": ["bench numbers"],
    "no state-management framework": ["redux"],
    "do not silently diverge": ["silently diverge"],
    "codecov is a reviewer": ["codecov"],
    # A §14 entry goes into `messjournal.md`, where §14 is the only section:
    # appending at the file end is right again. It was not while a `## 15.`
    # stood behind it — five sep02 rounds fell out of the journal that way
    # (repaired 2026-09-03, journal moved into its own file 2026-09-04).
    "§14 entries go into the journal file": ["messjournal.md", "closed section"],
    # The two halves of keeping agents off the shared database: no DDL as a
    # setup step, and no .env borrowed from the main checkout by a worktree.
    "no alembic upgrade head as a setup step": ["`alembic upgrade head` as a setup step"],
    ".env only from the checkout root": ["`.env` is read only from the checkout root", "tests/test_dotenv_path.py"],
    "no test opens a connection": ["no test opens a connection", "tests/production_guard.py"],
}


def test_guardrails_split_stays_subordinate() -> None:
    """The rationale file must stay a companion, never become the rule.

    Two ways this split rots: CLAUDE.md loses the pointer, so nobody finds the
    rationale; or `.claude/guardrails.md` starts reading like the authority,
    so a rule ends up living only there — where no session loads it.
    """
    claude = _flat(CLAUDE_MD.read_text(encoding="utf-8"))
    guardrails = _flat(GUARDRAILS_MD.read_text(encoding="utf-8"))

    assert ".claude/guardrails.md" in claude, "CLAUDE.md no longer points at the rationale file"
    assert "is the rule and this is the commentary" in guardrails, (
        ".claude/guardrails.md must state that CLAUDE.md wins — without it the "
        "companion file starts reading like the authority"
    )


# Every `##` section of `.claude/guardrails.md` → a phrase that must appear in
# CLAUDE.md, where the binding one-liner lives. The map is explicit on purpose:
# adding a section to the companion file fails the test until its rule is
# registered here, and registering it forces you to name the CLAUDE.md line it
# belongs to. A disclaimer sentence alone would not have caught that.
GUARDRAIL_SECTION_ANCHORS = {
    "Fixes #N in the PR body": "fixes #n",
    "Carry a good solution to the sibling repo": "sibling repo",
    "Use an asymmetric finding, don't discard it": "asymmetric finding",
    "The author authors in the PROD admin": "prod admin",
    "Changelog fragments": "changelog.d/",
    "Don't re-request a Copilot review after every push": "re-request a copilot review",
    "Prod-touching actions need explicit in-session confirmation first": "prod-touching",
    "Archive snapshots: create freely, never destroy": "create freely, never destroy",
    "Edit repo files with Edit/Write, never heredocs or sed": "heredoc",
    "Manual author tasks go to Todoist": "todoist",
    "The perfect result, not the fast one": "the perfect result",
    "Every rejected measure names its rescue paths": "rescue path",
    "The author merges PRs live": "merges prs live",
    "Restarting a mandated branch after its squash-merge": "restarting a mandated branch",
    "Delegated agents run on Opus by default": "opus by default",
    "Pin BLAS threads for solver measurement runs": "openblas_num_threads",
}


def _guardrail_sections() -> list[str]:
    return re.findall(r"^## (.+)$", GUARDRAILS_MD.read_text(encoding="utf-8"), re.M)


def _claude_guardrail_bullets() -> str:
    """The "Working guardrails" section of CLAUDE.md, flattened.

    The anchors below are searched HERE and not in the whole file, because
    several of these phrases also occur elsewhere in CLAUDE.md — "create
    freely, never destroy" appears in the skill-routing table too, so a
    whole-file search would stay green even if the binding bullet were
    deleted. The pin is only worth something if it proves the rule is still
    in the list of rules.
    """
    text = CLAUDE_MD.read_text(encoding="utf-8")
    start = text.index("## Working guardrails")
    end = text.index("\n## ", start + 1)
    return _flat(text[start:end])


def test_every_companion_section_is_registered() -> None:
    """A new section in the companion file must be registered, both ways.

    Unregistered section → a rule could live only where no session loads it.
    Registered but absent section → the map grants cover to nothing and rots.
    """
    sections = set(_guardrail_sections())
    registered = set(GUARDRAIL_SECTION_ANCHORS)
    assert not sections - registered, f"unregistered sections in guardrails.md: {sorted(sections - registered)}"
    assert not registered - sections, f"registered but missing from guardrails.md: {sorted(registered - sections)}"


@pytest.mark.parametrize("section", sorted(GUARDRAIL_SECTION_ANCHORS), ids=lambda s: s[:40])
def test_companion_section_has_a_binding_rule(section: str) -> None:
    """Each rationale section maps to a rule stated in CLAUDE.md's guardrails."""
    anchor = GUARDRAIL_SECTION_ANCHORS[section]
    assert anchor.lower() in _claude_guardrail_bullets(), (
        f"guardrails.md § {section!r} has no binding counterpart in CLAUDE.md's "
        f"Working guardrails (looked for {anchor!r}) — the rule would live only "
        "in the companion file, which no session loads"
    )


def _instruction_files(root: Path) -> list[Path]:
    """Every markdown file an agent loads as instructions in the checkout at `root`.

    The two guides, the rationale file, the slash commands and every skill —
    but not the worktrees Claude Code nests under `.claude/worktrees/`: those
    are other checkouts, whose copies may still quote what this one changed.
    """
    guides = {root / "CLAUDE.md", root / ".github" / "copilot-instructions.md"}
    return sorted(guides | set(checkout_files(root / ".claude", ".md")))


INSTRUCTION_FILES = _instruction_files(REPO_ROOT)

# The two places where running `alembic upgrade head` IS the instruction,
# because the target has just been proven to be a throwaway: the migrations
# gate as a whole (None), and the throwaway-stack recipe of /verify-frontend —
# its §1b, up to the next `## ` heading.
MIGRATION_RECIPES = {
    ".claude/skills/verify-migrations/SKILL.md": None,
    ".claude/skills/verify-frontend/SKILL.md": "## 1b ",
}

_STALE_SCHEMA = re.compile(
    r"\bschema (?:is |was )?(?:stale|outdated|out of date)\b|\b(?:stale|outdated|out-of-date) schema\b"
)
_LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+\.)\s")


def _without_section(text: str, heading_prefix: str) -> str:
    """`text` minus the `## ` section whose heading starts with `heading_prefix`."""
    start = text.index("\n" + heading_prefix)
    end = text.find("\n## ", start + 1)
    return text[:start] + (text[end:] if end != -1 else "")


def _blocks(text: str) -> list[str]:
    """Paragraphs and list items, each carrying the code fences that follow it.

    A fence is attached to the prose before it, blank line or not, so „If the
    schema is stale:" over a fence holding the command is ONE block — the
    shape the old instruction would most plausibly come back in.
    """
    blocks: list[list[str]] = []
    in_fence = False
    paragraph_open = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            if not blocks:
                blocks.append([])
            blocks[-1].append(line)
            in_fence = not in_fence
            paragraph_open = False
        elif in_fence:
            blocks[-1].append(line)
        elif not stripped:
            paragraph_open = False
        else:
            if not paragraph_open or stripped.startswith("#") or _LIST_ITEM.match(line):
                blocks.append([])
            blocks[-1].append(line)
            paragraph_open = True
    return ["\n".join(block) for block in blocks]


def _stale_schema_migrations(text: str) -> list[str]:
    """Blocks that pair a stale schema with `alembic upgrade head` and do not refuse it.

    The refusal is spelled „do not migrate" — the phrase /start, /verify-api
    and /verify-frontend all use for this case.
    """
    flagged = []
    for block in _blocks(text):
        flat = _flat(block)
        if _STALE_SCHEMA.search(flat) and "alembic upgrade head" in flat and "do not migrate" not in flat:
            flagged.append(flat[:200])
    return flagged


@pytest.mark.parametrize("path", INSTRUCTION_FILES, ids=lambda p: p.relative_to(REPO_ROOT).as_posix())
def test_a_stale_schema_is_never_a_reason_to_migrate(path: Path) -> None:
    """No agent file answers a stale schema with `alembic upgrade head`.

    A stale schema is exactly what an agent sees when its branch carries a
    revision the deploy job has not run yet — an UNREVIEWED revision — and in
    the main checkout the only database `.env` names is the shared production
    one. Until 2026-12-10 /verify-api and /verify-frontend both said „if the
    schema is stale: `uv run alembic upgrade head`", gated by a preflight that
    passed exactly when the target WAS that database. The answer is never a
    migration: reads go against the deployed schema, a flow that needs the new
    one goes to the throwaway stack, and the shared database gets DDL only
    from the `kurrentschrift-migrate` job. Only the migrations gate and the
    throwaway recipe run `alembic upgrade head`, against a target they proved.
    """
    relative = path.relative_to(REPO_ROOT).as_posix()
    text = path.read_text(encoding="utf-8")
    if relative in MIGRATION_RECIPES:
        heading = MIGRATION_RECIPES[relative]
        if heading is None:
            return
        assert "\n" + heading in text, f"{relative}: the throwaway recipe {heading!r} moved — update MIGRATION_RECIPES"
        text = _without_section(text, heading)
    flagged = _stale_schema_migrations(text)
    assert not flagged, f"{relative} answers a stale schema with a migration:\n" + "\n".join(flagged)


@pytest.mark.parametrize(
    ("text", "flagged"),
    [
        # The two instructions this pin was written against, as they stood (trimmed).
        (
            "Expected: healthy. If the\nschema is stale: `uv run alembic upgrade head` — but **only after the\n"
            "DB-target preflight from the Gotchas below** (alembic is DDL against\nthe shared DB).",
            True,
        ),
        (
            "that proves the DB path works. If the schema is stale:\n`uv run alembic upgrade head` — but **only "
            "after the DB-target\npreflight from `/verify-api`**.",
            True,
        ),
        ("If the schema is stale, migrate first:\n\n```bash\nuv run alembic upgrade head\n```", True),
        ("- Stale schema? Run `uv run alembic upgrade head` and restart.", True),
        # /start's refusal names the command only to say what it would do.
        (
            "- Schema out of date? **Do not migrate from here.** … so a bare `uv run alembic upgrade head` "
            "runs DDL against production.",
            False,
        ),
        ("If the schema is stale, this branch carries a revision the deploy job has not run — do not migrate.", False),
        # Separate paragraphs are separate claims.
        ("The schema is stale here.\n\nUnrelated: `alembic upgrade head` is what the migrate job runs.", False),
    ],
    ids=["old-verify-api", "old-verify-frontend", "fence", "list-item", "start-refusal", "new-wording", "apart"],
)
def test_the_stale_schema_pin_reads_instructions_not_refusals(text: str, flagged: bool) -> None:
    assert bool(_stale_schema_migrations(text)) is flagged


def test_instruction_files_stop_at_a_nested_checkout(tmp_path: Path) -> None:
    """A delegated agent's worktree under `.claude/worktrees/` is another checkout.

    Its copy of `docs/notes/audit-2026-09-02-rohbefunde.md` quotes the old
    „If the schema is out of date: `uv run alembic upgrade head`" — walking
    into it would turn the pin red in the one checkout /verify-core runs in
    while agents work, over a file this checkout never loads.
    """
    skill = tmp_path / ".claude" / "skills" / "example" / "SKILL.md"
    nested = tmp_path / ".claude" / "worktrees" / "agent-x"
    copy = nested / "docs" / "notes" / "audit.md"
    for file in (skill, copy):
        file.parent.mkdir(parents=True)
        file.write_text("# example\n", encoding="utf-8")
    (nested / ".git").write_text("gitdir: /elsewhere/.git/worktrees/agent-x\n", encoding="utf-8")

    found = _instruction_files(tmp_path)
    assert skill in found
    assert copy not in found


@pytest.mark.parametrize("rule", sorted(MIRRORED_RULES), ids=lambda r: r.replace(" ", "-"))
def test_rule_is_mirrored_in_both_guides(rule: str) -> None:
    """A rule the repo relies on must not live in only one of the two guides.

    copilot-instructions.md never reaches a Claude session, and whether
    CLAUDE.md reaches Copilot depends on the product that asks; a rule in one
    file only is a rule some agents never see.
    """
    keywords = MIRRORED_RULES[rule]
    claude = _flat(CLAUDE_MD.read_text(encoding="utf-8"))
    copilot = _flat(COPILOT_MD.read_text(encoding="utf-8"))

    missing_in = [
        name
        for name, text in (("CLAUDE.md", claude), ("copilot-instructions.md", copilot))
        if not all(keyword.lower() in text for keyword in keywords)
    ]
    assert not missing_in, f"rule {rule!r} is missing from: {', '.join(missing_in)}"
