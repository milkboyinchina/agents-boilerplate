#!/usr/bin/env python3
"""
Traffic-Light Multi-Agent Teaming Bootstrap Utility

A zero-dependency Python 3 CLI that initializes the Green/Amber/Red team
coordination workspace in any repository or project.

Usage:
    python3 init_teams.py
    python3 init_teams.py --dry-run
    python3 init_teams.py --force
    python3 init_teams.py --check
    python3 init_teams.py --template backend --init-plan "Add user auth API"
"""

from __future__ import annotations

import argparse
import datetime
import fnmatch
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tarfile
from pathlib import Path
from typing import Iterable

__version__ = "2.2.0"

# Stable key for versions.json + backup bundles (survives protocol-copy renames).
PROTOCOL_KEY = "traffic-light"
LEGACY_PROTOCOL_KEYS = ("green-amber-red",)

# All runtime state lives under .agent/protocol/ (single .gitignore line). Sources stay
# in the protocol copy, tracked. Q58-a/Q59-a.
RUNTIME_ROOT = ".agent/protocol"
WORKSPACE_LEAF = "traffic_light_workspace"
WORKSPACE_DIR = f"{RUNTIME_ROOT}/{WORKSPACE_LEAF}"
LEGACY_WORKSPACE_LEAF = "green_amber_red_workspace"
# Pre-Q39 runtime name. Frozen intentionally: detected (with mv hint), never created.
# NOTE: repo-wide renames must EXCLUDE this line.
LEGACY_WORKSPACE_DIR = "green_amber_red_teams"
ARCHIVE_DIR = "archive"
STASH_DIR = "stash"
README_NAME = "README.md"
PLAN_NAME = "plan.md"
GITIGNORE_LINE = f"{RUNTIME_ROOT}/"
# Stale ignore lines pruned automatically once .agent/protocol/ covers them.
STALE_GITIGNORE_PATTERNS = (r"^\.protocol/$",
                            r"^green_amber_red_workspace/$",
                            r"^traffic_light_workspace/$",
                            r"^.*/redteam/(inbox|outbox|inbox-archive|outbox-archive)/\*$")
REDTEAM_LEAF = "redteam"  # pre-consolidation: <protocol-copy>/redteam (legacy detect + migrate)
REDTEAM_DIR = f"{RUNTIME_ROOT}/{REDTEAM_LEAF}"
REDTEAM_SUBDIRS = ("inbox", "outbox", "inbox-archive", "outbox-archive")
CONFIG_NAME = "config.yml"

_WORKSPACE_OVERRIDE: Path | None = None
_PREFIX_OVERRIDE: str | None = None


def set_workspace_override(workspace: Path | str | None, prefix: str | None = None) -> None:
    global _WORKSPACE_OVERRIDE, _PREFIX_OVERRIDE
    _WORKSPACE_OVERRIDE = Path(workspace) if workspace else None
    _PREFIX_OVERRIDE = str(prefix).strip() if prefix else None


def _workspace_dir(root: Path, override: Path | str | None = None) -> Path:
    """Workspace directory: defaults to RUNTIME_ROOT / WORKSPACE_LEAF.
    Can be overridden via --workspace for fireteams mounted into squad sectors."""
    target = override if override is not None else _WORKSPACE_OVERRIDE
    if target:
        p = Path(target)
        return p if p.is_absolute() else (root / p)
    return root / WORKSPACE_DIR


def _proto_dir_name() -> str:
    """Folder name of the boilerplate copy this script runs from (target workspaces may rename it)."""
    return Path(__file__).parent.name


def _dual_presence(root: Path) -> Path | None:
    """A stale same-named local copy coexists with agents-boilerplate/. Returns its path, else None."""
    script_dir = Path(__file__).parent.resolve()
    candidate = (root / script_dir.name).resolve()
    if candidate.exists() and candidate != script_dir:
        return root / script_dir.name
    return None


def _warn_dual_presence(root: Path) -> None:
    # stderr: stdout must stay pure JSON under --check --json.
    dup = _dual_presence(root)
    if dup is not None:
        print(f"[WARN] dual presence: {dup} duplicates the invoked collection copy. "
              "Choose: (a) reference — delete the local copy, keep agents-boilerplate/; "
              "(b) vendor — run the local copy instead. Proceeding with the invoked copy.",
              file=sys.stderr)


def _redteam_dir(root: Path) -> Path:
    """Exchange location: .protocol/redteam (Q58-a). Sources (templates, docs)
    stay in the protocol copy; only runtime (packets, config) moved out."""
    return root / REDTEAM_DIR


def _prune_stale_gitignore(lines: list[str]) -> tuple[list[str], list[str]]:
    """Drop ignore lines superseded by the single .protocol/ line. Returns
    (kept, pruned). Exact/prefix matches only — never touches user lines."""
    kept, pruned = [], []
    for ln in lines:
        if any(re.match(pat, ln) for pat in STALE_GITIGNORE_PATTERNS):
            pruned.append(ln)
        else:
            kept.append(ln)
    return kept, pruned

AGENT_DIRECTIVE_FILES = [
    "AGENTS.md",
    "CLAUDE.md",
    ".cursorrules",
    "GEMINI.md",
]

# Version marker wrapper: upgrades REPLACE same-key stale blocks instead of
# accumulating them (see _replace_stale_block). Manual pastes (unmarked core)
# are recognized and left alone.
_DIRECTIVE_CORE = """### 🚦 Traffic-Light Team Collaboration Protocols

1. **Single Source of Truth**: All active implementation plans MUST live in `{workspace}/plan.md`. Every plan carries a `Plan-ID: <slug>-YYYYMMDD-HHMM` header (filename-derived, never reused) — cited in packets, defect rows, and stash listings so agent and user track the same plan. Repo-local only — NEVER `$HOME`, `~/.opencode/plan`, `/tmp`, or any path outside `<repo-root>/{runtime_root}/`. CWD at execution time IS the repo root; resolve all plan/packet paths relative to it. `defects.md` is status-authoritative; CHANGELOG entries are derived summaries citing the ledger row.
2. **Auto-Archiving**: Before creating a new plan via `plan-greenteam`, if the current plan is `✅ COMPLETED`, move it to `{workspace}/archive/plan_YYYYMMDD_HHMM.md`. If it is unfinished (`📋 PLANNED` / `⏳ IN_PROGRESS`), auto-stash it to `{workspace}/stash/plan_<plan-id>.md` instead — announce the Plan ID + restore command. Mid-flight work (Amber executing, Red packet open): warn with both Plan IDs and require explicit confirmation first.
3. **Core Shortcuts** (aliases accepted everywhere):
   - `plan-greenteam <prompt>` (`plan-green`): Green Team drafts a fresh `{workspace}/plan.md` (`📋 PLANNED`, fresh Plan-ID) detailing all affected files and surgical anchors. Touches NO source code. **Pre-flight self-gate (MANDATORY):** before ending the turn, run `init_teams.py --validate-plan {workspace}/plan.md` and require exit 0; record pre-flight in task Notes (load applicable domain skill if present; repo-wide grep for every added/renamed/removed key, route, or symbol; anchor every consumer file). `generate_plan()` auto-logs creation via `--log-edit`; do not hand off with violations.
   - `plan-stash-greenteam` (`stash-green`): Park the active plan to `stash/` (status + progress preserved verbatim); workspace returns to no-active-plan.
   - `plan-resume-greenteam <plan-id>` (`resume-green`): List `stash/` when no ID is given; restore the chosen plan to `plan.md` intact (a different active unfinished plan stashes first).
   - `review-greenteam` (`review-green`): Any agent/model playing planner QA-checks the plan (APPROVE → execute, REVISE → amend + re-review). Machine anchor validation (`--validate-plan`) must pass before APPROVE.
   - `execute-amberteam` (`exec-amber`): Amber Team inspects `{workspace}/plan.md`, summarizes it, and asks the user: *"Should the agent proceed with executing the plan and its tasks?"* On finish (initial pass or post-FAIL fix) Amber sets Lifecycle Status to `🔁 REAUDIT_PENDING` (never `✅ COMPLETED`) and marks every finished task row `[COMPLETED]`; only a `review-amberteam` PASS may set `✅ COMPLETED`.
   - `review-amberteam` (`review-amber`): Green Team audits Amber Team's git diff and automated tests before clearing completion. Every verdict is emitted as the 4-line stub (`Verdict` / `Defects` / `Gaps` / `Next`). FAIL ⇒ gaps.md row (or Gaps: none).
   - `send-redteam` (`send-red`): Green Team builds a timestamped packet in `{redteam}/inbox`, delivers it if the red workspace is reachable, else asks the user to carry it.
   - `review-redteam` (`review-red`): Green Team reads the defect report, records verdict PASS (stays `✅ COMPLETED`) or FAIL (reopen, back to `⏳ IN_PROGRESS`, Amber fixes, re-audit), then archives the packet.
   - `verify-green-amber-red-team`: Green Team audits configs, packets, versions, and plan anchors, then asks whether to realign.
   - Red Team (own session): `test-redteam` (`test-red`) plans + tests a packet; `finish-redteam` (`finish-red`) writes the outbox verdict; `recheck-redteam` (`recheck-red`) revisits inbox + outbox and asks what to do next.
4. **Packets**: `{redteam}/inbox|outbox` hold ACTIVE timestamped packets (`packet_green|red_YYYYMMDD_HHMM`); `*-archive` holds inactive ones. New packets cross-ack the previous packet done; only acked-done packets archive. `{redteam}/config.yml` declares `side:` (green|red), reachability, and the redteam kill switch.
5. **Surgical Anchors (Mandatory per Task)**: Every task row in `plan.md` MUST include a "Surgical Anchors" sub-section listing, for each edit point:
   - **File**: exact repo-relative path (new files: full new path)
   - **Symbol**: function / class / method / field name that will change. Use `(new symbol)` for new methods/classes and `(new file)` for new files.
   - **Lines**: approximate line range (±10 lines acceptable; new files: `L1–Ln (new)`)
   - **Change**: `INSERT` | `REPLACE` | `DELETE` | `ADD FIELD` — INSERT = new code/file/symbol, REPLACE = modify in place, DELETE = remove code, ADD FIELD = schema/state/prop addition
   Verification & test tasks anchor their test files like any other task. Green Team populates anchors during `plan-greenteam`; Amber Team uses them as exact jump-points — no free-form file scanning. Stale anchors (path/symbol/lines drifted beyond ±10 or renamed): Amber re-anchors the row with corrected values, notes it in task Notes, and Green re-checks at `review-amberteam`. Stash/resume/archive preserve anchors verbatim; `send-redteam` cites the Plan-ID + anchor file list in the packet.
6. **Plan Header & Attribution**: Every `plan.md` MUST carry:
   - `Protocol Standard: Traffic-Light Protocol vX.Y.Z` matching `{runtime_root}/versions.json`.
   - `Planner (Green Team): <model id> (<app>)`.
   - `Reviewer A (Green Team): <model id> (<app>)`.
   - `Reviewer B (Green Team): <model id> (<app>)` when the plan contains P1 defects or any T3 task.
7. **Read-Only Plan Mode**: `plan-greenteam` drafting and `review-greenteam` are strictly read-only. Agents MUST NOT edit `plan.md` or source files during these phases. Transition to mutable execution requires explicit user command `execute-amberteam` or `plan-greenteam --edit`.
 8. **Plan Mutation Authorization**: Structural changes to `plan.md` may only be made by `plan-greenteam` (new plan), `plan-greenteam --edit` / `--log-edit` (explicit edit, logged + re-snapshotted), or human edits. Amber Team execution updates are authorized in place: task status cells, re-anchored lines + Notes entries, and Lifecycle/Active Task flips during `execute-amberteam` (log structural re-anchors via `--log-edit`). After any FAIL verdict Amber's Lifecycle flip is limited to `🔁 REAUDIT_PENDING`; only a `review-amberteam` PASS may set `✅ COMPLETED`. Any other model mutation during read-only phases MUST halt execution and ask the user whether to revert, keep, or formally approve the change. All structural edits are logged to `{workspace}/plan_changelog.md` with timestamp and model ID; `--check` reports `plan_modified_since_snapshot` for drift review. Machine guard: `--check`/`--validate-plan` fail when a `✅ COMPLETED` or `🔁 REAUDIT_PENDING` Lifecycle coexists with any non-`[COMPLETED]` task row, and flag `premature_completion` when `✅ COMPLETED` coexists with a non-PASS verdict.
9. **Cost & Model-Tier Guidance (advisory)**: `execute-amberteam` is the biggest token sink — run it on the lowest adequate model (strong anchors make free/low-cost models reliable). `plan-greenteam` + `review-greenteam` re-read ~90% of the same files, so a missed touchpoint makes the paid reviewer pay for review + full rewrite (~1.3x). Before handoff, the planner (free or paid) MUST record a pre-flight in task Notes: (a) load any applicable domain skill if present, else skip; (b) grep all consumers of any removed/renamed key; (c) `--validate-plan` exits 0. `review-greenteam` emits a soft warning when pre-flight is unrecorded. For T3 architectural/multi-consumer plans, have the strong model run `plan-greenteam` once and skip `review-greenteam` (cheaper than fixing a broken plan). See `TRAFFIC_LIGHT_PROTOCOL.md` "Cost & Model Tier Guidance".
""".format(workspace=WORKSPACE_DIR, redteam=REDTEAM_DIR, runtime_root=RUNTIME_ROOT)

