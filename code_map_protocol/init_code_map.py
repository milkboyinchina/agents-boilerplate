#!/usr/bin/env python3
"""
Code Map Protocol bootstrap + validator utility.

A zero-dependency Python 3 CLI that installs the code-map convention
(.agents/code-map/) into any workspace and validates CODEBASE_MAP.md
and PROGRESS.md.

Usage:
    python3 init_code_map.py
    python3 init_code_map.py --dry-run
    python3 init_code_map.py --check [--json]
    python3 init_code_map.py --validate <path>
    python3 init_code_map.py --backup | --restore <bundle>
    python3 init_code_map.py --uninstall [--skip-backup]
"""

from __future__ import annotations

import argparse
import datetime
import io
import json
import re
import shutil
import sys
import tarfile
from pathlib import Path

__version__ = "1.0.0"

PROTOCOL_KEY = "code-map"
PROTOCOL_DIR = "code_map_protocol"
MAP_ROOT = ".agents/code-map"
VERSIONS_PATH = f"{MAP_ROOT}/versions.json"
BACKUP_PREFIX = "protocol-backup"

RUNTIME_DIRS = [
    MAP_ROOT,
    f"{MAP_ROOT}/templates",
]
GITIGNORE_LINES = [
    f"{VERSIONS_PATH}",
]
STALE_GITIGNORE_LINES: tuple[str, ...] = ()
AGENT_DIRECTIVE_FILES = [
    "AGENTS.md",
    "CLAUDE.md",
    ".cursorrules",
    "GEMINI.md",
]

SPEC_NAME = "CODE_MAP_PROTOCOL.md"
INSTALLED_SPEC_NAME = "PROTOCOL.md"
TEMPLATE_NAMES = ["CODEBASE_MAP.md", "PROGRESS.md"]
MAP_FILE = "CODEBASE_MAP.md"
LEDGER_FILE = "PROGRESS.md"

LEDGER_STATES = {"mapped", "planned", "implemented", "verified"}
LEDGER_COLUMNS = ["area", "state", "evidence", "notes"]

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{16,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"(?i)\b(?:api[_-]?key|password|secret|token)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{8,}"),
]

DIRECTIVE_CORE = """### 🗺️ Code Map Protocol (`.agents/code-map/`)

1. **Map lives in `.agents/code-map/`**: `CODEBASE_MAP.md` is a read-only snapshot of the code as it exists today (valid ISO `Generated`, `Repository`, `Baseline commit`, toolchain, verification); never a spec or plan.
2. **14 required sections**: project/constraints, size at a glance, top-level folder map, file-by-file map, dependency graph, runtime data flow, concurrency & lock ownership, resource & memory bounds, build & platform matrix, test map, deployment & operations map, where to change what, code health snapshot, keeping this document current.
3. **Anchors and measured numbers only**: cite `path:line` / `path:line-range`; every count comes from a recorded command; never fabricate numbers or write secrets.
4. **Progress ledger**: `.agents/code-map/PROGRESS.md` table `Area | State | Evidence | Notes`; states fixed to `mapped → planned → implemented → verified`; evidence non-empty; planner/main session approves promotion.
5. **Refresh + validate**: update the map on package/file/build/cap/dependency/test/deploy changes; run `init_code_map.py --validate .agents/code-map`.
"""
DIRECTIVE_BLOCK = (
    f"\n<!-- protocol-block:{PROTOCOL_KEY} v{__version__} -->\n"
    f"{DIRECTIVE_CORE}"
    f"<!-- /protocol-block:{PROTOCOL_KEY} -->\n"
)

# Section # -> (canonical label, accepted heading keyword patterns)
MAP_SECTIONS = {
    1: ("What the project is", (r"project", r"overview", r"what")),
    2: ("Size at a glance", (r"size", r"metric", r"glance")),
    3: ("Top-level folder map", (r"folder", r"directory", r"tree")),
    4: ("File-by-file map", (r"file",)),
    5: ("Dependency graph", (r"dependen",)),
    6: ("Runtime data flow", (r"data flow", r"runtime", r"flow")),
    7: ("Concurrency & lock ownership", (r"concurren", r"lock", r"ownership")),
    8: ("Resource & memory bounds", (r"memory", r"bound", r"resource")),
    9: ("Build & platform matrix", (r"build", r"platform", r"matrix")),
    10: ("Test map", (r"test",)),
    11: ("Deployment & operations map", (r"deploy", r"operat", r"ops")),
    12: ("Where to change what", (r"where to change", r"change")),
    13: ("Code health snapshot", (r"health", r"risk", r"snapshot")),
    14: ("Keeping this document current", (r"current", r"maintain", r"keeping")),
}

