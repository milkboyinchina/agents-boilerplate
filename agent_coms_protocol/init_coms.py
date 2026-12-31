#!/usr/bin/env python3
"""
Agent Coms Protocol bootstrap + validator utility.

A zero-dependency Python 3 CLI that installs the Agent Coms / plans
convention (.agents/coms/ + .agents/plans/) into any workspace and
validates threads, immutable messages, and resource locks.

Usage:
    python3 init_coms.py
    python3 init_coms.py --dry-run
    python3 init_coms.py --check [--json]
    python3 init_coms.py --validate <path>
    python3 init_coms.py --backup | --restore <bundle>
    python3 init_coms.py --uninstall [--skip-backup]
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import io
import json
import re
import shutil
import sys
import tarfile
from pathlib import Path

__version__ = "1.1.0"

PROTOCOL_KEY = "agent-coms"
PROTOCOL_DIR = "agent_coms_protocol"
COMS_ROOT = ".agents/coms"
PLANS_ROOT = ".agents/plans"
VERSIONS_PATH = f"{COMS_ROOT}/versions.json"
BACKUP_PREFIX = "protocol-backup"

RUNTIME_DIRS = [
    f"{COMS_ROOT}/active",
    f"{COMS_ROOT}/locks",
    f"{COMS_ROOT}/broadcasts",
    f"{COMS_ROOT}/archive",
    f"{COMS_ROOT}/templates",
    f"{PLANS_ROOT}/archive",
]
GITIGNORE_LINES = [
    f"{COMS_ROOT}/active/",
    f"{COMS_ROOT}/archive/",
    f"{COMS_ROOT}/locks/",
    f"{COMS_ROOT}/broadcasts/",
    f"{VERSIONS_PATH}",
]
STALE_GITIGNORE_LINES = (
    ".agent/protocol/",
    ".protocol/",
)
AGENT_DIRECTIVE_FILES = [
    "AGENTS.md",
    "CLAUDE.md",
    ".cursorrules",
    "GEMINI.md",
]

SPEC_NAME = "AGENT_COMS_PROTOCOL.md"
INSTALLED_SPEC_NAME = "PROTOCOL.md"
TEMPLATE_NAMES = ["THREAD.md", "message.md", "lock.md", "subagent-brief.md"]

ROLES = {
    "planner", "coder", "executor", "tester", "reviewer", "auditor",
    "researcher", "external-auditor", "human",
}
MESSAGE_TYPES = {
    "handoff", "request", "response", "review-req", "review-result",
    "audit-req", "audit-result", "test-report", "blocker", "escalation",
    "claim", "close",
}
MESSAGE_STATUSES = {"action-required", "fyi", "approved", "changes-requested", "blocked", "resolved"}
THREAD_STATUSES = {"open", "blocked", "waiting-human", "closed", "superseded"}
STREAM_MODES = {"single", "multi"}
CHANNELS = {"workspace", "external-web"}
ACCESS_MODES = {"workspace", "pack-only"}

_ROLE_RE = "(?:" + "|".join(re.escape(r) for r in sorted(ROLES, key=len, reverse=True)) + ")"
_TYPE_RE = "(?:" + "|".join(re.escape(t) for t in sorted(MESSAGE_TYPES, key=len, reverse=True)) + ")"
THREAD_FOLDER_RE = re.compile(r"^\d{8}-\d{3}-[a-z0-9][a-z0-9-]*$")
MESSAGE_FILE_RE = re.compile(
    r"^(?P<date>\d{8})-(?P<time>\d{6})-(?P<step>\d{3})Z-"
    rf"(?P<from>{_ROLE_RE})-to-(?P<to>{_ROLE_RE})-"
    rf"(?P<type>{_TYPE_RE})\.md$"
)
UTC_ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{16,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"(?i)\b(?:api[_-]?key|password|secret|token)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{8,}"),
]

DIRECTIVE_CORE = """### 🤝 Agent Coms Protocol (`.agents/coms/` + `.agents/plans/`)