DIRECTIVE_BLOCK = (f"\n<!-- protocol-block:{PROTOCOL_KEY} v{__version__} -->\n"
                   f"{_DIRECTIVE_CORE}"
                   f"<!-- /protocol-block:{PROTOCOL_KEY} -->\n")


def _block_pattern() -> re.Pattern:
    keys = (PROTOCOL_KEY,) + LEGACY_PROTOCOL_KEYS
    keys_pat = "|".join(re.escape(k) for k in keys)
    return re.compile(rf"<!-- protocol-block:(?:{keys_pat}) v(.*?) -->"
                      r".*?"
                      rf"<!-- /protocol-block:(?:{keys_pat}) -->",
                      re.DOTALL)


def _has_block(text: str) -> bool:
    """Current marked block, manual-paste core, or any stale marked version."""
    stripped = text.strip()
    return (DIRECTIVE_BLOCK.strip() in stripped
            or _DIRECTIVE_CORE.strip() in stripped
            or _block_pattern().search(text) is not None)


def _replace_stale_block(text: str) -> tuple[str, str | None]:
    """Swap a same-protocol older-versioned block for the current one.
    Returns (new_text, old_version). No markers → (text, None)."""
    pattern = _block_pattern()
    match = pattern.search(text)
    if not match:
        return text, None
    if DIRECTIVE_BLOCK.strip() in text.strip():
        return text, None  # current version already present
    return pattern.sub(lambda _: DIRECTIVE_BLOCK.strip(), text, count=1), match.group(1)

WORKSPACE_README = """# 🚦 Traffic-Light Multi-Agent Teaming Workspace (`{workspace}/`)

This directory is strictly **gitignored** and serves as the single source of truth for active implementation plans and multi-agent coordination. Repo-local only — NEVER write plans to `$HOME`, `~/.opencode/plan`, `/tmp`, or any path outside `<repo-root>/{runtime_root}/`.

---

## 🧭 Team Personas & Commands

| Color / Team | Persona | Responsibilities | Key Commands |
|:---|:---|:---|:---|
| **🟢 Green Team** | **Architect / Planner** | Analyzes specs, maps affected files, writes `plan.md`, parks/resumes plans, audits implementation, runs the Red Team handoff, and triages Red Team verdicts. **Touches NO production code.** | `plan-greenteam`<br>`plan-stash-greenteam`<br>`plan-resume-greenteam`<br>`review-greenteam`<br>`review-amberteam`<br>`send-redteam`<br>`review-redteam`<br>`verify-green-amber-red-team` |
| **🟠 Amber Team** | **Developer / Implementer** | Inspects the plan, confirms with user, implements code changes, runs tests, tracks task states, and fixes Red Team FAIL findings on re-open. | `execute-amberteam` |
| **🔴 Red Team** | **Independent QA / Auditor** | Executes black-box tests, regression suites, and adversarial audits in an isolated sandbox. Reads own `{redteam}/inbox`, writes own `{redteam}/outbox`. | `test-redteam`<br>`finish-redteam`<br>`recheck-redteam` |

---

## 🔄 End-to-End Collaboration Lifecycle

```
[User: plan-greenteam <prompt>] ──> [🟢 Green Team drafts {workspace}/plan.md (📋 PLANNED, Plan-ID stamped)]
                                                │         unfinished active plan → auto-stash to stash/ (announce ID + resume cmd)
[User: plan-stash-greenteam] ───> [🟢 Park active plan.md → stash/plan_<plan-id>.md (progress intact)]
[User: plan-resume-greenteam <id>] → [🟢 Restore stashed plan → plan.md (other active plan stashes first)]
                                                │
[User: review-greenteam] ──────> [🟢 Any planner QA-checks plan: APPROVE → proceed / REVISE → amend]
                                                │
[User: execute-amberteam] ─────> [🟠 Amber Team confirms with user, codes, marks tasks [COMPLETED]]
                                                │
[User: review-amberteam] ──────> [🟢 Green Team verifies git diff & automated tests]
                                                │
                                  [Audit clean? ──Yes──> Status: ✅ COMPLETED]
                                                │
[User: send-redteam] ──────────> [🟢 Green stages packet → delivers if reachable, else user carries]
                                                │
                                  [🔴 test-redteam → tests → finish-redteam → outbox verdict]
                                                │
[User: review-redteam] ────────> [🟢 Green reads report → PASS (done) / FAIL (reopen → IN_PROGRESS → fix → re-audit)]
                                                │
[User: verify-green-amber-red-team] → [🟢 Drift audit (versions, anchors, mutation log) → Q1-a realign turn]
```

### Read-Only vs. Mutable Phases
- **Read-only**: `plan-greenteam` (drafting) and `review-greenteam` (QA). Agents MUST NOT edit `plan.md` or source files.
- **Mutable**: `execute-amberteam` (coding) and explicit `plan-greenteam --edit`.
- Unauthorized model mutations of `plan.md` detected during read-only phases MUST halt and ask the user whether to revert, keep, or formally approve.

---

## 📋 Status Reference

### Overall Plan Lifecycle
- `📋 PLANNED`: Staged by Green Team, pending user approval.
- `⏳ IN_PROGRESS`: Actively being coded by Amber Team.
- `✅ COMPLETED`: Fully implemented, verified, and audited by Green Team.

### Individual Task Statuses
- `[PLANNED]`: Queued for implementation.
- `[IN_PROGRESS]`: Currently active.
- `[COMPLETED]`: Code written, tested, and passing.
- `[ERROR]`: Execution failed (requires reason, trace, and patch plan).
- `[INCOMPLETE]`: Partially done (requires explanation and remaining delta).
- `[BLOCKED]`: Blocked on external dependency or hardware.

---

## 📐 Surgical Anchors (Mandatory per Task)

Every task in `plan.md` — including verification & test tasks (anchored to their test files) — MUST include a "Surgical Anchors" sub-section specifying exact code locations:
- **File**: Repo-relative path (e.g., `lib/server/embedded_lan_server.dart`; new files: full new path)
- **Symbol**: Target class, method, function, or variable. Use `(new symbol)` for new symbols and `(new file)` for new files.
- **Lines**: Approximate line range (e.g., `L16–L21`; new files: `L1–Ln (new)`)
- **Change**: `INSERT` | `REPLACE` | `DELETE` | `ADD FIELD` — INSERT = new code/file/symbol, REPLACE = modify in place, DELETE = remove code, ADD FIELD = schema/state/prop addition

Green Team populates anchors during planning; Amber Team uses them as exact jump-points — no free-form file scanning. Stale anchors (drifted beyond ±10 lines or renamed): Amber re-anchors the row, notes it in task Notes, Green re-checks at `review-amberteam`. Stash/resume/archive preserve anchors verbatim.

## 📝 Plan Header & Mutation Log

Every `plan.md` MUST include:
- `Protocol Standard: Traffic-Light Protocol vX.Y.Z` matching `{runtime_root}/versions.json`.
- `Planner (Green Team): <model id> (<app>)`.
- `Reviewer A (Green Team): <model id> (<app>)`.
- `Reviewer B (Green Team): <model id> (<app>)` when the plan contains P1 defects or any T3 task.

All structural edits to `plan.md` are logged to `{workspace}/plan_changelog.md` (via `--log-edit`) with timestamp and model ID; each authorized edit re-snapshots the plan hash. Amber execution updates (status cells, re-anchors + Notes, Lifecycle/Active Task flips) are authorized in place. `--check` reports `plan_modified_since_snapshot` for drift review.
""".format(workspace=WORKSPACE_DIR, redteam=REDTEAM_DIR, runtime_root=RUNTIME_ROOT)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _log(message: str, *, quiet: bool = False) -> None:
    if not quiet:
        print(message)


def _write_text(path: Path, content: str, *, dry_run: bool, quiet: bool) -> bool:
    if dry_run:
        _log(f"[DRY-RUN] Would write: {path}", quiet=quiet)
        return True
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    _log(f"[WRITE] {path}", quiet=quiet)
    return True


def _read_text(path: Path) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""


def _content_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _now_str() -> str:
    return datetime.datetime.now().strftime("%Y%m%d_%H%M")


def detect_project_type(root: Path) -> str:
    """Infer project flavor to suggest relevant verification commands."""
    files = {p.name for p in root.iterdir() if p.is_file()}
    dirs = {p.name for p in root.iterdir() if p.is_dir()}

    if "pubspec.yaml" in files or any((root / d).exists() for d in ["android", "ios"]):
        return "mobile"
    if "manage.py" in files or "pyproject.toml" in files or "requirements.txt" in files:
        return "backend"
    if "package.json" in files:
        return "frontend"
    if "docker-compose.yml" in files or "compose.yaml" in files or "Dockerfile" in files:
        return "devops"
    return "generic"


# ---------------------------------------------------------------------------
# Workspace setup
# ---------------------------------------------------------------------------

def ensure_dirs(root: Path, *, dry_run: bool, quiet: bool) -> None:
    workspace = _workspace_dir(root)
    archive = workspace / ARCHIVE_DIR
    stash = workspace / STASH_DIR
    if dry_run:
        _log(f"[DRY-RUN] Would create directories: {workspace}, {archive}, {stash}", quiet=quiet)
        return
    archive.mkdir(parents=True, exist_ok=True)
    stash.mkdir(parents=True, exist_ok=True)
    _log(f"[CREATE] {workspace}", quiet=quiet)
    _log(f"[CREATE] {archive}", quiet=quiet)
    _log(f"[CREATE] {stash}", quiet=quiet)


LEDGER_NAME = "defects.md"

# Ledger statuses that close a defect (archive + ledger checks pass on these).
_LEDGER_DONE_STATUSES = ("VERIFIED", "CLOSED")
# Ledger statuses that count as "fixed" for the forward consistency check.
_LEDGER_FIXED_STATUSES = ("FIXED", "VERIFIED")
_PLAN_ID_RE = re.compile(
    r"^\s*>?\s*\*\*Plan-ID\*\*:?\s*`([^`\n]*)`?", re.MULTILINE)
_BUG_ID_RE = re.compile(r"BUG-[A-Za-z0-9-]+")
_TEST_GLOBS = ("test_*.py", "*_test.py", "*_test.dart", "*.spec.ts", "*.test.ts")
_MANUAL_VERIFY_RE = re.compile(r"\(manual-verify\s*:", re.IGNORECASE)


def _row_has_proof(row_text: str) -> bool:
    """A task-table row proves itself with a backticked test-file path matching
    the configured globs, or with an explicit (manual-verify: reason) marker
    that Green must accept at review time. Verify cells usually hold commands
    (e.g. `pytest tests/test_x.py`), so every whitespace-separated token inside
    backticked spans is matched, not just the whole span."""
    spans = re.findall(r"`([^`\n]*)`", row_text)
    candidates = []
    for span in spans:
        span = span.strip()
        candidates.append(span)
        for token in span.split():
            candidates.append(token)
            if "/" in token:
                candidates.append(os.path.basename(token))
    if any(fnmatch.fnmatch(c, g) for c in candidates for g in _TEST_GLOBS):
        return True
    return bool(_MANUAL_VERIFY_RE.search(row_text))


def _cell(text: str) -> str:
    return text.strip().strip("`").strip()


def _ledger_rows(root: Path) -> list[tuple[str, str, str, str]]:
    """Parse defects.md table rows → (bug_id, plan_id, status, linked_task).
    Header, alignment, and short rows are skipped. Both shapes are accepted:
    the 10-column template (Plan-ID at index 5, Status at 6) and legacy
    9-column rows without Plan-ID (Status at 5); legacy rows yield an empty
    plan_id so joins stay explicit. Never raises on hand-edited ledgers."""
    rows = []
    for ln in _read_text(_workspace_dir(root) / LEDGER_NAME).splitlines():
        stripped = ln.strip()
        if not stripped.startswith("|") or stripped.startswith("| ID"):
            continue
        if re.match(r"^\|[\s:\-|]+\|$", stripped):
            continue
        cols = [_cell(c) for c in stripped.strip("|").split("|")]
        if len(cols) >= 10:
            rows.append((cols[0], cols[5], cols[6].upper(), cols[9]))
        elif len(cols) == 9:
            rows.append((cols[0], "", cols[5].upper(), cols[8]))
    return rows


def _plan_id_of(plan_text: str) -> str:
    match = _PLAN_ID_RE.search(plan_text)
    return _cell(match.group(1)) if match else ""


