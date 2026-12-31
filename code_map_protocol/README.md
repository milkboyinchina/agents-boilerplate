# code_map_protocol

Durable codebase cartography and per-area progress tracking for one workspace: a 14-section `CODEBASE_MAP.md` snapshot plus a `PROGRESS.md` ledger under `.agents/code-map/`.

## 💡 Why use this?

Agents re-discover the same codebase on every mission: modules, entry points, dependency edges, locks, caps, tests, and "where to change what" get re-scanned or guessed; findings from prior audits evaporate when context resets; and nobody can tell whether an area is merely mapped, planned, implemented, or verified. This protocol keeps one accurate, anchored map and one progress ledger that plans, audits, and onboarding can all reference.

| Without this protocol | With this protocol |
|---|---|
| Every session re-reads the repo to find modules, entry points, and wiring | One measured 14-section `CODEBASE_MAP.md` with a baseline commit and anchors |
| "Where do I change X?" is answered by guesswork or broad grep | "Where to change what" maps goals to exact files |
| Audit findings and known risks disappear after the thread closes | "Code health snapshot" + anchored findings persist |
| Progress across areas is a vibe, not a state | `PROGRESS.md` records `mapped → planned → implemented → verified` with evidence |
| A fresh session trusts stale notes | Metadata records baseline/date/toolchain; staleness is visible and refresh is scripted |

**Core idea:** the map is a **read-only navigation snapshot** of the code as it exists today — not a specification, plan, or log. Plans and coordination stay in `.agents/plans/` and `.agents/coms/`; the map points to code and evidence by anchor instead of duplicating them.

---

## Quick Start

```bash
# 1. Install into the target workspace (from the workspace root)
python3 agents-boilerplate/code_map_protocol/init_code_map.py

# 2. Verify install
python3 agents-boilerplate/code_map_protocol/init_code_map.py --check --json
python3 agents-boilerplate/code_map_protocol/init_code_map.py --validate .agents/code-map

# 3. Author the map + ledger from templates
#    .agents/code-map/templates/CODEBASE_MAP.md -> .agents/code-map/CODEBASE_MAP.md
#    .agents/code-map/templates/PROGRESS.md     -> .agents/code-map/PROGRESS.md
python3 agents-boilerplate/code_map_protocol/init_code_map.py --validate .agents/code-map
```

Or tell your agent:

> *"Read `code_map_protocol/README.md` and set up the Code Map Protocol; then map this codebase."*

Install is idempotent: a second run prints `[SKIP]`/`[OK]` and never overwrites authored `CODEBASE_MAP.md` / `PROGRESS.md` (use `--force` to refresh copied spec/templates/directive, or `--dry-run` to preview).

---

## Folder layout

```text
code_map_protocol/            # boilerplate source (committed)
├── README.md
├── CODE_MAP_PROTOCOL.md      # full numbered spec
├── SKILL.md                  # agent trigger/step card
├── init_code_map.py          # zero-dep Python 3 bootstrap + validator
├── templates/
│   ├── CODEBASE_MAP.md       # 14-section map skeleton
│   └── PROGRESS.md           # area ledger table
└── examples/
    ├── good/                 # valid map + ledger
    └── bad/                  # one invalid fixture per rule
```

Runtime, created in the adopting workspace:

```text
.agents/code-map/
├── PROTOCOL.md               # copied from CODE_MAP_PROTOCOL.md
├── templates/
│   ├── CODEBASE_MAP.md
│   └── PROGRESS.md
├── CODEBASE_MAP.md           # authored: metadata + 14 sections
├── PROGRESS.md               # authored: Area | State | Evidence | Notes
└── versions.json             # installed version stamp (gitignored)
```