1. **Coordination only in coms**: cross-session work uses `.agents/coms/` threads (fixed roles, immutable UTC messages, single baton-holder, `valid_for` staleness gate, `to_session: new` for independent reviews). Skip coms for trivial 1-turn work.
2. **Plans live in `.agents/plans/`**: named `<slug>-YYYY-MM-DD.md`; archive finished/rejected plans to `.agents/plans/archive/`; never `/tmp` or `~/.opencode`.
3. **Mandatory plan streams section**: every plan has `Task division / execution streams` with `stream_mode: single` (default) or `multi` (declared with disjoint write scope and no shared exclusive resource), lane task assignments, per-lane write scope/locks/evidence/gates.
4. **Fail-closed model declaration**: every subagent stream declares its exact `provider/model` in the plan, brief, thread and message; no default or inheritance; missing/unsupported/mismatched = do not start, escalate to `human`.
5. **Lock shared resources**: acquire `.agents/coms/locks/<resource>.lock.md` before exclusive access; respect TTL/heartbeat; release and record restore state.
6. **Guardrails**: loop breaker at round > 3 or 2 identical failures -> escalate to `human`; no secrets in coms; no fabricated numbers; no inferred `git push` or destructive actions.
7. **External AI channel is pack-only**: external web AI (`external-auditor`) gets only a thread-local, secret-free `pack/` with declared hashes and a human relay; store its reply verbatim as an immutable message in the same thread folder (never duplicate it in the workspace evidence dir); findings are pack-scoped/advisory.
"""
DIRECTIVE_BLOCK = (
    f"\n<!-- protocol-block:{PROTOCOL_KEY} v{__version__} -->\n"
    f"{DIRECTIVE_CORE}"
    f"<!-- /protocol-block:{PROTOCOL_KEY} -->\n"
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _log(message: str, *, quiet: bool = False) -> None:
    if not quiet:
        print(message)


def _read_text(path: Path) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""


def _block_pattern() -> re.Pattern:
    return re.compile(
        rf"<!-- protocol-block:{re.escape(PROTOCOL_KEY)} v(.*?) -->"
        r".*?"
        rf"<!-- /protocol-block:{re.escape(PROTOCOL_KEY)} -->",
        re.DOTALL,
    )


def _has_block(text: str) -> bool:
    stripped = text.strip()
    return (
        DIRECTIVE_BLOCK.strip() in stripped
        or DIRECTIVE_CORE.strip() in stripped
        or _block_pattern().search(text) is not None
    )


def _replace_stale_block(text: str) -> tuple[str, str | None]:
    pattern = _block_pattern()
    match = pattern.search(text)
    if not match:
        return text, None
    if DIRECTIVE_BLOCK.strip() in text.strip():
        return text, None
    return pattern.sub(lambda _: DIRECTIVE_BLOCK.strip(), text, count=1), match.group(1)


def _resolve_protocol_dir(root: Path) -> Path:
    if root.name == PROTOCOL_DIR:
        return root
    for candidate in (root / PROTOCOL_DIR,
                      root / "agents-boilerplate" / PROTOCOL_DIR,
                      Path(__file__).parent):
        if candidate.exists():
            return candidate
    return root / PROTOCOL_DIR


def _versions_path(root: Path) -> Path:
    return root / VERSIONS_PATH


def read_versions(root: Path) -> dict:
    try:
        data = json.loads(_read_text(_versions_path(root)))
    except (json.JSONDecodeError, OSError):
        return {}
    return data if isinstance(data, dict) else {}


def detect_agent_files(root: Path) -> list[str]:
    return [name for name in AGENT_DIRECTIVE_FILES if (root / name).exists()]


# ---------------------------------------------------------------------------
# Frontmatter parsing + validation
# ---------------------------------------------------------------------------

def _strip_comment(value: str) -> str:
    in_single = in_double = False
    for i, ch in enumerate(value):
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double and (i == 0 or value[i - 1] in " \t"):
            return value[:i]
    return value


def _parse_scalar(raw: str):
    value = _strip_comment(raw).strip()
    if value == "":
        return ""
    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
        return value[1:-1]
    low = value.lower()
    if low in ("null", "~"):
        return None
    if low == "true":
        return True
    if low == "false":
        return False
    if value == "[]":
        return []
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(part) for part in inner.split(",")]
    if re.fullmatch(r"-?\d+", value):
        return int(value)
    return value


def parse_frontmatter(text: str) -> tuple[bool, dict, dict]:
    """Parse a minimal YAML frontmatter block. Returns (found, data, lines)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return False, {}, {}
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return False, {}, {}
    data: dict = {}
    line_map: dict = {}
    current_section: str | None = None
    for idx in range(1, end):
        raw = lines[idx]
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        if raw.startswith((" ", "\t")):
            if current_section is not None:
                key, sep, val = raw.strip().partition(":")
                if sep:
                    data[current_section][key.strip()] = _parse_scalar(val)
                    line_map[f"{current_section}.{key.strip()}"] = idx + 1
            continue
        key, sep, val = raw.partition(":")
        if not sep:
            continue
        key = key.strip()
        line_map[key] = idx + 1
        cleaned = _strip_comment(val).strip()
        if cleaned == "":
            data[key] = {}
            current_section = key
        else:
            data[key] = _parse_scalar(val)
            current_section = None
    return True, data, line_map


def _secret_errors(path: Path, text: str, label: str = "coms content") -> list[str]:
    errors = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        for pattern in SECRET_PATTERNS:
            if pattern.search(line):
                errors.append(f"{path}:{lineno}: possible secret in {label}")
                break
    return errors


def _fmt(path: Path, line: int, message: str) -> str:
    return f"{path}:{line}: {message}"


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _is_pack_dir_name(name: str) -> bool:
    return name == "pack" or name.startswith("pack-")


def _in_pack_dir(file_path: Path, root: Path) -> bool:
    try:
        parts = file_path.relative_to(root).parts[:-1]
    except ValueError:
        parts = file_path.parts[:-1]
    return any(_is_pack_dir_name(part) for part in parts)