def _blocking_defect_ids(root: Path, plan_id: str) -> list[str]:
    """Ledger IDs joined to this Plan-ID whose Status is outside
    VERIFIED/CLOSED. Empty plan_id matches nothing (legacy-safe)."""
    if not plan_id:
        return []
    return sorted({bug for bug, pid, status, _ in _ledger_rows(root)
                   if pid == plan_id and status not in _LEDGER_DONE_STATUSES})


_STATUS_CELL_RE = re.compile(
    r"📋|⏳|🔁|✅|\[PLANNED\]|\[IN_PROGRESS\]|\[COMPLETED\]|\[ERROR\]|"
    r"\[INCOMPLETE\]|\[BLOCKED\]")


def _task_table_rows(plan_text: str) -> list[tuple[int, list[str]]]:
    """Numbered task-table rows → (number, cells). Header and alignment rows
    never match (they carry no leading digit); column positions vary by
    template, so callers locate the status cell by token, not index."""
    rows = []
    for ln in plan_text.splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|", ln)
        if m:
            rows.append((int(m.group(1)),
                         [c.strip() for c in ln.strip().strip("|").split("|")]))
    return rows


def _row_status(cells: list[str]) -> str:
    for cell in cells[1:]:
        if _STATUS_CELL_RE.search(cell):
            return cell
    return ""


def _is_completed_status(cell: str) -> bool:
    return "✅" in cell or "COMPLETED" in cell.upper()


def check_ledger(plan_text: str, root: Path) -> list[str]:
    """Bidirectional plan/ledger consistency. Returns stale IDs (empty = clean).
    Forward: FIXED/VERIFIED rows join (Plan-ID + Task N) to a COMPLETED task;
    unjoinable rows (no Plan-ID, foreign Plan-ID, no task link, task missing or
    not completed) are stale and need backfill. Reverse (scoped): only
    COMPLETED tasks citing a BUG-ID must map to a FIXED/VERIFIED/CLOSED row —
    a PLANNED fix for an OPEN defect is the normal state, not drift."""
    stale: list[str] = []
    ledger = _ledger_rows(root)
    by_id: dict[str, list[tuple[str, str]]] = {}
    for bug, pid, status, _ in ledger:
        by_id.setdefault(bug, []).append((pid, status))
    plan_id = _plan_id_of(plan_text)
    tasks = _task_table_rows(plan_text)
    status_by_num = {n: _row_status(cols) for n, cols in tasks}
    for bug, pid, status, linked in ledger:
        if status not in _LEDGER_FIXED_STATUSES:
            continue
        nums = [int(n) for n in re.findall(r"Task\s+(\d+)", linked)]
        if not pid or pid != plan_id or not nums:
            stale.append(bug)
            continue
        for n in nums:
            if not _is_completed_status(status_by_num.get(n, "")):
                stale.append(bug)
                break
    for _, cols in tasks:
        if not _is_completed_status(_row_status(cols)):
            continue
        for bug in _BUG_ID_RE.findall(" ".join(cols)):
            if not any(s in _LEDGER_FIXED_STATUSES + ("CLOSED",)
                       for _, s in by_id.get(bug, [])):
                stale.append(bug)
    return sorted(set(stale))


def ensure_ledger(root: Path, *, dry_run: bool, quiet: bool) -> None:
    """Create an empty defect ledger from the template — never overwrite an
    existing one (same guard as the plan-overwrite rule). Existing ledgers
    keep their rows verbatim, even when the template gains columns
    (e.g. Plan-ID); Green backfills those by hand at review time.
    Green side only."""
    ledger = _workspace_dir(root) / LEDGER_NAME
    if ledger.exists():
        _log(f"[SKIP] {ledger} already exists (never auto-overwritten)", quiet=quiet)
        return
    template = Path(__file__).parent / "templates" / "defect_ledger.md"
    content = _read_text(template) if template.exists() else "# Defect Ledger\n"
    if dry_run:
        _log(f"[DRY-RUN] Would create {ledger} from template", quiet=quiet)
        return
    ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.write_text(content, encoding="utf-8")
    _log(f"[WRITE] {ledger}", quiet=quiet)


GAPS_NAME = "gaps.md"
_GAP_OPEN_STATUSES = ("OPEN", "TRIAGED")


def ensure_register(root: Path, *, dry_run: bool, quiet: bool) -> None:
    """Create the protocol-gap register from the template — never overwrite an
    existing one (same guard as ensure_ledger). Green side only."""
    gaps = _workspace_dir(root) / GAPS_NAME
    if gaps.exists():
        _log(f"[SKIP] {gaps} already exists (never auto-overwritten)", quiet=quiet)
        return
    template = Path(__file__).parent / "templates" / "gap_register.md"
    content = _read_text(template) if template.exists() else "# Gap Register\n"
    if dry_run:
        _log(f"[DRY-RUN] Would create {gaps} from template", quiet=quiet)
        return
    gaps.parent.mkdir(parents=True, exist_ok=True)
    gaps.write_text(content, encoding="utf-8")
    _log(f"[WRITE] {gaps}", quiet=quiet)


def _gap_rows(root: Path) -> list[tuple[str, str, str, str, str]]:
    """Parse gaps.md table rows → (gap_id, team, pattern, plan_ref, status).
    Header, alignment, and short rows are skipped; never raises."""
    rows = []
    for ln in _read_text(_workspace_dir(root) / GAPS_NAME).splitlines():
        stripped = ln.strip()
        if not stripped.startswith("|") or stripped.startswith("| ID"):
            continue
        if re.match(r"^\|[\s:\-|]+\|$", stripped):
            continue
        cols = [_cell(c) for c in stripped.strip("|").split("|")]
        if len(cols) < 10:
            continue
        rows.append((cols[0], cols[3].upper(), cols[4], cols[5], cols[6].upper()))
    return rows


def _fail_plan_ids(root: Path) -> list[str]:
    """Plan-IDs (or filenames) of Verdict: FAIL plans, active and archived."""
    ids = []
    ws = _workspace_dir(root)
    candidates = [ws / PLAN_NAME]
    archive = ws / ARCHIVE_DIR
    if archive.exists():
        candidates += sorted(archive.glob("plan_*.md"))
    for path in candidates:
        if not path.exists():
            continue
        text = _read_text(path)
        match = _VERDICT_RE.search(text)
        verdict = (match.group(1).strip().strip("`").upper() if match else "")
        if verdict == "FAIL":
            ids.append(_plan_id_of(text) or path.name)
    return ids


def check_gaps(root: Path) -> list[str]:
    """FAIL-verdict Plan-IDs with no gap coverage. Empty = clean. A plan is
    covered by a gaps.md row citing its Plan-ID, or by a `Gaps: none` note
    (product defect only) in the plan text itself."""
    uncovered = []
    cited: set[str] = set()
    for _, _, _, ref, _ in _gap_rows(root):
        for token in re.split(r"[\s,/]+", ref):
            if token:
                cited.add(token.strip("`"))
    ws = _workspace_dir(root)
    candidates = [ws / PLAN_NAME]
    archive = ws / ARCHIVE_DIR
    if archive.exists():
        candidates += sorted(archive.glob("plan_*.md"))
    for path in candidates:
        if not path.exists():
            continue
        text = _read_text(path)
        match = _VERDICT_RE.search(text)
        verdict = (match.group(1).strip().strip("`").upper() if match else "")
        if verdict != "FAIL":
            continue
        pid = _plan_id_of(text) or path.name
        if pid in cited:
            continue
        if re.search(r"^\s*>?\s*Gaps\s*:\s*none\b", text,
                     re.MULTILINE | re.IGNORECASE):
            continue
        uncovered.append(pid)
    return uncovered


def gaps_brief(root: Path, team: str | None) -> list[str]:
    """At most 5 one-line open patterns for pre-flight reads. Rows tagged
    `all` match every team filter; `--team all` (or none) matches everything."""
    lines = []
    query = (team or "all").upper()
    for gid, gteam, pattern, _, status in _gap_rows(root):
        if status not in _GAP_OPEN_STATUSES:
            continue
        if query != "ALL" and gteam not in (query, "ALL"):
            continue
        lines.append(f"{gid} [{gteam}] {pattern}")
        if len(lines) >= 5:
            break
    return lines


def ensure_gitignore(root: Path, *, dry_run: bool, quiet: bool, side: str = "green") -> bool:
    gitignore = root / ".gitignore"
    content = _read_text(gitignore) if gitignore.exists() else ""

    wanted = [GITIGNORE_LINE]  # one line covers workspace + exchange (Q59-a), both sides
    if (root / "agents-boilerplate").exists():
        wanted.append("agents-boilerplate/")
    lines = content.splitlines()
    kept, pruned = _prune_stale_gitignore(lines)
    missing = [ln for ln in wanted if ln not in kept]
    if not missing and not pruned:
        _log("[OK] .gitignore already covers .protocol/ runtime", quiet=quiet)
        return False

    if dry_run:
        for ln in missing:
            _log(f"[DRY-RUN] Would append {ln!r} to {gitignore}", quiet=quiet)
        for ln in pruned:
            _log(f"[DRY-RUN] Would prune stale {ln!r} from {gitignore}", quiet=quiet)
        return True
    new_lines = kept + [ln for ln in missing if ln not in kept]
    gitignore.write_text("\n".join(new_lines).rstrip("\n") + "\n", encoding="utf-8")
    for ln in pruned:
        _log(f"[PRUNE] stale {ln!r} superseded by {GITIGNORE_LINE!r}", quiet=quiet)
    _log(f"[UPDATE] {gitignore}", quiet=quiet)
    return True


def _proto_dir(root: Path) -> Path:
    # The boilerplate copy lives beside this script in target workspaces.
    here = Path(__file__).parent
    if here.name == _proto_dir_name() and root in (*here.parents, here.parent):
        return here
    candidate = root / _proto_dir_name()
    return candidate if candidate.exists() else here


def _read_config_side(redteam: Path) -> str | None:
    text = _read_text(redteam / CONFIG_NAME)
    match = re.search(r"^side:\s*(green|red)\s*$", text, re.MULTILINE)
    return match.group(1) if match else None


def _config_values(text: str) -> tuple[str, ...]:
    """Effective config content: value lines only (comments/blank lines ignored,
    so template comment drift never counts as customization)."""
    return tuple(sorted(ln.strip() for ln in text.splitlines()
                        if ln.strip() and not ln.strip().startswith("#")))


def _default_config_values() -> set[tuple[str, ...]]:
    """Value-line sets for untouched configs: both sides, old + new return_to."""
    bases = set()
    for side in ("green", "red"):
        for return_to in ("redteam/outbox", ".protocol/redteam/outbox", f"{RUNTIME_ROOT}/redteam/outbox"):
            bases.add(_config_values(
                f"side: {side}\nredteam_enabled: true\nredteam_accessible: false\n"
                f"redteam_path: null\nreturn_to: {return_to}\n"))
    return bases


def migrate_legacy_runtime(root: Path, *, dry_run: bool, quiet: bool) -> None:
    """One-way move of pre-consolidation runtime into .agent/protocol/.
    1. If legacy .protocol/ exists and not .agent/protocol/: move .protocol -> .agent/protocol.
    2. If both exist: merge missing items from .protocol/ to .agent/protocol/.
    3. Legacy root WORKSPACE_LEAF (pre-consolidation): move to WORKSPACE_DIR.
    """
    legacy_root = root / ".protocol"
    new_root = root / RUNTIME_ROOT
    if legacy_root.exists() and not new_root.exists():
        if dry_run:
            _log(f"[DRY-RUN] Would migrate {legacy_root} -> {new_root}", quiet=quiet)
        else:
            new_root.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(legacy_root), str(new_root))
            _log(f"[MIGRATE] {legacy_root} -> {new_root} (runtime root migrated)", quiet=quiet)
    elif legacy_root.exists() and new_root.exists():
        for item in sorted(legacy_root.iterdir()):
            target = new_root / item.name
            if not target.exists():
                if dry_run:
                    _log(f"[DRY-RUN] Would migrate {item} -> {target}", quiet=quiet)
                else:
                    shutil.move(str(item), str(target))
                    _log(f"[MIGRATE] {item} -> {target}", quiet=quiet)
            else:
                print(f"[WARN] both {item} and {target} exist — merge manually.", file=sys.stderr)
        if not dry_run and legacy_root.exists() and not any(legacy_root.iterdir()):
            legacy_root.rmdir()

    legacy_named_ws = root / RUNTIME_ROOT / LEGACY_WORKSPACE_LEAF
    new_named_ws = root / WORKSPACE_DIR
    if legacy_named_ws.exists() and not new_named_ws.exists():
        if dry_run:
            _log(f"[DRY-RUN] Would migrate {legacy_named_ws} -> {new_named_ws}", quiet=quiet)
        else:
            new_named_ws.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(legacy_named_ws), str(new_named_ws))
            _log(f"[MIGRATE] {legacy_named_ws} -> {new_named_ws} (workspace renamed to {WORKSPACE_LEAF})", quiet=quiet)
    elif legacy_named_ws.exists() and new_named_ws.exists():
        for item in sorted(legacy_named_ws.iterdir()):
            target = new_named_ws / item.name
            if not target.exists():
                if dry_run:
                    _log(f"[DRY-RUN] Would migrate {item} -> {target}", quiet=quiet)
                else:
                    shutil.move(str(item), str(target))
                    _log(f"[MIGRATE] {item} -> {target}", quiet=quiet)
        if not dry_run and legacy_named_ws.exists() and not any(legacy_named_ws.iterdir()):
            legacy_named_ws.rmdir()

    for legacy_leaf in (LEGACY_WORKSPACE_LEAF, WORKSPACE_LEAF):
        legacy_ws = root / legacy_leaf
        new_ws = root / WORKSPACE_DIR
        if legacy_ws.exists() and not new_ws.exists():
            if dry_run:
                _log(f"[DRY-RUN] Would migrate {legacy_ws} -> {new_ws}", quiet=quiet)
            else:
                new_ws.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(legacy_ws), str(new_ws))
                _log(f"[MIGRATE] {legacy_ws} -> {new_ws} (plans, ledgers, stash intact)", quiet=quiet)
        elif legacy_ws.exists() and new_ws.exists():
            print(f"[WARN] both {legacy_ws} and {new_ws} exist — merge manually, then drop the legacy dir.",
                  file=sys.stderr)