META_KEYS = (
    "Generated",
    "Repository",
    "Baseline commit",
    "Toolchain used for measurements",
    "Verification at time of writing",
)
META_RE = re.compile(
    r"^\*\*(?P<key>Generated|Repository|Baseline commit|"
    r"Toolchain used for measurements|Verification at time of writing)"
    r"(?::\*\*|\*\*:)\s*(?P<val>.+?)\s*$"
)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
BASELINE_RE = re.compile(r"^(?:[0-9a-fA-F]{7,40}|uncommitted)$")
PLACEHOLDER_RE = re.compile(r"<[^>\n]+>")
HEADING_RE = re.compile(r"^##\s+(\d+)\.\s+(.+?)\s*$")
SEPARATOR_CELL_RE = re.compile(r"^:?-{3,}:?$")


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


def _fmt(path: Path, line: int, message: str) -> str:
    return f"{path}:{line}: {message}"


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
# Validation
# ---------------------------------------------------------------------------

def _is_placeholder(value: str) -> bool:
    v = value.strip().strip("`").strip()
    if not v:
        return True
    if v.lower() in {"tbd", "todo", "n/a", "none", "pending", "?", "-", "—"}:
        return True
    return PLACEHOLDER_RE.search(v) is not None


def _secret_errors(path: Path, text: str) -> list[str]:
    errors = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        for pattern in SECRET_PATTERNS:
            if pattern.search(line):
                errors.append(_fmt(path, lineno, "possible secret in code-map content"))
                break
    return errors


def _validate_map(path: Path, text: str) -> list[str]:
    errors: list[str] = []
    lines = text.splitlines()

    title_line = None
    for idx, line in enumerate(lines, start=1):
        if line.strip():
            title_line = idx
            if not line.lstrip().startswith("# "):
                errors.append(_fmt(path, idx, "map must start with a '# <title>' heading"))
            break
    if title_line is None:
        return [_fmt(path, 1, "map is empty")]

    meta: dict[str, tuple[int, str]] = {}
    for idx, line in enumerate(lines, start=1):
        match = META_RE.match(line.strip())
        if match:
            meta[match.group("key")] = (idx, match.group("val").strip())

    for key in META_KEYS:
        if key not in meta:
            errors.append(_fmt(path, 1, f"missing required metadata line '**{key}:**'"))
            continue
        lineno, value = meta[key]
        if _is_placeholder(value):
            errors.append(_fmt(path, lineno, f"metadata '{key}' must not be a placeholder"))
            continue
        if key == "Generated":
            date_val = value.strip().strip("`").strip()
            valid = bool(DATE_RE.match(date_val))
            if valid:
                try:
                    datetime.date.fromisoformat(date_val)
                except ValueError:
                    valid = False
            if not valid:
                errors.append(_fmt(path, lineno, f"Generated must be a valid ISO date YYYY-MM-DD, got '{value}'"))
        elif key == "Baseline commit":
            backtick = re.search(r"`([^`]+)`", value)
            token = backtick.group(1).strip() if backtick else value.split()[0].strip()
            if not BASELINE_RE.match(token):
                errors.append(_fmt(path, lineno, "Baseline commit must be 7-40 hex chars or 'uncommitted' (first backticked token)"))

    headings: list[tuple[int, int, str, int]] = []
    for idx, line in enumerate(lines, start=1):
        match = HEADING_RE.match(line.strip())
        if match:
            headings.append((int(match.group(1)), idx, match.group(2).strip(), idx))

    seen: dict[int, tuple[int, str]] = {}
    last_num = 0
    for num, lineno, title, _ in headings:
        if num in seen:
            errors.append(_fmt(path, lineno, f"duplicate map section {num}"))
            continue
        seen[num] = (lineno, title)
        if num < last_num:
            errors.append(_fmt(path, lineno, f"map section {num} is out of order (must be 1..14 ascending)"))
        last_num = max(last_num, num)
        if num in MAP_SECTIONS:
            canonical, patterns = MAP_SECTIONS[num]
            if not any(re.search(pat, title, re.IGNORECASE) for pat in patterns):
                errors.append(_fmt(path, lineno, f"section {num} heading '{title}' does not look like '{canonical}'"))
        elif 1 <= num <= 14:
            pass
        else:
            errors.append(_fmt(path, lineno, f"unexpected map section number {num} (required sections are 1..14)"))

    for num in range(1, 15):
        if num not in seen:
            canonical = MAP_SECTIONS[num][0]
            errors.append(_fmt(path, 1, f"missing required section {num}: '{canonical}'"))
        else:
            lineno, _ = seen[num]
            # check section has non-blank content before next ## heading
            end = len(lines)
            for later in range(lineno, len(lines)):
                if lines[later].startswith("## "):
                    end = later
                    break
            body = [ln for ln in lines[lineno:end] if ln.strip() and ln.strip() != "---"]
            if not body:
                errors.append(_fmt(path, lineno, f"section {num} is empty"))

    errors.extend(_secret_errors(path, text))
    return errors