def _pack_secret_errors(root: Path) -> list[str]:
    """Scan all files inside thread-local pack/ directories for leaked secrets."""
    if not root.exists() or not root.is_dir():
        return []
    pack_dirs = []
    if _is_pack_dir_name(root.name):
        pack_dirs.append(root)
    pack_dirs.extend(p for p in root.rglob("*") if p.is_dir() and _is_pack_dir_name(p.name))
    files: set[Path] = set()
    for directory in pack_dirs:
        for file_path in directory.rglob("*"):
            if file_path.is_file():
                files.add(file_path)
    errors: list[str] = []
    for file_path in sorted(files):
        try:
            text = file_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        errors.extend(_secret_errors(file_path, text, label="coms pack content"))
    return errors


def _check_pack_reference(
    path: Path,
    data: dict,
    line_of,
    errors: list[str],
    *,
    require_manifest: bool = False,
) -> None:
    """Validate thread-local pack_ref/pack_sha256 (+ optional pack_manifest)."""
    pack_ref = data.get("pack_ref")
    pack_sha = data.get("pack_sha256")
    if not isinstance(pack_ref, str) or not pack_ref:
        errors.append(_fmt(path, line_of("pack_ref"), "external-web requires pack_ref (e.g. pack/PACK_ALL.md)"))
        pack_path = None
    else:
        pack_path = path.parent / pack_ref
        if not pack_path.is_file():
            errors.append(_fmt(path, line_of("pack_ref"), f"pack_ref not found relative to thread folder: {pack_ref}"))
    if not isinstance(pack_sha, str) or not SHA256_RE.match(pack_sha):
        errors.append(_fmt(path, line_of("pack_sha256"), "pack_sha256 must be a 64-char lowercase hex sha256"))
    elif pack_path is not None and pack_path.is_file():
        actual = _sha256_file(pack_path)
        if actual != pack_sha:
            errors.append(_fmt(path, line_of("pack_sha256"), f"pack_sha256 does not match {pack_ref} (actual {actual})"))
    pack_manifest = data.get("pack_manifest")
    if require_manifest and not pack_manifest:
        errors.append(_fmt(path, line_of("pack_manifest"), "external-web request requires pack_manifest (e.g. pack/MANIFEST.sha256)"))
    if isinstance(pack_manifest, str) and pack_manifest:
        if not (path.parent / pack_manifest).is_file():
            errors.append(_fmt(path, line_of("pack_manifest"), f"pack_manifest not found relative to thread folder: {pack_manifest}"))