def _legacy_redteam_has_content(legacy: Path) -> bool:
    """True when the pre-consolidation exchange holds anything beyond the
    tracked skeleton (.gitkeep files + untouched template config)."""
    if not legacy.exists():
        return False
    for sub in REDTEAM_SUBDIRS:
        for item in (legacy / sub).glob("*") if (legacy / sub).exists() else []:
            if item.name != ".gitkeep":
                return True
    cfg = legacy / CONFIG_NAME
    return cfg.exists() and _config_values(_read_text(cfg)) not in _default_config_values()


def migrate_legacy_redteam(root: Path, *, dry_run: bool, quiet: bool) -> None:
    """Move pre-consolidation exchange (<protocol-copy>/redteam) into
    .protocol/redteam. Moves packet contents + config.yml only; tracked
    skeleton (.gitkeep) stays so vendor-copy diffs stay clean."""
    proto = _proto_dir(root)
    legacy = proto / REDTEAM_LEAF
    new = _redteam_dir(root)
    if not legacy.exists():
        return
    moves: list[tuple[Path, Path]] = []
    for sub in REDTEAM_SUBDIRS:
        for item in sorted((legacy / sub).glob("*")) if (legacy / sub).exists() else []:
            if item.name != ".gitkeep":
                moves.append((item, new / sub / item.name))
    legacy_cfg = legacy / CONFIG_NAME
    if legacy_cfg.exists() and not (new / CONFIG_NAME).exists():
        # Migrate only customized configs (side/reachability edits). An
        # untouched template — however commented — is equivalent to what
        # ensure_redteam stamps, so fresh vendor copies don't churn.
        if _config_values(_read_text(legacy_cfg)) not in _default_config_values():
            moves.append((legacy_cfg, new / CONFIG_NAME))
    if not moves:
        return
    for src, dst in moves:
        if dry_run:
            _log(f"[DRY-RUN] Would migrate {src} -> {dst}", quiet=quiet)
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
    if not dry_run:
        _log(f"[MIGRATE] exchange {legacy} -> {new} (skeleton .gitkeep files left in place)", quiet=quiet)


def ensure_redteam(root: Path, *, side: str, dry_run: bool, quiet: bool) -> None:
    """Create the .protocol/redteam exchange skeleton + config.yml (side-stamped).
    Everything under .protocol/ is gitignored (single line); config holds LOCAL
    values so ignoring it is intended."""
    redteam = _redteam_dir(root)
    for sub in REDTEAM_SUBDIRS:
        target = redteam / sub
        if dry_run:
            _log(f"[DRY-RUN] Would create directory: {target}", quiet=quiet)
        else:
            target.mkdir(parents=True, exist_ok=True)
    _log(f"[CREATE] {redteam} skeleton", quiet=quiet)
    cfg = redteam / CONFIG_NAME
    existing = _read_config_side(redteam)
    # Never clobber reachability settings: only stamp side on fresh files, or
    # when --side was passed explicitly and differs.
    if dry_run:
        _log(f"[DRY-RUN] Would ensure {cfg} (side: {side}, existing: {existing})", quiet=quiet)
        return
    if not cfg.exists():
        _write_text(cfg, _default_config(side), dry_run=False, quiet=True)
        _log(f"[WRITE] {cfg} (side: {side})", quiet=quiet)
    elif existing is not None and existing != side:
        # --side was passed explicitly (main resolves None -> keep existing),
        # so reaching here with a mismatch means an explicit switch.
        text = re.sub(r"^side:\s*(green|red)\s*$", f"side: {side}", _read_text(cfg), flags=re.MULTILINE)
        cfg.write_text(text, encoding="utf-8")
        _log(f"[UPDATE] {cfg} (side: {existing} -> {side})", quiet=quiet)
    else:
        _log(f"[OK] {cfg} already configured (side: {existing or side})", quiet=quiet)


def _default_config(side: str) -> str:
    return f"""# Red-team exchange config — LOCAL values, edit per workspace copy.
side: {side}
redteam_enabled: true
redteam_accessible: false
redteam_path: null
return_to: {REDTEAM_DIR}/outbox
"""


def generate_readme(root: Path, *, force: bool, dry_run: bool, quiet: bool) -> bool:
    readme = _workspace_dir(root) / README_NAME
    if readme.exists() and not force:
        _log(f"[SKIP] {readme} already exists (use --force to overwrite)", quiet=quiet)
        return False
    return _write_text(readme, WORKSPACE_README, dry_run=dry_run, quiet=quiet)


def detect_agent_files(root: Path) -> list[str]:
    return [name for name in AGENT_DIRECTIVE_FILES if (root / name).exists()]


def _maybe_create_directives(root: Path, *, dry_run: bool, quiet: bool, assume_yes: bool = False) -> bool:
    """Q46-a: no directive file exists — ask (default yes) to create AGENTS.md.
    Non-interactive stdin (piped/CI) never blocks: falls back to INFO + skip,
    unless --yes was passed (scripted installs)."""
    target = root / "AGENTS.md"
    if dry_run:
        _log(f"[DRY-RUN] Would ask to create {target} with the protocol block", quiet=quiet)
        return False
    answer = "a" if assume_yes else "b"
    if not assume_yes and sys.stdin.isatty() and not quiet:
        print("Q1. No directive file found (AGENTS.md/CLAUDE.md/.cursorrules/GEMINI.md). "
              "Create AGENTS.md with the protocol block? (a/yes b/no, I'll copy manually) [a]: ")
        try:
            answer = (input().strip().lower() or "a")
        except EOFError:
            answer = "b"
    if answer not in ("a", "yes", "y"):
        _log("[INFO] Skipped AGENTS.md creation — copy the block manually when ready.", quiet=quiet)
        return False
    target.write_text("# AGENTS.md\n\n" + DIRECTIVE_BLOCK, encoding="utf-8")
    _log(f"[CREATE] {target} (protocol block installed)", quiet=quiet)
    return True


def inject_directives(root: Path, agent_files: Iterable[str], *, dry_run: bool, quiet: bool) -> list[str]:
    changed: list[str] = []
    for name in agent_files:
        path = root / name
        existing = _read_text(path)
        if DIRECTIVE_BLOCK.strip() in existing.strip():
            _log(f"[SKIP] {name} already contains Traffic-Light directives", quiet=quiet)
            continue
        replaced, old_version = _replace_stale_block(existing)
        if old_version is not None:
            if dry_run:
                _log(f"[DRY-RUN] Would replace stale v{old_version} directives in {name}", quiet=quiet)
                changed.append(name)
                continue
            path.write_text(replaced.rstrip("\n") + "\n", encoding="utf-8")
            _log(f"[UPDATE] {name} (replaced stale v{old_version} directives)", quiet=quiet)
            changed.append(name)
            continue
        if _DIRECTIVE_CORE.strip() in existing.strip():
            _log(f"[SKIP] {name} already contains Traffic-Light directives (manual paste)", quiet=quiet)
            continue
        new_content = existing.rstrip("\n") + "\n" + DIRECTIVE_BLOCK + "\n"
        if dry_run:
            _log(f"[DRY-RUN] Would append directives to {name}", quiet=quiet)
            changed.append(name)
            continue
        path.write_text(new_content, encoding="utf-8")
        _log(f"[UPDATE] {name}", quiet=quiet)
        changed.append(name)
    return changed


_LIFECYCLE_COMPLETED_RE = re.compile(
    r"^\s*>?\s*\*\*Lifecycle Status\*\*.*✅ COMPLETED", re.MULTILINE)
_LIFECYCLE_ANY_RE = re.compile(
    r"^\s*>?\s*\*\*Lifecycle Status\*\*.*?`(.*?)`", re.MULTILINE)
_KNOWN_LIFECYCLES = ("📋 PLANNED", "⏳ IN_PROGRESS", "🔁 REAUDIT_PENDING",
                     "✅ COMPLETED")


def archive_completed_plan(root: Path, *, dry_run: bool, quiet: bool) -> bool:
    plan = _workspace_dir(root) / PLAN_NAME
    if not plan.exists():
        return False
    text = _read_text(plan)
    if not _LIFECYCLE_COMPLETED_RE.search(text):
        _log(f"[INFO] Existing plan is not ✅ COMPLETED; skipping archive", quiet=quiet)
        return False

    if not check_reaudit(text):
        _log(f"[BLOCK] plan carries Verdict: FAIL; re-audit required before archive", quiet=quiet)
        return False

    blockers = _blocking_defect_ids(root, _plan_id_of(text))
    if blockers:
        _log(f"[BLOCK] open linked defects: {', '.join(blockers)}; "
             f"reconcile {LEDGER_NAME} before archive", quiet=quiet)
        return False

    archive_name = f"plan_{_now_str()}.md"
    archive_path = _workspace_dir(root) / ARCHIVE_DIR / archive_name
    if dry_run:
        _log(f"[DRY-RUN] Would archive {plan} -> {archive_path}", quiet=quiet)
        return True
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    plan.rename(archive_path)
    _log(f"[ARCHIVE] {plan} -> {archive_path}", quiet=quiet)
    return True


# ---------------------------------------------------------------------------
# Plan templates
# ---------------------------------------------------------------------------

