# Code Map Protocol — Skill

## Triggers

Use this skill when:

- Starting work in an unfamiliar or existing codebase and you need module maps, entry points, dependency edges, locks, bounds, tests, or "where to change what".
- Resuming after a context reset and you need durable, anchored navigation instead of re-scanning.
- Scoping a plan, review, or audit that needs a current-state baseline and per-area progress states.
- Updating the map or `PROGRESS.md` after a package, file, build target, cap, dependency, test, or deploy source changes.

Do **not** create a map for a tiny one-file repo or a single trivial edit — edit the file directly.

## Rules to follow

1. Read `.agents/coms/PROTOCOL.md` for coordination rules and `.agents/code-map/PROTOCOL.md` (installed copy of `CODE_MAP_PROTOCOL.md`) before using the map.
2. Runtime lives in `.agents/code-map/`: `CODEBASE_MAP.md` (current-state snapshot) and `PROGRESS.md` (ledger). Never scatter maps in repo root or `/tmp`.
3. Map header must include valid `Generated` date, `Repository`, `Baseline commit` (hex or `uncommitted`), `Toolchain used for measurements`, and `Verification at time of writing`.
4. Keep all 14 required sections; anchor files/findings as `path:line` / `path:line-range` whenever available, or state "no code anchor".
5. Measured numbers only — cite the command/artifact or say "not measured"; never fabricate metrics.
6. Ledger (`PROGRESS.md`) table is `Area | State | Evidence | Notes`; states are fixed to `mapped → planned → implemented → verified`; evidence must be non-empty.
7. Planner/main session owns ledger promotion; workers/subagents may propose states but never self-approve.
8. Map ≠ spec ≠ plan; read-only for audits; no secrets; no inferred `git push` or destructive actions.

## Steps

### Install
1. Run `python3 code_map_protocol/init_code_map.py` from the target workspace root (`--dry-run` first if unsure).
2. Confirm `--check --json` reports `runtime_ok`, `directives_ok`, `gitignore_ok`, `version_ok` true.
3. Copy `.agents/code-map/templates/CODEBASE_MAP.md` → `.agents/code-map/CODEBASE_MAP.md` and `templates/PROGRESS.md` → `PROGRESS.md`.

### Map (reverse-map existing codebase)
1. Baseline: `git status --short`, `git log -1`, toolchain/version.
2. Measure: file/line counts (excluding binaries), test/fuzz entry counts; record commands.
3. Walk the tree and entry points; fill sections 1–14 from real code with anchors.
4. Seed `PROGRESS.md` rows with honest states; `verified` requires recorded verification evidence.
5. Run `python3 code_map_protocol/init_code_map.py --validate .agents/code-map`; fix every line-numbered error.

### Map (greenfield)
1. Start from templates; baseline `uncommitted` until first commit.
2. Fill known architecture/constraints; mark not-yet-built sections "Not applicable / planned".
3. Seed ledger areas as `mapped` or `planned`; promote as work lands.

### Maintain
1. Update map on file/package/build/cap/dependency/test/deploy changes; refresh baseline + counts with the authoritative commands in section 14.
2. Update `PROGRESS.md` evidence/state when plan tasks land; record verification for `verified`.
3. Re-run `--validate`; if a plan/report/audit is involved, keep findings in its own report and link the map path.

## Completion criteria

- `.agents/code-map/{PROTOCOL.md,templates/}` installed; `--check --json` all true.
- `CODEBASE_MAP.md` exists with valid provenance metadata + all 14 sections, anchors wherever available.
- `PROGRESS.md` exists with required columns, valid states, non-empty evidence.
- `--validate .agents/code-map` exits 0.
- No secrets, no fabricated numbers, no inferred destructive approvals.