def _split_table_row(line: str) -> list[str] | None:
    s = line.strip()
    if not s.startswith("|") or not s.endswith("|"):
        return None
    return [cell.strip() for cell in s[1:-1].split("|")]


def _validate_ledger(path: Path, text: str) -> list[str]:
    errors: list[str] = []
    lines = text.splitlines()

    header_idx = None
    for idx, line in enumerate(lines):
        cells = _split_table_row(line)
        if cells and [c.strip("`").strip().lower() for c in cells] == LEDGER_COLUMNS:
            header_idx = idx
            break
    if header_idx is None:
        return [_fmt(path, 1, "ledger missing required table header '| Area | State | Evidence | Notes |'")]

    header_lineno = header_idx + 1
    sep_idx = None
    for idx in range(header_idx + 1, len(lines)):
        if not lines[idx].strip():
            continue
        sep_idx = idx
        break
    if sep_idx is None:
        errors.append(_fmt(path, header_lineno, "ledger missing table separator row"))
        return errors
    sep_cells = _split_table_row(lines[sep_idx])
    if not sep_cells or len(sep_cells) != 4 or not all(SEPARATOR_CELL_RE.match(c) for c in sep_cells):
        errors.append(_fmt(path, sep_idx + 1, "ledger missing valid table separator row (| --- | --- | --- | --- |)"))
        return errors

    rows = 0
    for idx in range(sep_idx + 1, len(lines)):
        raw = lines[idx]
        cells = _split_table_row(raw)
        if cells is None:
            if raw.strip():
                break
            continue
        lineno = idx + 1
        if len(cells) != 4:
            errors.append(_fmt(path, lineno, f"ledger row must have 4 columns (Area | State | Evidence | Notes), found {len(cells)}"))
            continue
        rows += 1
        area, state, evidence, _notes = cells
        area = area.strip("`").strip()
        state = state.strip("`").strip()
        evidence = evidence.strip()
        if not area or _is_placeholder(area):
            errors.append(_fmt(path, lineno, "ledger area must be non-empty"))
        if state not in LEDGER_STATES:
            errors.append(_fmt(path, lineno, f"invalid ledger state '{state}' (allowed: mapped | planned | implemented | verified)"))
        if _is_placeholder(evidence):
            errors.append(_fmt(path, lineno, "ledger evidence must be non-empty (anchor, plan path, commit SHA, or report path)"))
    if rows == 0 and not errors:
        errors.append(_fmt(path, header_lineno, "ledger has no area rows"))

    errors.extend(_secret_errors(path, text))
    return errors


def validate_path(path: Path) -> tuple[bool, list[str]]:
    """Validate a code-map dir, CODEBASE_MAP.md, or PROGRESS.md."""
    errors: list[str] = []
    if not path.exists():
        return False, [f"{path}: path not found"]
    if path.is_file():
        if path.name == MAP_FILE:
            return (lambda e: (len(e) == 0, e))(_validate_map(path, _read_text(path)))
        if path.name == LEDGER_FILE:
            return (lambda e: (len(e) == 0, e))(_validate_ledger(path, _read_text(path)))
        return False, [f"{path}:1: expected CODEBASE_MAP.md or PROGRESS.md"]

    map_path = path / MAP_FILE
    ledger_path = path / LEDGER_FILE
    found = False
    if map_path.is_file():
        found = True
        errors.extend(_validate_map(map_path, _read_text(map_path)))
    if ledger_path.is_file():
        found = True
        errors.extend(_validate_ledger(ledger_path, _read_text(ledger_path)))
    if not found:
        errors.append(f"{path}:1: no CODEBASE_MAP.md or PROGRESS.md found")
    return (len(errors) == 0), errors