PLAN_TEMPLATES: dict[str, str] = {
    "generic": """# [Feature / Fix Goal]
> **Lifecycle Status**: `📋 PLANNED`
> **Protocol Standard**: Traffic-Light Protocol v1.6.1
> **Planner (Green Team)**: <model id> (<app>) (Timestamp)
> **Reviewer A (Green Team)**: <model id> (<app>)
> **Verdict**: —
> **Executor (Amber Team)**: Pending
> **Active Task**: None
> **Plan-ID**: `<slug>-YYYYMMDD-HHMM` (stamped at creation; filename-derived, never reused — cited in packets, defect rows, and stash listings so agents and users track the same plan)

## 1. Problem Context & Architectural Scope
[Brief explanation of the objective, constraints, and architecture]

## 2. Execution Sequence

| # | Task | Status | Who | Affected / Edited Files | Effort | Verify | Notes / Reason |
|:--|:---|:---:|:---:|:---|:---:|:---:|:---|
| 1 | [Task 1] | `[PLANNED]` | Amber Team | • `path/to/file` | ~10m | `python3 -m py_compile path/to/file` | |
| 2 | [Task 2] | `[PLANNED]` | Amber Team | • `path/to/file` | ~10m | `python3 -m py_compile path/to/file` | |
| 3 | Verification & Tests | `[PLANNED]` | Amber Team | • `path/to/tests` | ~10m | `pytest path/to/tests` | |

### 📐 Surgical Anchors
<!-- Mandatory per task — including verification/test tasks (anchored to their test files). File = repo-relative path (new files: full new path). Symbol = function/class/method; use `(new symbol)` for new symbols and `(new file)` for new files. Lines = approximate range (new files: `L1–Ln (new)`). Change = INSERT | REPLACE | DELETE | ADD FIELD -->
**Task 1: [Task 1]**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `path/to/file` | `symbolName()` | L10–L25 | REPLACE | [Surgical edit reason] |

**Task 2: [Task 2]**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `path/to/file` | `AnotherSymbol() (new symbol)` | L50–L75 | INSERT | [Surgical edit reason] |

**Task 3: Verification & Tests**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `path/to/tests` | `test_symbolName()` | L1–L30 | REPLACE | [Assert the Task 1–2 edits] |

## 3. Verification Plan
```bash
# Example verification commands
python3 -m py_compile scripts/example.py
pytest
```
""",
    "backend": """# [Backend Feature / Fix]
> **Lifecycle Status**: `📋 PLANNED`
> **Protocol Standard**: Traffic-Light Protocol v1.6.1
> **Planner (Green Team)**: <model id> (<app>) (Timestamp)
> **Reviewer A (Green Team)**: <model id> (<app>)
> **Verdict**: —
> **Executor (Amber Team)**: Pending
> **Active Task**: None
> **Plan-ID**: `<slug>-YYYYMMDD-HHMM` (stamped at creation; filename-derived, never reused — cited in packets, defect rows, and stash listings so agents and users track the same plan)

## 1. Problem Context & Architectural Scope
[API contract, schema changes, business logic]

## 2. Execution Sequence

| # | Task | Status | Who | Affected / Edited Files | Effort | Verify | Notes |
|:--|:---|:---:|:---:|:---|:---:|:---:|:---|
| 1 | Database / Schema Migration | `[PLANNED]` | Amber Team | • `apps/<app>/models.py`<br>• `apps/<app>/migrations/` | ~15m | `python manage.py migrate --check` | |
| 2 | Backend API Implementation | `[PLANNED]` | Amber Team | • `apps/<app>/views.py`<br>• `apps/<app>/serializers.py`<br>• `urls.py` | ~30m | `pytest tests/test_views.py` | |
| 3 | Service / Business Logic | `[PLANNED]` | Amber Team | • `apps/<app>/services.py` | ~20m | `pytest tests/test_services.py` | |
| 4 | Tests & Verification | `[PLANNED]` | Amber Team | • `tests/test_*.py` | ~15m | `pytest tests/` | |

### 📐 Surgical Anchors
<!-- Mandatory per task — including verification/test tasks. Symbol = function/class/method; use (new symbol) for new symbols and (new file) for new files. Change = INSERT | REPLACE | DELETE | ADD FIELD -->
**Task 1: Database / Schema Migration**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `apps/<app>/models.py` | `<Model>Table` | L25–L45 | ADD FIELD | Add tenant UUID7 column |

**Task 2: Backend API Implementation**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `apps/<app>/views.py` | `<View>ViewSet` | L50–L90 | REPLACE | Filter queryset by company_id |
| `apps/<app>/serializers.py` | `<Model>Serializer` | L15–L35 | ADD FIELD | Expose tenant metadata |

**Task 3: Service / Business Logic**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `apps/<app>/services.py` | `<Domain>Service` | L20–L60 | REPLACE | Enforce tenant scope in business rules |

**Task 4: Tests & Verification**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `tests/test_<app>.py` | `test_tenant_scoping()` | L1–L40 | INSERT | Cover migration + API + service edits |

## 3. Verification Plan
```bash
python3 -m py_compile src/**/*.py
pytest
python manage.py migrate --check
```
""",
    "frontend": """# [Frontend Feature / Fix]
> **Lifecycle Status**: `📋 PLANNED`
> **Protocol Standard**: Traffic-Light Protocol v1.6.1
> **Planner (Green Team)**: <model id> (<app>) (Timestamp)
> **Reviewer A (Green Team)**: <model id> (<app>)
> **Verdict**: —
> **Executor (Amber Team)**: Pending
> **Active Task**: None
> **Plan-ID**: `<slug>-YYYYMMDD-HHMM` (stamped at creation; filename-derived, never reused — cited in packets, defect rows, and stash listings so agents and users track the same plan)

## 1. Problem Context & Architectural Scope
[UI/UX changes, component architecture, state management]

## 2. Execution Sequence

| # | Task | Status | Who | Affected / Edited Files | Effort | Verify | Notes |
|:--|:---|:---:|:---:|:---|:---:|:---:|:---|
| 1 | Component / View Implementation | `[PLANNED]` | Amber Team | • `src/components/...`<br>• `src/views/...` | ~25m | `npm run build` | |
| 2 | State / API Integration | `[PLANNED]` | Amber Team | • `src/stores/...`<br>• `src/api/...` | ~20m | `npm run test:unit` | |
| 3 | Styling & Responsiveness | `[PLANNED]` | Amber Team | • `src/styles/...` | ~15m | `npm run build` | |
| 4 | Tests & Lint | `[PLANNED]` | Amber Team | • `src/**/*.test.*` | ~15m | `npm run lint` | |

### 📐 Surgical Anchors
<!-- Mandatory per task — including verification/test tasks. Symbol = function/class/method; use (new symbol) for new symbols and (new file) for new files. Change = INSERT | REPLACE | DELETE | ADD FIELD -->
**Task 1: Component / View Implementation**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `src/views/ProfileView.vue` | `TenantSwitch (new symbol)` | L40–L80 | INSERT | Render tenant switch widget |

**Task 2: State / API Integration**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `src/stores/auth.ts` | `useAuthStore` | L20–L45 | ADD FIELD | Add active company ID state |

**Task 3: Styling & Responsiveness**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `src/styles/profile.css` | `.tenant-switch` | L10–L40 | REPLACE | Responsive layout for switch widget |

**Task 4: Tests & Lint**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `src/views/ProfileView.test.ts` | `renders tenant switch` | L1–L30 | INSERT | Cover view + store edits |

## 3. Verification Plan
```bash
npm run lint
npm run test:unit
npm run build
```
""",
    "mobile": """# [Mobile Feature / Fix]
> **Lifecycle Status**: `📋 PLANNED`
> **Protocol Standard**: Traffic-Light Protocol v1.6.1
> **Planner (Green Team)**: <model id> (<app>) (Timestamp)
> **Reviewer A (Green Team)**: <model id> (<app>)
> **Verdict**: —
> **Executor (Amber Team)**: Pending
> **Active Task**: None
> **Plan-ID**: `<slug>-YYYYMMDD-HHMM` (stamped at creation; filename-derived, never reused — cited in packets, defect rows, and stash listings so agents and users track the same plan)

## 1. Problem Context & Architectural Scope
[Flutter/Dart changes, offline sync, native integration]

## 2. Execution Sequence

| # | Task | Status | Who | Affected / Edited Files | Effort | Notes |
|:--|:---|:---:|:---:|:---|:---:|:---|
| 1 | Model / Repository Layer | `[PLANNED]` | Amber Team | • `lib/models/...`<br>• `lib/repositories/...` | ~20m | |
| 2 | UI / Screen Implementation | `[PLANNED]` | Amber Team | • `lib/screens/...`<br>• `lib/widgets/...` | ~25m | |
| 3 | Service / Native Integration | `[PLANNED]` | Amber Team | • `lib/services/...` | ~20m | |
| 4 | Tests, Lint & Build | `[PLANNED]` | Amber Team | • `test/...` | ~15m | `flutter build apk --release` | |

### 📐 Surgical Anchors
<!-- Mandatory per task — including verification/test tasks. Symbol = function/class/method; use (new symbol) for new symbols and (new file) for new files. Change = INSERT | REPLACE | DELETE | ADD FIELD -->
**Task 1: Model / Repository Layer**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `lib/models/user.dart` | `UserModel` | L15–L40 | ADD FIELD | Add tenant foreign key |
| `lib/repositories/user_repo.dart` | `getUserById()` | L60–L85 | REPLACE | Scope query by companyId |

**Task 2: UI / Screen Implementation**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `lib/screens/user_screen.dart` | `_buildProfileCard()` | L120–L165 | REPLACE | Display tenant details |

**Task 3: Service / Native Integration**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `lib/services/sync_service.dart` | `pushPending()` | L40–L80 | REPLACE | Include companyId in sync payload |

**Task 4: Tests, Lint & Build**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `test/user_repo_test.dart` | `testCompanyIdScoping() (new symbol)` | L1–L40 | INSERT | Cover model + UI + service edits |

## 3. Verification Plan
```bash
flutter analyze
flutter test
flutter build apk --release
```
""",
    "devops": """# [Infrastructure / DevOps Feature / Fix]
> **Lifecycle Status**: `📋 PLANNED`
> **Protocol Standard**: Traffic-Light Protocol v1.6.1
> **Planner (Green Team)**: <model id> (<app>) (Timestamp)
> **Reviewer A (Green Team)**: <model id> (<app>)
> **Verdict**: —
> **Executor (Amber Team)**: Pending
> **Active Task**: None
> **Plan-ID**: `<slug>-YYYYMMDD-HHMM` (stamped at creation; filename-derived, never reused — cited in packets, defect rows, and stash listings so agents and users track the same plan)

## 1. Problem Context & Architectural Scope
[Networking, containers, CI/CD, orchestration]

## 2. Execution Sequence

| # | Task | Status | Who | Affected / Edited Files | Effort | Verify | Notes |
|:--|:---|:---:|:---:|:---|:---:|:---:|:---|
| 1 | Configuration Update | `[PLANNED]` | Amber Team | • `docker-compose.yml`<br>• `compose.yaml` | ~15m | `docker compose config` | |
| 2 | Proxy / Network / Secrets | `[PLANNED]` | Amber Team | • `traefik/...`<br>• `.env.example` | ~20m | `curl -f http://localhost/health` | |
| 3 | Deployment / CI Pipeline | `[PLANNED]` | Amber Team | • `.github/workflows/...` | ~15m | `docker compose ps` | |
| 4 | Smoke Tests & Verification | `[PLANNED]` | Amber Team | • `scripts/...` | ~15m | `bash scripts/smoke.sh` | |

### 📐 Surgical Anchors
<!-- Mandatory per task — including verification/test tasks. Symbol = function/class/method; use (new symbol) for new symbols and (new file) for new files. Change = INSERT | REPLACE | DELETE | ADD FIELD -->
**Task 1: Configuration Update**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `docker-compose.yml` | `services.api.environment` | L30–L55 | REPLACE | Inject tenant routing flag |

**Task 2: Proxy / Network / Secrets**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `traefik/dynamic.yml` | `http.routers.api` | L10–L30 | REPLACE | Add custom header rule |

**Task 3: Deployment / CI Pipeline**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `.github/workflows/deploy.yml` | `jobs.deploy.steps` | L20–L50 | INSERT | Gate deploy on tenant smoke test |

**Task 4: Smoke Tests & Verification**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `scripts/smoke.sh` | `check_tenant_route()` | L1–L30 | REPLACE | Assert compose + proxy + pipeline edits |

## 3. Verification Plan
```bash
docker compose config
docker compose up -d
docker compose ps
curl -f http://localhost/health
```
""",
}


ANCHOR_CHANGES = ("INSERT", "REPLACE", "DELETE", "ADD FIELD")
_ANCHOR_LINES_RE = re.compile(r"^L\d+(\s*[–—-]\s*L(\d+|n))?(\s*\(new\))?$")
PLAN_CHANGELOG_NAME = "plan_changelog.md"
PLAN_HASH_NAME = ".plan_hash"


def ensure_plan_changelog(root: Path, *, dry_run: bool, quiet: bool) -> None:
    """Create the plan audit log once — never overwrite an existing one.
    Green side only; lives under .protocol/ so it is gitignored + backed up."""
    log = _workspace_dir(root) / PLAN_CHANGELOG_NAME
    if log.exists():
        _log(f"[SKIP] {log} already exists (append-only, never auto-overwritten)", quiet=quiet)
        return
    if dry_run:
        _log(f"[DRY-RUN] Would create {log}", quiet=quiet)
        return
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text("# Plan Changelog — append-only audit log for plan.md edits\n", encoding="utf-8")
    _log(f"[WRITE] {log}", quiet=quiet)


def snapshot_plan_hash(root: Path, *, dry_run: bool, quiet: bool) -> None:
    """Record the current plan.md hash as the authorized baseline. Call after
    every authorized edit (creation, --log-edit); --check compares against it."""
    plan_path = _workspace_dir(root) / PLAN_NAME
    if not plan_path.exists():
        return
    if dry_run:
        _log(f"[DRY-RUN] Would snapshot hash of {plan_path}", quiet=quiet)
        return
    (_workspace_dir(root) / PLAN_HASH_NAME).write_text(
        _content_hash(_read_text(plan_path)), encoding="utf-8")
    _log(f"[SNAPSHOT] plan hash recorded for {plan_path}", quiet=quiet)


def plan_modified_since_snapshot(root: Path) -> bool | None:
    """None when there is no plan or no baseline yet (legacy plans);
    otherwise True when plan.md differs from the last authorized snapshot."""
    plan_path = _workspace_dir(root) / PLAN_NAME
    hash_path = _workspace_dir(root) / PLAN_HASH_NAME
    if not plan_path.exists() or not hash_path.exists():
        return None
    return _content_hash(_read_text(plan_path)) != _read_text(hash_path).strip()


def _load_plan_template(name: str, prefix: str | None = None) -> str:
    """Single-source plan templates: prefer the sibling templates/plan_<name>.md
    file (the reviewed source), fall back to the embedded PLAN_TEMPLATES dict
    (vendored copies without templates/, or older checkouts).
    Supports callsign prefixing (e.g. TA -> TA-Green, TA-Amber, TA-Red)."""
    candidate = Path(__file__).parent / "templates" / f"plan_{name}.md"
    body = candidate.read_text(encoding="utf-8") if candidate.exists() else PLAN_TEMPLATES.get(name, PLAN_TEMPLATES["generic"])
    p = prefix if prefix is not None else _PREFIX_OVERRIDE
    if p:
        body = body.replace("(Green Team)", f"({p}-Green)")
        body = body.replace("(Amber Team)", f"({p}-Amber)")
        body = body.replace("Amber Team", f"{p}-Amber")
    return body