def _validate_message(path: Path, text: str) -> list[str]:
    errors: list[str] = []
    found, data, lines = parse_frontmatter(text)
    if not found:
        return [_fmt(path, 1, "missing YAML frontmatter")]

    def line_of(key: str) -> int:
        return lines.get(key, 1)

    for key in ("id", "thread", "timestamp", "from_role", "from_agent",
                "to_role", "to_session", "type", "status", "valid_for"):
        if key not in data:
            errors.append(_fmt(path, 1, f"missing required field '{key}'"))

    match = MESSAGE_FILE_RE.match(path.name)
    if not match:
        errors.append(_fmt(path, 1, "message filename must match "
                                      "<YYYYMMDD>-<HHMMSS>-<NNN>Z-<from_role>-to-<to_role>-<type>.md"))
    else:
        expected_id = path.name[:-3]
        if data.get("id") != expected_id:
            errors.append(_fmt(path, line_of("id"), f"id '{data.get('id')}' does not match filename stem '{expected_id}'"))
        if data.get("from_role") != match.group("from"):
            errors.append(_fmt(path, line_of("from_role"), "from_role does not match filename"))
        if data.get("to_role") != match.group("to"):
            errors.append(_fmt(path, line_of("to_role"), "to_role does not match filename"))
        if data.get("type") != match.group("type"):
            errors.append(_fmt(path, line_of("type"), "type does not match filename"))

    ts = data.get("timestamp")
    if ts is not None:
        if not isinstance(ts, str) or not UTC_ISO_RE.match(ts):
            errors.append(_fmt(path, line_of("timestamp"), "timestamp must be UTC format YYYY-MM-DDTHH:MM:SSZ"))
        elif match and ts.replace("-", "").replace(":", "").replace("T", "-").replace("Z", "") != f"{match.group('date')}-{match.group('time')}":
            errors.append(_fmt(path, line_of("timestamp"), "timestamp does not match filename date/time"))

    thread = data.get("thread")
    if thread is not None and not (isinstance(thread, str) and THREAD_FOLDER_RE.match(thread)):
        errors.append(_fmt(path, line_of("thread"), "thread must match YYYYMMDD-NNN-slug"))

    from_role = data.get("from_role")
    if from_role is not None and from_role not in ROLES:
        errors.append(_fmt(path, line_of("from_role"), f"invalid from_role '{from_role}' (fixed role vocabulary only)"))
    to_role = data.get("to_role")
    if to_role is not None and to_role not in ROLES:
        errors.append(_fmt(path, line_of("to_role"), f"invalid to_role '{to_role}' (fixed role vocabulary only)"))
    cc_roles = data.get("cc_roles", [])
    if cc_roles:
        if isinstance(cc_roles, str):
            cc_roles = [cc_roles]
        for role in cc_roles:
            if role not in ROLES:
                errors.append(_fmt(path, line_of("cc_roles"), f"invalid cc_roles entry '{role}'"))
            if role == to_role:
                errors.append(_fmt(path, line_of("cc_roles"), "cc_roles must not include the single baton-holder to_role"))

    if data.get("type") is not None and data.get("type") not in MESSAGE_TYPES:
        errors.append(_fmt(path, line_of("type"), f"invalid type '{data.get('type')}'"))
    if data.get("status") is not None and data.get("status") not in MESSAGE_STATUSES:
        errors.append(_fmt(path, line_of("status"), f"invalid status '{data.get('status')}'"))
    if not data.get("from_agent"):
        errors.append(_fmt(path, line_of("from_agent"), "from_agent must identify <harness>/<model>/<session-id>"))
    if not data.get("to_session"):
        errors.append(_fmt(path, line_of("to_session"), "to_session is required (any | new | pinned session id)"))

    valid_for = data.get("valid_for")
    if "valid_for" in data:
        if not isinstance(valid_for, dict):
            errors.append(_fmt(path, line_of("valid_for"), "valid_for must be a mapping with repo/branch/commit/plan_version"))
        else:
            for field in ("repo", "branch", "commit", "plan_version"):
                if field not in valid_for:
                    errors.append(_fmt(path, line_of("valid_for"), f"valid_for missing '{field}'"))

    stream_mode = data.get("stream_mode")
    if "stream_mode" in data and stream_mode not in STREAM_MODES:
        errors.append(_fmt(path, line_of("stream_mode"), f"invalid stream_mode '{stream_mode}' (single | multi)"))
    model = data.get("model")
    if isinstance(model, str) and model.lower() in ("default", "inherit", "auto"):
        errors.append(_fmt(path, line_of("model"), f"model '{model}' is forbidden — declare the exact provider/model (fail closed)"))
    if stream_mode == "multi" and not model:
        errors.append(_fmt(path, line_of("model"), "stream_mode: multi requires an exact declared model (fail closed)"))

    # External-AI channel (§11): defaults to workspace for existing messages.
    channel = data.get("channel") or "workspace"
    access = data.get("access") or "workspace"
    if channel not in CHANNELS:
        errors.append(_fmt(path, line_of("channel"), f"invalid channel '{channel}' (workspace | external-web)"))
    if access not in ACCESS_MODES:
        errors.append(_fmt(path, line_of("access"), f"invalid access '{access}' (workspace | pack-only)"))
    if "verbatim" in data and not isinstance(data.get("verbatim"), bool):
        errors.append(_fmt(path, line_of("verbatim"), "verbatim must be true or false"))
    if access == "pack-only" and channel != "external-web":
        errors.append(_fmt(path, line_of("access"), "access: pack-only requires channel: external-web"))
    if from_role == "external-auditor" and channel != "external-web":
        errors.append(_fmt(path, line_of("channel"), "from_role: external-auditor requires channel: external-web"))
    if to_role == "external-auditor" and channel != "external-web":
        errors.append(_fmt(path, line_of("channel"), "to_role: external-auditor requires channel: external-web"))
    if channel == "external-web":
        if access != "pack-only":
            errors.append(_fmt(path, line_of("access"), "channel: external-web requires access: pack-only"))
        if not data.get("external_service"):
            errors.append(_fmt(path, line_of("external_service"), "channel: external-web requires external_service"))
        is_reply = from_role == "external-auditor"
        _check_pack_reference(path, data, line_of, errors, require_manifest=not is_reply)
        from_agent = data.get("from_agent")
        if is_reply:
            if not (isinstance(from_agent, str) and from_agent.startswith("external/")):
                errors.append(_fmt(path, line_of("from_agent"), "external-auditor from_agent must be external/<service>/<model>"))
            if data.get("verbatim") is not True:
                errors.append(_fmt(path, line_of("verbatim"), "external-auditor reply must set verbatim: true"))
            if data.get("relayed_by") != "human":
                errors.append(_fmt(path, line_of("relayed_by"), "external-auditor reply must set relayed_by: human"))
            if not data.get("model_reported"):
                errors.append(_fmt(path, line_of("model_reported"), "external-auditor reply must record model_reported (or 'unknown')"))
            for ts_key in ("relay_timestamp", "external_timestamp"):
                ts_val = data.get(ts_key)
                if not isinstance(ts_val, str) or not UTC_ISO_RE.match(ts_val):
                    errors.append(_fmt(path, line_of(ts_key), f"{ts_key} must be UTC format YYYY-MM-DDTHH:MM:SSZ"))
        else:
            if not model:
                errors.append(_fmt(path, line_of("model"), "external-web request requires a declared model (no guessing)"))
            if to_role == "external-auditor" and data.get("to_session") != "new":
                errors.append(_fmt(path, line_of("to_session"), "external-auditor request requires to_session: new"))

    errors.extend(_secret_errors(path, text))
    return errors