Gitignore key added by the init: `.agents/code-map/versions.json` (map/ledger stay usable/committable; each workspace's `.gitignore` policy decides whether `.agents/` is tracked).

Workspace-defined artifacts stay where the workspace's `AGENTS.md` puts them — e.g. `.agents/report/` (or `results/`) for evidence, `.agents/handoff/`, `.agents/coms/`, `.agents/plans/`. The map points to them by path; it never duplicates them.

---

## How it works (short)

1. **Initialize** — `init_code_map.py` installs `.agents/code-map/{PROTOCOL.md,templates/,versions.json}`, injects the directive block, ensures the gitignore key.
2. **Map** — author `CODEBASE_MAP.md` from `templates/CODEBASE_MAP.md`: provenance header + 14 measured, anchored sections.
3. **Ledger** — author `PROGRESS.md` with areas and states `mapped → planned → implemented → verified`, each with evidence.
4. **Use** — plans reference map anchors; audits cite map baseline; fresh sessions read the map instead of re-scanning.
5. **Maintain** — refresh baseline/counts when packages, files, build targets, caps, deps, tests, or deploy sources change; update ledger rows as work lands; `--validate` must pass.

Map sections: project/constraints, size at a glance, top-level folder map, file-by-file map, dependency graph, runtime data flow, concurrency & shared-resource ownership, resource & memory bounds, build & platform matrix, test map, deployment & operations map, where to change what, code health snapshot, keeping this document current.

Full rules — including provenance, anchoring, reverse-map/greenfield modes, ledger promotion ownership, guardrails, and verification checklist — are in [`CODE_MAP_PROTOCOL.md`](./CODE_MAP_PROTOCOL.md).

---

## CLI reference

`python3 code_map_protocol/init_code_map.py`

| Flag | Behavior |
|:---|:---|
| *(no args)* | Create `.agents/code-map/`, copy `PROTOCOL.md` + templates, add `.agents/code-map/versions.json` gitignore key, inject directive block, stamp version |
| `--dry-run` | Preview every write without touching disk |
| `--check [--json]` | Report install status (`runtime_ok`, `map_exists`, `ledger_exists`, `directives_ok`, `gitignore_ok`, `version_ok`, ...) |
| `--validate PATH` | Validate a runtime dir, `CODEBASE_MAP.md`, or `PROGRESS.md`; prints `path:line` errors and exits 1 |
| `--force` | Refresh copied spec/templates and re-write directive block; never overwrites authored map/ledger |
| `--yes` | Assume yes to prompts (create `AGENTS.md` if no directive file exists) |
| `--quiet` | Suppress non-essential output |
| `--backup` / `--restore BUNDLE` | Snapshot/restore `.agents/code-map/` as a `protocol-backup-code-map-<ts>.tar.gz` bundle |
| `--uninstall [--skip-backup]` | Archive-first removal: backup bundle, drop runtime dir, extract directives, prune gitignore key |

Example validation:

```bash
python3 code_map_protocol/init_code_map.py --validate code_map_protocol/examples/good   # exit 0
python3 code_map_protocol/init_code_map.py --validate code_map_protocol/examples/bad/invalid-ledger-state  # exit 1, line-numbered errors
```

---

## Verification before shipping changes

```bash
python3 -m py_compile code_map_protocol/init_code_map.py
python3 code_map_protocol/init_code_map.py --help
python3 code_map_protocol/init_code_map.py --validate code_map_protocol/examples/good
for d in code_map_protocol/examples/bad/*/; do
  python3 code_map_protocol/init_code_map.py --validate "$d" && echo "EXPECTED FAIL: $d" || true
done
```

---

## Relations

- **`agent_coms_protocol/`** — owns coordination (`.agents/coms/`) and plans (`.agents/plans/`); plans reference map sections and update `PROGRESS.md` rows when work lands.
- **Planned `decision_protocol/`** — decisions annotate affected map areas.
- **Planned `onboarding_protocol/`** — tours are generated from this map.
- **Workspace `AGENTS.md`** — may add stricter project-specific constraints on top.

## History

Renamed from the planned `architect_protocol/` (2026-12-31) before build; the runtime path `.agents/code-map/` and 14-section map format follow the production reference model, generalized to be platform-agnostic. The map/ledger format is plain Markdown — human-readable without running anything.