_VERDICT_RE = re.compile(
    r"^\s*>?\s*\*\*Verdict\*\*:?\s*`?([^`\n]*)`?", re.MULTILINE)


def check_reaudit(plan_text: str) -> bool:
    """Re-audit gate: False only when the Lifecycle header reads ✅ COMPLETED
    while the Verdict header reads FAIL. Header-line parse only; no changelog
    scan. A 🔁 REAUDIT_PENDING plan passes (it is not COMPLETED)."""
    if not _LIFECYCLE_COMPLETED_RE.search(plan_text):
        return True
    match = _VERDICT_RE.search(plan_text)
    verdict = (match.group(1).strip().strip("`").upper() if match else "")
    return verdict != "FAIL"


def validate_plan_header(plan_text: str) -> list[str]:
    """Check protocol version and attribution headers. Returns warnings, not
    hard violations, so older plans do not suddenly fail."""
    warnings: list[str] = []
    version_match = re.search(r"\*\*Protocol Standard\*\*[:\s]+Traffic-Light Protocol v([\d.]+)", plan_text)
    if not version_match:
        warnings.append("plan header missing 'Protocol Standard: Traffic-Light Protocol vX.Y.Z'")
    elif version_match.group(1) != __version__:
        warnings.append(f"plan protocol version {version_match.group(1)} != installed {__version__}")
    if not re.search(r"\*\*Planner \(Green Team\)\*\*[:\s]+", plan_text):
        warnings.append("plan header missing 'Planner (Green Team): <model id> (<app>)'")
    if not re.search(r"\*\*Reviewer A \(Green Team\)\*\*[:\s]+", plan_text):
        warnings.append("plan header missing 'Reviewer A (Green Team): <model id> (<app>)'")
    if not _VERDICT_RE.search(plan_text):
        warnings.append("plan header missing 'Verdict: PASS | FAIL | —'")
    lifecycle_match = _LIFECYCLE_ANY_RE.search(plan_text)
    if lifecycle_match:
        seen = [s for s in _KNOWN_LIFECYCLES if s in lifecycle_match.group(1)]
        if not seen:
            warnings.append(f"plan Lifecycle Status value unrecognized: {lifecycle_match.group(1).strip()[:40]}")
    return warnings


def validate_anchors(plan_text: str) -> list[str]:
    """Machine-check the Surgical Anchors mandate. Returns structural violation
    strings (empty = valid). Checks: every task-table row has a matching
    '**Task N:' anchor section; every anchor row has 5 columns with a valid
    Change enum and a parseable Lines range; INSERT anchors use new-symbol/file
    markers; REPLACE/DELETE/ADD FIELD anchors do not."""
    violations: list[str] = []
    task_rows = re.findall(r"^\|\s*(\d+)\s*\|", plan_text, re.MULTILINE)
    if not task_rows:
        return ["no task-table rows found (expected '| N | Task | ...' rows)"]
    anchor_sections = re.findall(r"^(?:###\s+|\*\*|#{1,4}\s*\*\*)Task\s+(\d+)\s*:", plan_text, re.MULTILINE)
    for n in task_rows:
        if n not in anchor_sections:
            violations.append(f"Task {n}: missing '**Task {n}:' Surgical Anchors section")
    anchor_blocks = re.split(r"^#+\s*.*Surgical Anchors.*$", plan_text, flags=re.MULTILINE)
    body = anchor_blocks[-1] if len(anchor_blocks) > 1 else ""
    body = re.split(r"^##\s+", body, flags=re.MULTILINE)[0]
    anchor_rows = [ln for ln in body.splitlines()
                   if ln.strip().startswith("|") and not ln.strip().startswith("| File")
                   and not ln.strip().startswith("|:")]
    if task_rows and not anchor_rows:
        violations.append("Surgical Anchors section present but holds no anchor rows")
    for ln in anchor_rows:
        cols = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cols) < 5:
            violations.append(f"anchor row has {len(cols)} columns (need 5): {ln.strip()[:80]}")
            continue
        file_col = cols[0].strip().strip("`").strip()
        _, symbol, lines, change, _ = cols[:5]
        symbol = symbol.strip("`")
        lines = lines.strip("`")
        change = change.strip("`")
        if "*" in file_col or "?" in file_col:
            violations.append(f"anchor row has glob path in File column (use exact repo-relative path): {ln.strip()[:80]}")
        if not symbol:
            violations.append(f"anchor row has placeholder symbol: {ln.strip()[:80]}")
        elif symbol.startswith("[") and not file_col.endswith("CHANGELOG.md"):
            violations.append(f"anchor row has placeholder symbol (avoid leading '[' in Symbol column, e.g. use 'Section 2.1.0' instead of '[2.1.0]'; allowed only for CHANGELOG.md): {ln.strip()[:80]}")
        if not _ANCHOR_LINES_RE.match(lines):
            violations.append(f"anchor row has bad Lines (want L10–L25): {ln.strip()[:80]}")
        if change not in ANCHOR_CHANGES:
            violations.append(f"anchor row has bad Change (want {' | '.join(ANCHOR_CHANGES)}): {ln.strip()[:80]}")
            continue
        is_new_symbol = "(new symbol)" in symbol or symbol == "(new file)"
        is_new_file = "(new file)" in symbol or lines.endswith("(new)")
        # REPLACE/DELETE/ADD FIELD must target existing symbols/files, so new markers are wrong there.
        if change in ("REPLACE", "DELETE", "ADD FIELD") and (is_new_symbol or is_new_file):
            violations.append(f"{change} anchor should not use '(new ...)' marker: {ln.strip()[:80]}")
        # INSERT may add code into an existing symbol OR create a new symbol/file; new markers are only required for the latter.
        # We do not hard-fail INSERT anchors without new markers because adding a code block to an existing function is valid.
    for ln in plan_text.splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|", ln)
        if not m:
            continue
        bugs = _BUG_ID_RE.findall(ln)
        if bugs and not _row_has_proof(ln):
            violations.append(
                f"Task {m.group(1)}: cites {bugs[0]} but anchors no test file "
                f"(add a Verify cell or (manual-verify: reason))")
    return violations


def check_task_status_consistency(plan_text: str) -> list[str]:
    """Machine guard for Amber completion. When Lifecycle is ✅ COMPLETED or
    🔁 REAUDIT_PENDING, every task row in Section 2 must read [COMPLETED].
    Returns violation strings (empty = consistent)."""
    violations: list[str] = []
    lifecycle_match = _LIFECYCLE_ANY_RE.search(plan_text)
    lifecycle = (lifecycle_match.group(1).strip() if lifecycle_match else "")
    if "✅ COMPLETED" not in lifecycle and "🔁 REAUDIT_PENDING" not in lifecycle:
        return violations
    for ln in plan_text.splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|", ln)
        if not m:
            continue
        if "|:--" in ln or "| --" in ln or "|---" in ln:
            continue
        cols = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cols) < 3:
            continue
        sm = re.search(r"\[(PLANNED|IN_PROGRESS|COMPLETED|ERROR|INCOMPLETE)\]",
                       cols[2])
        if not sm:
            continue
        status = sm.group(1)
        if status != "COMPLETED":
            violations.append(
                f"Task {m.group(1)}: status [{status}] not allowed while "
                f"Lifecycle is {lifecycle.strip()[:24]} (all rows must be "
                f"[COMPLETED])")
    return violations


def check_premature_completion(plan_text: str) -> bool:
    """True when Lifecycle reads ✅ COMPLETED but Verdict is not PASS
    (pending / — / FAIL / missing)."""
    if not _LIFECYCLE_COMPLETED_RE.search(plan_text):
        return False
    match = _VERDICT_RE.search(plan_text)
    verdict = (match.group(1).strip().strip("`").upper() if match else "")
    return verdict != "PASS"


def _extract_section2_files(plan_text: str) -> set[str]:
    """Best-effort extraction of file paths from the Section 2 task table's
    'Affected / Edited Files' column. Returns empty set when nothing parseable
    is found (caller skips the check in that case)."""
    files: set[str] = set()
    m = re.search(r"^##\s+2\.\s+Execution Sequence.*?(?=^###\s+📐|^##\s+3\.|^##\s+##)",
                  plan_text, re.MULTILINE | re.DOTALL)
    block = m.group(0) if m else ""
    for ln in block.splitlines():
        if not re.match(r"^\|\s*\d+\s*\|", ln):
            continue
        if "|:--" in ln or "|---" in ln:
            continue
        cols = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cols) < 5:
            continue
        # Affected/Edited Files is the 5th column in the standard template.
        cell = cols[4]
        for tok in re.findall(r"`([^`]+)`", cell):
            tok = tok.strip().lstrip("•").strip()
            if ("/" in tok or "." in tok) and " " not in tok:
                files.add(tok)
        for tok in re.findall(r"•\s*`?([^\s|`]+)`?", cell):
            tok = tok.strip().strip("`")
            if ("/" in tok or "." in tok) and " " not in tok:
                files.add(tok)
    return files


def _extract_anchor_files(plan_text: str) -> set[str]:
    """Collect the File column values from Section 3 Surgical Anchor rows."""
    files: set[str] = set()
    for ln in plan_text.splitlines():
        if not ln.strip().startswith("|"):
            continue
        if "|:--" in ln or "|---" in ln or "File | Symbol" in ln:
            continue
        cols = [c.strip().strip("`").strip() for c in ln.strip().strip("|").split("|")]
        if len(cols) < 5:
            continue
        candidate = cols[0]
        if ("/" in candidate or "." in candidate) and " " not in candidate \
                and candidate.lower() not in ("file", ""):
            files.add(candidate)
    return files


def check_unindexed_files(plan_text: str) -> list[str]:
    """Warning-only: files listed in Section 2 but absent from Section 3 anchors.
    Returns warning strings (empty = none or nothing parseable)."""
    warnings: list[str] = []
    sec_files = _extract_section2_files(plan_text)
    if not sec_files:
        return warnings
    anchor_files = _extract_anchor_files(plan_text)
    for f in sorted(sec_files):
        if f not in anchor_files:
            warnings.append(f"File listed in Section 2 but missing from "
                            f"Section 3 anchors: {f}")
    return warnings


def log_plan_edit(root: Path, model_id: str, action: str, *, dry_run: bool = False,
                  quiet: bool = False) -> None:
    """Append an audit entry to the plan changelog. Idempotent-safe."""
    log_path = _workspace_dir(root) / PLAN_CHANGELOG_NAME
    timestamp = datetime.datetime.now().isoformat(timespec="seconds")
    entry = f"- [{timestamp}] {model_id}: {action}\n"
    if dry_run:
        _log(f"[DRY-RUN] Would append to {log_path}: {entry.strip()}", quiet=quiet)
        return
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as f:
        f.write(entry)
    _log(f"[LOG] {log_path}: {entry.strip()}", quiet=quiet)


def generate_plan(root: Path, title: str, template: str, *, dry_run: bool, quiet: bool,
                  prefix: str | None = None) -> bool:
    archive_completed_plan(root, dry_run=dry_run, quiet=quiet)
    plan_path = _workspace_dir(root) / PLAN_NAME
    if plan_path.exists():
        _log(f"[SKIP] {plan_path} already exists; use plan-greenteam (auto-stash) or plan-stash-greenteam first", quiet=quiet)
        return False

    body = _load_plan_template(template, prefix=prefix)
    body = re.sub(r"Traffic-Light Protocol v[\d.]+",
                  f"Traffic-Light Protocol v{__version__}", body, count=1)
    if title:
        body = body.replace("[Feature / Fix Goal]", title, 1)
        for pfx in ["[Backend ", "[Frontend ", "[Mobile ", "[Infrastructure / DevOps "]:
            body = body.replace(pfx + "Feature / Fix]", f"{pfx}{title}]", 1)

    if dry_run:
        _log(f"[DRY-RUN] Would create {plan_path} (template={template})", quiet=quiet)
        return True
    ok = _write_text(plan_path, body, dry_run=False, quiet=quiet)
    if ok:
        log_plan_edit(root, "plan-greenteam",
                      f"created plan from template '{template}'"
                      + (f" titled '{title}'" if title else ""),
                      dry_run=False, quiet=quiet)
        snapshot_plan_hash(root, dry_run=False, quiet=quiet)
    return ok


# ---------------------------------------------------------------------------
# Versions, backup/restore, uninstall
# ---------------------------------------------------------------------------

VERSIONS_NAME = "versions.json"
BACKUP_PREFIX = "protocol-backup"