def _validate_thread(path: Path, text: str) -> list[str]:
    errors: list[str] = []
    found, data, lines = parse_frontmatter(text)
    if not found:
        return [_fmt(path, 1, "missing YAML frontmatter")]

    def line_of(key: str) -> int:
        return lines.get(key, 1)

    folder = path.parent.name
    if not THREAD_FOLDER_RE.match(folder):
        errors.append(_fmt(path, 1, f"thread folder '{folder}' must match YYYYMMDD-NNN-slug"))

    for key in ("thread_id", "status", "next_actor", "claimed_by", "claimed_at",
                "plan_ref", "repo_ref", "round", "updated_at", "stream_mode"):
        if key not in data:
            errors.append(_fmt(path, 1, f"missing required field '{key}'"))

    if "thread_id" in data and data.get("thread_id") != folder:
        errors.append(_fmt(path, line_of("thread_id"), f"thread_id '{data.get('thread_id')}' does not match folder '{folder}'"))
    if "status" in data and data.get("status") not in THREAD_STATUSES:
        errors.append(_fmt(path, line_of("status"), f"invalid thread status '{data.get('status')}'"))
    next_actor = data.get("next_actor")
    if "next_actor" in data and next_actor != "none" and next_actor not in ROLES:
        errors.append(_fmt(path, line_of("next_actor"), f"invalid next_actor '{next_actor}'"))
    stream_mode = data.get("stream_mode")
    if "stream_mode" in data and stream_mode not in STREAM_MODES:
        errors.append(_fmt(path, line_of("stream_mode"), f"invalid stream_mode '{stream_mode}' (single | multi)"))
    round_val = data.get("round")
    if "round" in data:
        if not isinstance(round_val, int) or round_val < 0:
            errors.append(_fmt(path, line_of("round"), "round must be a non-negative integer"))
        elif round_val > 3:
            errors.append(_fmt(path, line_of("round"), "round > 3 — loop breaker requires escalation to human"))
    updated_at = data.get("updated_at")
    if updated_at is not None and (not isinstance(updated_at, str) or not UTC_ISO_RE.match(updated_at)):
        errors.append(_fmt(path, line_of("updated_at"), "updated_at must be UTC format YYYY-MM-DDTHH:MM:SSZ"))
    model = data.get("model")
    if isinstance(model, str) and model.lower() in ("default", "inherit", "auto"):
        errors.append(_fmt(path, line_of("model"), f"model '{model}' is forbidden — declare the exact provider/model (fail closed)"))
    if stream_mode == "multi" and not model:
        errors.append(_fmt(path, line_of("model"), "stream_mode: multi requires an exact declared model (fail closed)"))
    channel = data.get("channel") or "workspace"
    if channel not in CHANNELS:
        errors.append(_fmt(path, line_of("channel"), f"invalid channel '{channel}' (workspace | external-web)"))
    elif channel == "external-web":
        if not data.get("external_service"):
            errors.append(_fmt(path, line_of("external_service"), "channel: external-web requires external_service"))
        _check_pack_reference(path, data, line_of, errors)

    errors.extend(_secret_errors(path, text))
    return errors


def _validate_lock(path: Path, text: str) -> list[str]:
    errors: list[str] = []
    found, data, lines = parse_frontmatter(text)
    if not found:
        return [_fmt(path, 1, "missing YAML frontmatter")]

    def line_of(key: str) -> int:
        return lines.get(key, 1)

    expected_resource = path.name[:-len(".lock.md")]
    for key in ("resource", "owner_role", "owner_agent", "thread", "acquired_at", "ttl_minutes", "expires_at"):
        if key not in data:
            errors.append(_fmt(path, 1, f"missing required field '{key}'"))
    if "resource" in data and data.get("resource") != expected_resource:
        errors.append(_fmt(path, line_of("resource"), f"resource '{data.get('resource')}' does not match filename '{expected_resource}.lock.md'"))
    if "owner_role" in data and data.get("owner_role") not in ROLES:
        errors.append(_fmt(path, line_of("owner_role"), f"invalid owner_role '{data.get('owner_role')}'"))
    thread = data.get("thread")
    if thread is not None and not (isinstance(thread, str) and THREAD_FOLDER_RE.match(thread)):
        errors.append(_fmt(path, line_of("thread"), "thread must match YYYYMMDD-NNN-slug"))
    acquired = data.get("acquired_at")
    expires = data.get("expires_at")
    acquired_dt = expires_dt = None
    if acquired is not None:
        if not isinstance(acquired, str) or not UTC_ISO_RE.match(acquired):
            errors.append(_fmt(path, line_of("acquired_at"), "acquired_at must be UTC format YYYY-MM-DDTHH:MM:SSZ"))
        else:
            acquired_dt = acquired
    if expires is not None:
        if not isinstance(expires, str) or not UTC_ISO_RE.match(expires):
            errors.append(_fmt(path, line_of("expires_at"), "expires_at must be UTC format YYYY-MM-DDTHH:MM:SSZ"))
        else:
            expires_dt = expires
    if acquired_dt and expires_dt and expires_dt <= acquired_dt:
        errors.append(_fmt(path, line_of("expires_at"), "expires_at must be after acquired_at"))
    if "ttl_minutes" in data and (not isinstance(data.get("ttl_minutes"), int) or data.get("ttl_minutes") <= 0):
        errors.append(_fmt(path, line_of("ttl_minutes"), "ttl_minutes must be a positive integer"))

    errors.extend(_secret_errors(path, text))
    return errors