# ---------------------------------------------------------------------------
# Install / gitignore / directives
# ---------------------------------------------------------------------------

def ensure_gitignore(root: Path, *, dry_run: bool, quiet: bool) -> bool:
    gitignore = root / ".gitignore"
    lines = _read_text(gitignore).splitlines()
    kept = [ln for ln in lines if ln not in STALE_GITIGNORE_LINES]
    pruned = [ln for ln in lines if ln in STALE_GITIGNORE_LINES]
    missing = [ln for ln in GITIGNORE_LINES if ln not in kept]
    if not missing and not pruned:
        _log("[OK] .gitignore already covers code-map runtime", quiet=quiet)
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
    changed |= _copy_asset(proto_dir / SPEC_NAME, root / MAP_ROOT / INSTALLED_SPEC_NAME,
                           dry_run=dry_run, force=force, quiet=quiet)
    for name in TEMPLATE_NAMES:
        changed |= _copy_asset(proto_dir / "templates" / name, root / MAP_ROOT / "templates" / name,
                               dry_run=dry_run, force=force, quiet=quiet)
    return changed


def inject_directives(root: Path, agent_files: list[str], *, dry_run: bool, quiet: bool, force: bool = False) -> list[str]:
    changed: list[str] = []
    for name in agent_files:
        path = root / name
        existing = _read_text(path)
        if DIRECTIVE_BLOCK.strip() in existing.strip() and not force:
            _log(f"[SKIP] {name} already contains Code Map directives", quiet=quiet)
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
            _log(f"[SKIP] {name} already contains Code Map directives (manual paste)", quiet=quiet)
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
    return [root / MAP_ROOT]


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
                    _log(f"[REMOVE] {gi} (only held code-map runtime lines)", quiet=quiet)
                _log("[PRUNE] code-map gitignore lines", quiet=quiet)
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
                         if not (root / MAP_ROOT / "templates" / name).exists()]
    gi_lines = _read_text(root / ".gitignore").splitlines() if (root / ".gitignore").exists() else []
    gitignore_missing = [ln for ln in GITIGNORE_LINES if ln not in gi_lines]
    result = {
        "protocol_dir": str(proto),
        "protocol_exists": proto.exists(),
        "spec_exists": (proto / SPEC_NAME).exists(),
        "skill_exists": (proto / "SKILL.md").exists(),
        "code_map_dir": str(root / MAP_ROOT),
        "runtime_ok": not missing_dirs and not templates_missing,
        "missing_dirs": missing_dirs,
        "spec_installed": (root / MAP_ROOT / INSTALLED_SPEC_NAME).exists(),
        "templates_missing": templates_missing,
        "map_exists": (root / MAP_ROOT / MAP_FILE).exists(),
        "ledger_exists": (root / MAP_ROOT / LEDGER_FILE).exists(),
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
        _log("\n--- Code Map Protocol Status ---", quiet=quiet)
        for key, value in result.items():
            _log(f"  {key}: {value}", quiet=quiet)
        _log("--------------------------------\n", quiet=quiet)
    return result


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="init_code_map.py",
        description="Bootstrap the Code Map Protocol (.agents/code-map/) and validate CODEBASE_MAP.md/PROGRESS.md.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without writing to disk.")
    parser.add_argument("--force", action="store_true", help="Refresh copied spec/templates and rewrite directives if present.")
    parser.add_argument("--check", action="store_true", help="Report whether the workspace is already initialized.")
    parser.add_argument("--json", action="store_true", help="Output --check results as JSON.")
    parser.add_argument("--quiet", action="store_true", help="Suppress non-essential output.")
    parser.add_argument("--yes", action="store_true", help="Assume yes to prompts (e.g. create AGENTS.md).")
    parser.add_argument("--validate", metavar="PATH", help="Validate a code-map dir, CODEBASE_MAP.md, or PROGRESS.md.")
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
                print(f"✅ {args.validate}: code_map_protocol compliant.")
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
        print("\n✅ Code Map Protocol workspace is ready.")
        print(f"   Spec: {root / MAP_ROOT / INSTALLED_SPEC_NAME}")
        print("   Next step: author .agents/code-map/CODEBASE_MAP.md and PROGRESS.md from templates/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