def _versions_path(root: Path) -> Path:
    return root / RUNTIME_ROOT / VERSIONS_NAME


def read_versions(root: Path) -> dict:
    try:
        data = json.loads(_read_text(_versions_path(root)))
    except (json.JSONDecodeError, OSError):
        return {}
    return data if isinstance(data, dict) else {}


def stamp_version(root: Path, *, dry_run: bool, quiet: bool) -> None:
    """Record this protocol's code version in .agent/protocol/versions.json (merged —
    other protocols' keys are never touched). Staleness becomes a --check
    output instead of a file diff."""
    if dry_run:
        _log(f"[DRY-RUN] Would stamp {PROTOCOL_KEY}={__version__} in {_versions_path(root)}",
             quiet=quiet)
        return
    _versions_path(root).parent.mkdir(parents=True, exist_ok=True)
    versions = read_versions(root)
    for leg_k in LEGACY_PROTOCOL_KEYS:
        versions.pop(leg_k, None)
    if versions.get(PROTOCOL_KEY) == __version__:
        _log(f"[OK] version already stamped ({PROTOCOL_KEY}={__version__})", quiet=quiet)
        return
    versions[PROTOCOL_KEY] = __version__
    _versions_path(root).write_text(json.dumps(versions, indent=2) + "\n", encoding="utf-8")
    _log(f"[STAMP] {PROTOCOL_KEY}={__version__} in {_versions_path(root)}", quiet=quiet)


def _runtime_dirs(root: Path) -> list[Path]:
    return [_workspace_dir(root), _redteam_dir(root)]


def _backup_name() -> str:
    return f"{BACKUP_PREFIX}-{PROTOCOL_KEY}-{_now_str()}.tar.gz"


def backup_runtime(root: Path, *, dry_run: bool, quiet: bool, dest: str | None = None) -> Path | None:
    """Snapshot runtime dirs + a manifest into a root-level tar.gz bundle.
    The bundle is the archive Q61-a requires: uninstall reuses it, restore reads it."""
    existing = [d for d in _runtime_dirs(root) if d.exists()]
    agent_files = detect_agent_files(root)
    with_block = [f for f in agent_files if _has_block(_read_text(root / f))]
    gi_lines = _read_text(root / ".gitignore").splitlines() if (root / ".gitignore").exists() else []
    manifest = {
        "protocol": PROTOCOL_KEY,
        "version": __version__,
        "created": datetime.datetime.now().isoformat(timespec="seconds"),
        "paths": sorted(str(d.relative_to(root)) for d in existing),
        "directive_files": with_block,
        "gitignore_had_protocol_line": GITIGNORE_LINE in gi_lines,
    }
    target = Path(dest) if dest else root / _backup_name()
    if dry_run:
        _log(f"[DRY-RUN] Would write backup {target} "
             f"({len(existing)} dir(s), {len(with_block)} directive file(s))", quiet=quiet)
        return target
    if not existing:
        _log("[INFO] No runtime dirs to back up (manifest-only bundle).", quiet=quiet)
    with tarfile.open(target, "w:gz") as tar:
        data = json.dumps(manifest, indent=2).encode("utf-8")
        info = tarfile.TarInfo("manifest.json")
        info.size = len(data)
        tar.addfile(info, io.BytesIO(data))
        for d in existing:
            tar.add(str(d.relative_to(root)), arcname=str(d.relative_to(root)))
    _log(f"[BACKUP] {target} ({', '.join(manifest['paths']) or 'manifest only'})", quiet=quiet)
    return target


def _extract_member(tar: tarfile.TarFile, member: tarfile.TarInfo, path: Path) -> None:
    # filter="data" (3.12+) blocks absolute paths + .. escapes in foreign bundles;
    # fallback for older interpreters without the backport.
    try:
        tar.extract(member, path=path, filter="data")
    except TypeError:
        tar.extract(member, path=path)


def restore_bundle(root: Path, bundle: str, *, force: bool, dry_run: bool, quiet: bool) -> int:
    """Restore files from a backup bundle. Merge by default (existing files kept);
    --force overwrites. Re-ensures gitignore + directives via the idempotent paths."""
    path = Path(bundle)
    if not path.exists():
        print(f"[ERROR] backup bundle not found: {path}")
        return 1
    with tarfile.open(path, "r:gz") as tar:
        members = [m for m in tar.getmembers() if m.name != "manifest.json"]
        if dry_run:
            for m in members:
                dest = root / m.name
                action = "overwrite" if (dest.exists() and force) else ("keep" if dest.exists() else "restore")
                _log(f"[DRY-RUN] Would {action}: {dest}", quiet=quiet)
            return 0
        kept, restored, overwritten = 0, 0, 0
        for m in members:
            dest = root / m.name
            existed = dest.exists()
            if existed and not force:
                kept += 1
                continue
            _extract_member(tar, m, root)
            if existed:
                overwritten += 1
            else:
                restored += 1
    _log(f"[RESTORE] {path}: {restored} restored, {overwritten} overwritten, {kept} kept.",
         quiet=quiet)
    ensure_gitignore(root, dry_run=False, quiet=quiet, side="green")
    for name in detect_agent_files(root):
        inject_directives(root, [name], dry_run=False, quiet=quiet)
    stamp_version(root, dry_run=False, quiet=quiet)
    _log("[HINT] Directives/gitignore re-ensured; AGENTS.md creation still follows Q1-a on next init.",
         quiet=quiet)
    return 0


def remove_directives(root: Path, *, dry_run: bool, quiet: bool) -> list[str]:
    """Extract this protocol's directive block (any version) from agent files.
    Never deletes files."""
    pattern = _block_pattern()
    changed = []
    for name in detect_agent_files(root):
        path = root / name
        text = _read_text(path)
        if DIRECTIVE_BLOCK.strip() not in text.strip() and not pattern.search(text):
            continue
        if dry_run:
            _log(f"[DRY-RUN] Would remove directives from {name}", quiet=quiet)
            changed.append(name)
            continue
        new_text = pattern.sub("\n", text)
        new_text = new_text.replace(DIRECTIVE_BLOCK, "\n")
        new_text = re.sub(r"\n{3,}", "\n\n", new_text).strip() + "\n"
        path.write_text(new_text, encoding="utf-8")
        _log(f"[REMOVE] directives from {name}", quiet=quiet)
        changed.append(name)
    return changed


def uninstall_protocol(root: Path, *, skip_backup: bool, dry_run: bool, quiet: bool) -> int:
    """Archive-first removal (Q61-a): backup bundle, drop runtime dirs, extract
    directives, drop own versions key. The `.protocol/` gitignore line is pruned
    only when `.protocol/` ends up empty. Re-run is a no-op (exit 0)."""
    installed = (any(d.exists() for d in _runtime_dirs(root))
                 or remove_directives(root, dry_run=True, quiet=True)
                 or PROTOCOL_KEY in read_versions(root))
    if not installed:
        _log(f"[OK] {PROTOCOL_KEY} not installed — nothing to remove.", quiet=quiet)
        return 0
    bundle = None
    if not skip_backup:
        bundle = backup_runtime(root, dry_run=dry_run, quiet=quiet)
    elif dry_run:
        _log("[DRY-RUN] Would skip backup (--skip-backup)", quiet=quiet)
    else:
        _log("[WARN] --skip-backup: runtime data will be destroyed without an archive.", quiet=quiet)
    for d in _runtime_dirs(root):
        if d.exists():
            if dry_run:
                _log(f"[DRY-RUN] Would remove {d}", quiet=quiet)
            else:
                shutil.rmtree(d)
                _log(f"[REMOVE] {d}", quiet=quiet)
    remove_directives(root, dry_run=dry_run, quiet=quiet)
    if not dry_run:
        versions = read_versions(root)
        versions.pop(PROTOCOL_KEY, None)
        if versions:
            _versions_path(root).write_text(json.dumps(versions, indent=2) + "\n", encoding="utf-8")
        elif _versions_path(root).exists():
            _versions_path(root).unlink()
        runtime_root = root / RUNTIME_ROOT
        if runtime_root.exists() and not any(runtime_root.iterdir()):
            runtime_root.rmdir()
            _log(f"[REMOVE] empty {runtime_root}", quiet=quiet)
        gi = root / ".gitignore"
        lines = _read_text(gi).splitlines() if gi.exists() else []
        if (GITIGNORE_LINE in lines and not (root / RUNTIME_ROOT).exists()):
            remaining = [ln for ln in lines if ln != GITIGNORE_LINE]
            if "".join(remaining).strip():
                gi.write_text("\n".join(remaining).rstrip("\n") + "\n", encoding="utf-8")
            else:
                gi.unlink()
                _log(f"[REMOVE] {gi} (only held the .protocol/ line)", quiet=quiet)
            _log(f"[PRUNE] {GITIGNORE_LINE!r} (.protocol/ gone)", quiet=quiet)
    if bundle is not None and not dry_run:
        _log(f"[ARCHIVE] runtime preserved in {bundle} — delete it to complete the uninstall.",
             quiet=quiet)
    return 0


# ---------------------------------------------------------------------------
# Status check
# ---------------------------------------------------------------------------