def _is_message_file(path: Path, text: str) -> bool:
    if MESSAGE_FILE_RE.match(path.name):
        return True
    found, data, _ = parse_frontmatter(text)
    return found and "from_role" in data


def validate_path(path: Path) -> tuple[bool, list[str]]:
    """Validate a coms root, a thread folder, a lock file, or a single md file."""
    errors: list[str] = []
    if not path.exists():
        return False, [f"{path}: path not found"]
    if path.is_file():
        text = _read_text(path)
        if path.name == "THREAD.md":
            errors.extend(_validate_thread(path, text))
        elif path.name.endswith(".lock.md"):
            errors.extend(_validate_lock(path, text))
        else:
            errors.extend(_validate_message(path, text))
        return (len(errors) == 0), errors

    errors.extend(_pack_secret_errors(path))
    for file_path in sorted(path.rglob("*.md")):
        if not file_path.is_file():
            continue
        if "templates" in file_path.parts:
            continue
        if _in_pack_dir(file_path, path):
            continue
        if file_path.name in ("PROTOCOL.md", "README.md", "AGENT_COMS_PROTOCOL.md"):
            continue
        if file_path.name == "THREAD.md":
            errors.extend(_validate_thread(file_path, _read_text(file_path)))
        elif file_path.name.endswith(".lock.md"):
            errors.extend(_validate_lock(file_path, _read_text(file_path)))
        else:
            text = _read_text(file_path)
            if _is_message_file(file_path, text):
                errors.extend(_validate_message(file_path, text))
            elif file_path.parent.name.startswith("20") or file_path.parent == path:
                errors.append(_fmt(file_path, 1, "unexpected markdown file in coms tree (expected THREAD.md, message, or *.lock.md)"))
    return (len(errors) == 0), errors


# ---------------------------------------------------------------------------
# Install / migration / gitignore / directives
# ---------------------------------------------------------------------------

def ensure_gitignore(root: Path, *, dry_run: bool, quiet: bool) -> bool:
    gitignore = root / ".gitignore"
    lines = _read_text(gitignore).splitlines()
    kept = [ln for ln in lines if ln not in STALE_GITIGNORE_LINES]
    pruned = [ln for ln in lines if ln in STALE_GITIGNORE_LINES]
    missing = [ln for ln in GITIGNORE_LINES if ln not in kept]
    if not missing and not pruned:
        _log("[OK] .gitignore already covers agent coms runtime", quiet=quiet)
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
        _log(f"[PRUNE] stale {ln!r}", quiet=quiet)
    _log(f"[UPDATE] {gitignore}", quiet=quiet)
    return True


def create_dirs(root: Path, *, dry_run: bool, quiet: bool) -> bool:
    changed = False
    for rel in RUNTIME_DIRS:
        target = root / rel
        if target.exists():
            continue
        changed = True
        if dry_run:
            _log(f"[DRY-RUN] Would create directory: {target}", quiet=quiet)
        else:
            target.mkdir(parents=True, exist_ok=True)
            _log(f"[CREATE] {target}", quiet=quiet)
    return changed


def _copy_asset(src: Path, dest: Path, *, dry_run: bool, force: bool, quiet: bool) -> bool:
    if not src.exists():
        _log(f"[WARN] source asset missing: {src}", quiet=quiet)
        return False
    src_text = _read_text(src)
    if dest.exists():
        dest_text = _read_text(dest)
        if dest_text == src_text:
            _log(f"[OK] {dest} up to date", quiet=quiet)
            return False
        if not force:
            _log(f"[SKIP] {dest} differs from boilerplate source (use --force to refresh)", quiet=quiet)
            return False
        if dry_run:
            _log(f"[DRY-RUN] Would update {dest}", quiet=quiet)
            return True
        dest.write_text(src_text, encoding="utf-8")
        _log(f"[UPDATE] {dest}", quiet=quiet)
        return True
    if dry_run:
        _log(f"[DRY-RUN] Would copy {src.name} -> {dest}", quiet=quiet)
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(src_text, encoding="utf-8")
    _log(f"[COPY] {dest}", quiet=quiet)
    return True


def copy_protocol_assets(root: Path, proto_dir: Path, *, dry_run: bool, force: bool, quiet: bool) -> bool:
    changed = False
    changed |= _copy_asset(proto_dir / SPEC_NAME, root / COMS_ROOT / INSTALLED_SPEC_NAME,
                           dry_run=dry_run, force=force, quiet=quiet)
    for name in TEMPLATE_NAMES:
        changed |= _copy_asset(proto_dir / "templates" / name, root / COMS_ROOT / "templates" / name,
                               dry_run=dry_run, force=force, quiet=quiet)
    return changed