def status_check(root: Path, *, json_output: bool, quiet: bool) -> dict:
    workspace = _workspace_dir(root)
    plan_path = workspace / PLAN_NAME
    gitignore = root / ".gitignore"
    gi_lines = _read_text(gitignore).splitlines() if gitignore.exists() else []

    legacy = root / LEGACY_WORKSPACE_DIR
    if legacy.exists():
        # stderr: stdout must stay pure JSON under --json.
        print(f"[WARN] legacy workspace {legacy} found (pre-Q39 name). "
              "Migrate: mv green_amber_red_teams green_amber_red_workspace, re-run init, "
              "drop the stale .gitignore line.", file=sys.stderr)
    pre_consolidation_ws = root / WORKSPACE_LEAF
    if pre_consolidation_ws.exists():
        print(f"[WARN] pre-consolidation runtime {pre_consolidation_ws} found. "
              f"Migrate: mv {WORKSPACE_LEAF} {WORKSPACE_DIR}, re-run init.", file=sys.stderr)
    legacy_redteam = _proto_dir(root) / REDTEAM_LEAF
    if _legacy_redteam_has_content(legacy_redteam):
        print(f"[WARN] pre-consolidation exchange {legacy_redteam} holds content. "
              f"Re-run init to migrate packet contents + customized config.yml to {REDTEAM_DIR}/.", file=sys.stderr)
    redteam = _redteam_dir(root)
    installed = read_versions(root).get(PROTOCOL_KEY)
    if not installed:
        for leg_k in LEGACY_PROTOCOL_KEYS:
            if leg_k in read_versions(root):
                installed = read_versions(root)[leg_k]
                break
    result: dict = {
        "code_version": __version__,
        "installed_version": installed,
        "version_ok": installed == __version__,
        "workspace_dir": str(workspace),
        "workspace_exists": workspace.exists(),
        "dual_presence": str(_dual_presence(root)) if _dual_presence(root) else None,
        "legacy_workspace_found": legacy.exists(),
        "pre_consolidation_runtime_found": pre_consolidation_ws.exists(),
        "archive_exists": (workspace / ARCHIVE_DIR).exists(),
        "stash_exists": (workspace / STASH_DIR).exists(),
        "gitignore_ok": GITIGNORE_LINE in gi_lines,
        "side": _read_config_side(redteam),
        "redteam_skeleton_ok": all((redteam / sub).exists() for sub in REDTEAM_SUBDIRS),
        "readme_exists": (workspace / README_NAME).exists(),
        "plan_exists": plan_path.exists(),
        "ledger_exists": (workspace / LEDGER_NAME).exists(),
        "agent_files": detect_agent_files(root),
        "directives_ok": any(_has_block(_read_text(root / f))
                             for f in detect_agent_files(root)),
        "directives_hint": (None if detect_agent_files(root) else
                            "No directive file found — run init and answer Q1-a to create AGENTS.md."),
        "project_type": detect_project_type(root),
    }

    if plan_path.exists():
        plan_text = _read_text(plan_path)
        statuses = re.findall(r"📋 PLANNED|⏳ IN_PROGRESS|🔁 REAUDIT_PENDING|✅ COMPLETED", plan_text)
        result["plan_status"] = statuses[0] if statuses else "unknown"
        anchor_violations = validate_anchors(plan_text)
        header_warnings = validate_plan_header(plan_text)
        result["anchors_ok"] = not anchor_violations
        result["anchors_violations"] = anchor_violations
        result["plan_version_ok"] = not any("protocol version" in w for w in header_warnings)
        result["plan_attribution_ok"] = not any("Planner" in w or "Reviewer A" in w for w in header_warnings)
        result["plan_header_warnings"] = header_warnings
        verdict_match = _VERDICT_RE.search(plan_text)
        result["verdict"] = ((verdict_match.group(1).strip().strip("`")
                              if verdict_match else "—") or "—")
        result["reaudit_ok"] = check_reaudit(plan_text)
        task_status_violations = check_task_status_consistency(plan_text)
        result["task_status_ok"] = not task_status_violations
        result["task_status_violations"] = task_status_violations
        result["premature_completion"] = check_premature_completion(plan_text)
        result["premature_completion_ok"] = not result["premature_completion"]
        result["unindexed_files_warnings"] = check_unindexed_files(plan_text)
        result["plan_changelog_exists"] = (workspace / PLAN_CHANGELOG_NAME).exists()
        result["plan_modified_since_snapshot"] = plan_modified_since_snapshot(root)
        ledger_stale = check_ledger(plan_text, root)
        result["ledger_ok"] = not ledger_stale
        result["ledger_stale_rows"] = ledger_stale
        gaps_uncovered = check_gaps(root)
        result["gaps_ok"] = not gaps_uncovered
        result["gaps_uncovered_plans"] = gaps_uncovered
    else:
        result["plan_status"] = None
        result["anchors_ok"] = None
        result["anchors_violations"] = []
        result["plan_version_ok"] = None
        result["plan_attribution_ok"] = None
        result["plan_header_warnings"] = []
        result["verdict"] = None
        result["reaudit_ok"] = None
        result["task_status_ok"] = None
        result["task_status_violations"] = []
        result["premature_completion"] = None
        result["premature_completion_ok"] = None
        result["unindexed_files_warnings"] = []
        result["ledger_ok"] = None
        result["ledger_stale_rows"] = []
        result["gaps_ok"] = not check_gaps(root)
        result["gaps_uncovered_plans"] = check_gaps(root)
        result["plan_changelog_exists"] = (workspace / PLAN_CHANGELOG_NAME).exists()
        result["plan_modified_since_snapshot"] = None

    failures = [k for k, v in result.items()
                if k in ("version_ok", "anchors_ok", "plan_version_ok",
                         "plan_attribution_ok", "reaudit_ok", "task_status_ok",
                         "premature_completion_ok", "ledger_ok", "gaps_ok") and v is False]
    result["check_failures"] = failures
    if json_output:
        print(json.dumps(result, indent=2))
    elif failures:
        for key in failures:
            _log(f"[FAIL] {key}", quiet=quiet)
    # Clean + non-JSON: print nothing (terse gate; use --json for detail).

    return result


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="init_teams.py",
        description="Bootstrap the Green/Amber/Red multi-agent teaming workspace in any repository. See root README install profiles (minimal/standard/full).",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would be created without writing to disk.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing workspace README.md.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Report whether the workspace is already initialized.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output --check results as JSON.",
    )
    parser.add_argument(
        "--init-plan",
        metavar="TITLE",
        help="Create an initial plan.md with the given title.",
    )
    parser.add_argument(
        "--template",
        choices=list(PLAN_TEMPLATES.keys()),
        default="generic",
        help="Plan template to use with --init-plan (default: generic).",
    )
    parser.add_argument(
        "--workspace",
        metavar="PATH",
        default=None,
        help="Workspace directory override (for mounting fireteams in squad sectors).",
    )
    parser.add_argument(
        "--prefix",
        metavar="PREFIX",
        default=None,
        help="Callsign prefix for fireteam roles (e.g. TA, TB, TC). Default none.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress non-essential output.",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Assume yes to prompts (e.g. create AGENTS.md). For scripted installs.",
    )
    parser.add_argument(
        "--side",
        choices=["green", "red"],
        default=None,
        help="Workspace side: green (plan workspace + exchange skeleton) or red "
             "(exchange skeleton only). Omitted: keep existing config, default green.",
    )
    parser.add_argument(
        "--backup",
        action="store_true",
        help="Snapshot runtime dirs + manifest into a root-level tar.gz bundle.",
    )
    parser.add_argument(
        "--restore",
        metavar="BUNDLE",
        help="Restore files from a backup bundle (merge; --force overwrites).",
    )
    parser.add_argument(
        "--uninstall",
        action="store_true",
        help="Archive-first removal: backup bundle, drop runtime, extract directives.",
    )
    parser.add_argument(
        "--skip-backup",
        action="store_true",
        help="With --uninstall: destroy runtime without archiving (explicit data loss).",
    )
    parser.add_argument(
        "--validate-plan",
        metavar="PATH",
        help="Validate Surgical Anchors in a plan file (exit 0 valid, 1 violations).",
    )
    parser.add_argument(
        "--check-reaudit",
        metavar="PATH",
        help="Fail (exit 1) when a plan is ✅ COMPLETED with Verdict: FAIL; "
             "exit 0 otherwise. Header-line parse only.",
    )
    parser.add_argument(
        "--log-edit",
        metavar="MODEL:ACTION",
        help="Log an authorized plan.md edit (e.g. \"green-team: revised Task 2 anchors\") "
             "to plan_changelog.md and re-snapshot the plan hash. Split on the first ':'.",
    )
    parser.add_argument(
        "--check-ledger",
        metavar="PATH",
        nargs="?",
        default=False,
        help="Check plan/ledger consistency (default: workspace plan.md); "
             "exit 1 listing stale defect IDs.",
    )
    parser.add_argument(
        "--check-gaps",
        action="store_true",
        help="Fail when a Verdict: FAIL plan (active or archived) has no gap "
             "row (or no-process-gap note) citing its Plan-ID.",
    )
    parser.add_argument(
        "--brief",
        action="store_true",
        help="With --check-gaps: print at most 5 one-line open gap patterns "
             "for pre-flight reads instead of the full register.",
    )
    parser.add_argument(
        "--team",
        metavar="TEAM",
        default=None,
        help="With --brief: filter gap rows to this team (rows tagged all "
             "always match).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    root = Path.cwd()
    set_workspace_override(args.workspace, args.prefix)

    if args.validate_plan:
        text = _read_text(Path(args.validate_plan))
        if not text:
            print(f"[ERROR] plan file not found: {args.validate_plan}")
            return 1
        violations = validate_anchors(text)
        task_status_violations = check_task_status_consistency(text)
        premature = check_premature_completion(text)
        unindexed_warnings = check_unindexed_files(text)
        header_warnings = validate_plan_header(text)
        all_hard = violations + task_status_violations
        if args.json:
            print(json.dumps({"path": args.validate_plan,
                              "anchors_ok": not violations,
                              "violations": violations,
                              "task_status_ok": not task_status_violations,
                              "task_status_violations": task_status_violations,
                              "premature_completion": premature,
                              "unindexed_files_warnings": unindexed_warnings,
                              "header_warnings": header_warnings}, indent=2))
        else:
            if all_hard:
                print(f"[FAIL] {args.validate_plan}: {len(all_hard)} violation(s):")
                for v in all_hard:
                    print(f"  - {v}")
            else:
                print(f"[OK] {args.validate_plan}: all task rows anchored and consistent.")
            if premature:
                print(f"[WARN] {args.validate_plan}: premature completion (COMPLETED with non-PASS verdict).")
            if unindexed_warnings:
                print(f"[WARN] {args.validate_plan}: {len(unindexed_warnings)} unindexed file warning(s):")
                for w in unindexed_warnings:
                    print(f"  - {w}")
            if header_warnings:
                print(f"[WARN] {args.validate_plan}: {len(header_warnings)} header warning(s):")
                for w in header_warnings:
                    print(f"  - {w}")
        return 1 if all_hard else 0

    if args.check_reaudit:
        text = _read_text(Path(args.check_reaudit))
        if not text:
            print(f"[ERROR] plan file not found: {args.check_reaudit}")
            return 1
        match = _VERDICT_RE.search(text)
        verdict = (match.group(1).strip().strip("`") if match else "—") or "—"
        if args.json:
            print(json.dumps({"path": args.check_reaudit,
                              "reaudit_ok": check_reaudit(text),
                              "verdict": verdict}, indent=2))
        elif check_reaudit(text):
            print(f"[OK] {args.check_reaudit}: no outstanding FAIL verdict (verdict: {verdict}).")
        else:
            print(f"[FAIL] {args.check_reaudit}: ✅ COMPLETED with Verdict: FAIL — re-audit required.")
        return 0 if check_reaudit(text) else 1

    if args.check_ledger is not False:
        plan_src = Path(args.check_ledger) if args.check_ledger \
            else _workspace_dir(root) / PLAN_NAME
        if not plan_src.exists():
            print(f"[ERROR] plan file not found: {plan_src}")
            return 1
        stale = check_ledger(_read_text(plan_src), root)
        if args.json:
            print(json.dumps({"plan": str(plan_src), "ledger_ok": not stale,
                              "ledger_stale_rows": stale}, indent=2))
        elif stale:
            print(f"[FAIL] {plan_src}: {len(stale)} stale ledger row(s): "
                  f"{', '.join(stale)}")
        else:
            print(f"[OK] {plan_src}: plan and ledger agree.")
        return 1 if stale else 0

    if args.brief or args.team:
        if not args.check_gaps:
            print("[ERROR] --brief/--team need --check-gaps")
            return 1
    if args.check_gaps:
        uncovered = check_gaps(root)
        if args.json:
            print(json.dumps({"gaps_ok": not uncovered,
                              "uncovered_fail_plans": uncovered,
                              "brief": gaps_brief(root, args.team)
                              if args.brief else []}, indent=2))
        else:
            if args.brief:
                for line in gaps_brief(root, args.team):
                    print(line)
            if uncovered:
                print(f"[FAIL] {len(uncovered)} FAIL plan(s) without gap row: "
                      f"{', '.join(uncovered)}")
            elif not args.brief:
                print("[OK] every FAIL verdict has gap coverage.")
        return 1 if uncovered else 0

    if args.log_edit:
        plan_path = _workspace_dir(root) / PLAN_NAME
        if not plan_path.exists():
            print(f"[ERROR] no plan to log an edit for: {plan_path}")
            return 1
        model_id, sep, action = args.log_edit.partition(":")
        if not sep or not action.strip():
            print('[ERROR] --log-edit needs "MODEL:ACTION" (e.g. "green-team: revised Task 2 anchors")')
            return 1
        ensure_plan_changelog(root, dry_run=args.dry_run, quiet=args.quiet)
        log_plan_edit(root, model_id.strip(), action.strip(),
                      dry_run=args.dry_run, quiet=args.quiet)
        # An authorized, logged edit becomes the new baseline.
        snapshot_plan_hash(root, dry_run=args.dry_run, quiet=args.quiet)
        return 0

    if args.check:
        result = status_check(root, json_output=args.json, quiet=args.quiet)
        return 1 if result.get("check_failures") else 0

    if args.backup:
        backup_runtime(root, dry_run=args.dry_run, quiet=args.quiet)
        return 0

    if args.restore:
        return restore_bundle(root, args.restore, force=args.force, dry_run=args.dry_run,
                              quiet=args.quiet)

    if args.uninstall:
        return uninstall_protocol(root, skip_backup=args.skip_backup, dry_run=args.dry_run,
                                  quiet=args.quiet)

    _warn_dual_presence(root)
    migrate_legacy_runtime(root, dry_run=args.dry_run, quiet=args.quiet)
    migrate_legacy_redteam(root, dry_run=args.dry_run, quiet=args.quiet)
    # Side resolves AFTER migration so a migrated customized config keeps its stamp.
    side = args.side or _read_config_side(_redteam_dir(root)) or "green"
    if side == "green":
        ensure_dirs(root, dry_run=args.dry_run, quiet=args.quiet)
        ensure_ledger(root, dry_run=args.dry_run, quiet=args.quiet)
        ensure_register(root, dry_run=args.dry_run, quiet=args.quiet)
        ensure_plan_changelog(root, dry_run=args.dry_run, quiet=args.quiet)
        generate_readme(root, force=args.force, dry_run=args.dry_run, quiet=args.quiet)
    else:
        _log("[INFO] Red side: skipping plan workspace (exchange skeleton only).", quiet=args.quiet)
    ensure_gitignore(root, dry_run=args.dry_run, quiet=args.quiet, side=side)
    ensure_redteam(root, side=side, dry_run=args.dry_run, quiet=args.quiet)
    stamp_version(root, dry_run=args.dry_run, quiet=args.quiet)

    agent_files = detect_agent_files(root)
    if agent_files:
        inject_directives(root, agent_files, dry_run=args.dry_run, quiet=args.quiet)
    else:
        _maybe_create_directives(root, dry_run=args.dry_run, quiet=args.quiet, assume_yes=args.yes)

    if args.init_plan:
        generate_plan(root, args.init_plan, args.template, dry_run=args.dry_run, quiet=args.quiet, prefix=args.prefix)

    if not args.quiet and not args.json:
        print(f"\n✅ Traffic-Light team workspace is ready (side: {side}).")
        if side == "green":
            print(f"   Plan file: {_workspace_dir(root) / PLAN_NAME}")
            print("   Next step: run `plan-greenteam <prompt>` or `execute-amberteam`.")
        else:
            print(f"   Exchange: {_redteam_dir(root)} (side: red)")
            print("   Next step: wait for an inbox packet, then run `test-redteam`.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