def inject_directives(root: Path, agent_files: list[str], *, dry_run: bool, quiet: bool, force: bool = False) -> list[str]:
    changed: list[str] = []
    for name in agent_files:
        path = root / name
        existing = _read_text(path)
        if DIRECTIVE_BLOCK.strip() in existing.strip() and not force:
            _log(f"[SKIP] {name} already contains Agent Coms directives", quiet=quiet)
            continue
        replaced, old_version = _replace_stale_block(existing)
        if old_version is not None and not force:
            if dry_run:
                _log(f"[DRY-RUN] Would replace stale v{old_version} directives in {name}", quiet=quiet)
            else:
                path.write_text(replaced.rstrip("\n") + "\n", encoding="utf-8")
                _log(f"[UPDATE] {name} (replaced stale v{old_version} directives)", quiet=quiet)
            changed.append(name)
            continue
        if DIRECTIVE_CORE.strip() in existing.strip() and not force:
            _log(f"[SKIP] {name} already contains Agent Coms directives (manual paste)", quiet=quiet)
            continue
        if dry_run:
            _log(f"[DRY-RUN] Would append directives to {name}", quiet=quiet)
            changed.append(name)
            continue
        new_content = existing.rstrip("\n") + "\n\n" + DIRECTIVE_BLOCK
        path.write_text(new_content, encoding="utf-8")
        _log(f"[UPDATE] {name}", quiet=quiet)
        changed.append(name)
    return changed


def remove_directives(root: Path, *, dry_run: bool, quiet: bool) -> list[str]:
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


def stamp_version(root: Path, *, dry_run: bool, quiet: bool) -> None:
    if dry_run:
        _log(f"[DRY-RUN] Would stamp {PROTOCOL_KEY}={__version__} in {_versions_path(root)}", quiet=quiet)
        return
    _versions_path(root).parent.mkdir(parents=True, exist_ok=True)
    versions = read_versions(root)
    if versions.get(PROTOCOL_KEY) == __version__:
        _log(f"[OK] version already stamped ({PROTOCOL_KEY}={__version__})", quiet=quiet)
        return
    versions[PROTOCOL_KEY] = __version__
    _versions_path(root).write_text(json.dumps(versions, indent=2) + "\n", encoding="utf-8")
    _log(f"[STAMP] {PROTOCOL_KEY}={__version__} in {_versions_path(root)}", quiet=quiet)


# ---------------------------------------------------------------------------
# Backup / restore / uninstall
# ---------------------------------------------------------------------------

def _backup_name() -> str:
    return f"{BACKUP_PREFIX}-{PROTOCOL_KEY}-{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.tar.gz"


def _runtime_dirs(root: Path) -> list[Path]:
    return [root / COMS_ROOT, root / PLANS_ROOT]


def backup_runtime(root: Path, *, dry_run: bool, quiet: bool) -> Path | None:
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
        "gitignore_had_protocol_lines": [ln for ln in GITIGNORE_LINES if ln in gi_lines],
    }
    target = root / _backup_name()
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
    try:
        tar.extract(member, path=path, filter="data")
    except TypeError:  # Python < 3.12 without backport
        tar.extract(member, path=path)


def restore_bundle(root: Path, bundle: str, *, force: bool, dry_run: bool, quiet: bool) -> int:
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
    _log(f"[RESTORE] {path}: {restored} restored, {overwritten} overwritten, {kept} kept.", quiet=quiet)
    ensure_gitignore(root, dry_run=False, quiet=quiet)
    for name in detect_agent_files(root):
        inject_directives(root, [name], dry_run=False, quiet=quiet)
    stamp_version(root, dry_run=False, quiet=quiet)
    return 0


def uninstall_protocol(root: Path, *, skip_backup: bool, dry_run: bool, quiet: bool) -> int:
    installed = (
        any(d.exists() for d in _runtime_dirs(root))
        or bool(remove_directives(root, dry_run=True, quiet=True))
        or PROTOCOL_KEY in read_versions(root)
    )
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
        agents_root = root / ".agents"
        if agents_root.exists() and not any(agents_root.iterdir()):
            agents_root.rmdir()
            _log(f"[REMOVE] empty {agents_root}", quiet=quiet)
        gi = root / ".gitignore"
        if gi.exists():
            lines = _read_text(gi).splitlines()
            remaining = [ln for ln in lines if ln not in GITIGNORE_LINES]
            if remaining != lines:
                if "".join(remaining).strip():
                    gi.write_text("\n".join(remaining).rstrip("\n") + "\n", encoding="utf-8")
                else:
                    gi.unlink()
                    _log(f"[REMOVE] {gi} (only held agent coms runtime lines)", quiet=quiet)
                _log("[PRUNE] agent coms gitignore lines", quiet=quiet)
    if bundle is not None and not dry_run:
        _log(f"[ARCHIVE] runtime preserved in {bundle} — delete it to complete the uninstall.", quiet=quiet)
    return 0


# ---------------------------------------------------------------------------
# Status check
# ---------------------------------------------------------------------------

def status_check(root: Path, *, json_output: bool, quiet: bool) -> dict:
    proto = _resolve_protocol_dir(root)
    agent_files = detect_agent_files(root)
    versions = read_versions(root)
    missing_dirs = [rel for rel in RUNTIME_DIRS if not (root / rel).exists()]
    templates_missing = [name for name in TEMPLATE_NAMES
                         if not (root / COMS_ROOT / "templates" / name).exists()]
    gi_lines = _read_text(root / ".gitignore").splitlines() if (root / ".gitignore").exists() else []
    gitignore_missing = [ln for ln in GITIGNORE_LINES if ln not in gi_lines]
    result = {
        "protocol_dir": str(proto),
        "protocol_exists": proto.exists(),
        "spec_exists": (proto / SPEC_NAME).exists(),
        "skill_exists": (proto / "SKILL.md").exists(),
        "coms_dir": str(root / COMS_ROOT),
        "plans_dir": str(root / PLANS_ROOT),
        "runtime_ok": not missing_dirs and not templates_missing,
        "missing_dirs": missing_dirs,
        "spec_installed": (root / COMS_ROOT / INSTALLED_SPEC_NAME).exists(),
        "templates_missing": templates_missing,
        "code_version": __version__,
        "installed_version": versions.get(PROTOCOL_KEY),
        "version_ok": versions.get(PROTOCOL_KEY) == __version__,
        "gitignore_ok": not gitignore_missing,
        "gitignore_missing": gitignore_missing,
        "directives_ok": any(_has_block(_read_text(root / f)) for f in agent_files),
        "agent_files": agent_files,
    }
    if json_output:
        print(json.dumps(result, indent=2))
    else:
        _log("\n--- Agent Coms Protocol Status ---", quiet=quiet)
        for key, value in result.items():
            _log(f"  {key}: {value}", quiet=quiet)
        _log("----------------------------------\n", quiet=quiet)
    return result


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="init_coms.py",
        description="Bootstrap the Agent Coms Protocol (.agents/coms/ + .agents/plans/) and validate threads/messages/locks.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without writing to disk.")
    parser.add_argument("--force", action="store_true", help="Refresh copied spec/templates and rewrite directives if present.")
    parser.add_argument("--check", action="store_true", help="Report whether the workspace is already initialized.")
    parser.add_argument("--json", action="store_true", help="Output --check results as JSON.")
    parser.add_argument("--quiet", action="store_true", help="Suppress non-essential output.")
    parser.add_argument("--yes", action="store_true", help="Assume yes to prompts (e.g. create AGENTS.md).")
    parser.add_argument("--validate", metavar="PATH", help="Validate a coms root, thread folder, lock, or message file.")
    parser.add_argument("--backup", action="store_true", help="Snapshot runtime + manifest into a root-level tar.gz bundle.")
    parser.add_argument("--restore", metavar="BUNDLE", help="Restore files from a backup bundle (merge; --force overwrites).")
    parser.add_argument("--uninstall", action="store_true", help="Archive-first removal: backup bundle, drop runtime, extract directives.")
    parser.add_argument("--skip-backup", action="store_true", help="With --uninstall: destroy runtime without archiving (explicit data loss).")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    root = Path.cwd()

    if args.validate:
        ok, errors = validate_path(Path(args.validate))
        if ok:
            if not args.quiet:
                print(f"✅ {args.validate}: agent_coms_protocol compliant.")
            return 0
        print(f"❌ {args.validate}: {len(errors)} violation(s):")
        for err in errors:
            print(f"  - {err}")
        return 1

    if args.check:
        status_check(root, json_output=args.json, quiet=args.quiet)
        return 0

    if args.backup:
        backup_runtime(root, dry_run=args.dry_run, quiet=args.quiet)
        return 0

    if args.restore:
        return restore_bundle(root, args.restore, force=args.force, dry_run=args.dry_run, quiet=args.quiet)

    if args.uninstall:
        return uninstall_protocol(root, skip_backup=args.skip_backup, dry_run=args.dry_run, quiet=args.quiet)

    proto = _resolve_protocol_dir(root)
    create_dirs(root, dry_run=args.dry_run, quiet=args.quiet)
    copy_protocol_assets(root, proto, dry_run=args.dry_run, force=args.force, quiet=args.quiet)
    stamp_version(root, dry_run=args.dry_run, quiet=args.quiet)
    ensure_gitignore(root, dry_run=args.dry_run, quiet=args.quiet)

    agent_files = detect_agent_files(root)
    if agent_files:
        inject_directives(root, agent_files, dry_run=args.dry_run, quiet=args.quiet, force=args.force)
    else:
        target = root / "AGENTS.md"
        answer = "a" if args.yes else "b"
        if not args.yes and sys.stdin.isatty() and not args.quiet:
            try:
                print("No directive file found (AGENTS.md/CLAUDE.md/.cursorrules/GEMINI.md). "
                      "Create AGENTS.md with the protocol block? (a/yes b/no) [a]: ")
                answer = input().strip().lower() or "a"
            except EOFError:
                answer = "b"
        if answer in ("a", "yes", "y"):
            if args.dry_run:
                _log(f"[DRY-RUN] Would create {target} with the protocol block", quiet=args.quiet)
            else:
                target.write_text("# AGENTS.md\n\n" + DIRECTIVE_BLOCK, encoding="utf-8")
                _log(f"[CREATE] {target} (protocol block installed)", quiet=args.quiet)
        else:
            _log("[INFO] Skipped AGENTS.md creation — copy the block manually when ready.", quiet=args.quiet)

    if not args.quiet:
        print("\n✅ Agent Coms Protocol workspace is ready.")
        print(f"   Spec: {root / COMS_ROOT / INSTALLED_SPEC_NAME}")
        print("   Next step: put plans in .agents/plans/ and open a thread in .agents/coms/active/ when work crosses sessions.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
