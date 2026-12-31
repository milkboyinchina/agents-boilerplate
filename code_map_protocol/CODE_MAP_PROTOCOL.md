# Code Map Protocol (`.agents/code-map/`)

Durable codebase cartography and per-area progress tracking for one workspace.

**Protocol version:** 1.0.0 — snapshot-oriented navigation for agents and humans,
plus a simple progress ledger, seeded from a production code-map reference model
(14-section map, baseline-commit provenance, measured counts, anchor discipline).

This directory is a **read-only description of the code as it exists today**. It
is never a specification, a mission plan, or a scratch log:

- Plans live in `.agents/plans/` (see the Agent Coms Protocol)
- Coordination lives in `.agents/coms/`
- The intended design/spec lives wherever the project keeps it (e.g. `docs/`, `blueprints/`)
- Code lives in git commits/branches
- The map lives in `.agents/code-map/CODEBASE_MAP.md`; the ledger in
  `.agents/code-map/PROGRESS.md`

**When to use vs. skip this protocol:**
- **Use** before planning work in an unfamiliar repo, when re-entering a project
  after a context reset, when scoping a change ("where to change what"), and when
  tracking per-area state across missions.
- **Skip** for a tiny one-file repo or a single trivial edit where scanning the
  relevant file directly is cheaper than maintaining a map.

---

## 1. Directory Layout

```text
.agents/code-map/
├── PROTOCOL.md          # This file (installed copy; read before using)
├── CODEBASE_MAP.md      # Canonical map: metadata + 14 sections (authored)
├── PROGRESS.md          # Per-area progress ledger (authored)
├── templates/
│   ├── CODEBASE_MAP.md  # Starter map skeleton
│   └── PROGRESS.md      # Starter ledger table
└── versions.json        # Installed protocol version stamp (gitignored)
```

The map and ledger are plain Markdown — readable/editable by any harness, model,
or human. Keep the directory lean: one map, one ledger. Move obsolete maps to an
archive chosen by the workspace (`git` history is usually enough).

---

## 2. Map Provenance Header (required)

Every `CODEBASE_MAP.md` begins with a title and these metadata lines:

```markdown
**Generated:** YYYY-MM-DD
**Repository:** `<repo-or-workspace>`
**Baseline commit:** `<7–40 hex chars or uncommitted>` (`<branch>`, `<clean|dirty>`)
**Toolchain used for measurements:** `<language/runtime/OS>`
**Verification at time of writing:** `<commands run and result>`
```

Rules:
- `Generated` is an ISO date (`YYYY-MM-DD`).
- `Baseline commit` is the commit the map snapshot was taken against (or the
  literal `uncommitted` for a greenfield pre-commit map). A stale baseline is a
  signal to refresh, not a hard failure.
- `Verification at time of writing` records the commands actually run and their
  outcome; never claim a check passed unless it was run.
- Every count/metric in the map is **measured** and labels its method; never
  estimate or fabricate numbers. Treat line counts as a snapshot, not a contract.

---

## 3. Required Map Sections (14)

The map has these sections, in order. Section headings use a number + short
title; the names below are canonical (semantic equivalents are accepted by the
validator, e.g. "Package dependency graph" for "Dependency graph").

| # | Section | Required content |
|---|---|---|
| 1 | `What the project is` | Purpose, main jobs, hard constraints that shape every file. |
| 2 | `Size at a glance` | Measured counts/lines by area, totals, toolchain/measurement note. |
| 3 | `Top-level folder map` | Tree of top-level dirs/files with one-line roles and local-only artifacts. |
| 4 | `File-by-file map` | Per-area/file table or list: path, size, role/responsibilities, key symbols. |
| 5 | `Dependency graph` | Module/package edges, direction, cycles (or explicitly "no cycles"). |
| 6 | `Runtime data flow` | Entry points, startup, primary request/execution paths, shutdown. |
| 7 | `Concurrency & shared-resource ownership` | Locks/owners/guards, ownership transfer, known races. |
| 8 | `Resource & memory bounds` | Bounded structures + caps, unbounded dimensions/risks. |
| 9 | `Build & platform matrix` | Build tags/OS/arch targets and required build/test matrix. |
| 10 | `Test map` | Test/fuzz entry counts by area, coverage focus, known gaps. |
| 11 | `Deployment & operations map` | Concern → source of truth → related files (config, service, CI, deploy). |
| 12 | `Where to change what` | Goal → exact files to touch (common change recipes). |
| 13 | `Code health snapshot` | Strengths and top risks, with finding IDs/anchors where available. |
| 14 | `Keeping this document current` | Update triggers + authoritative commands to refresh counts/checks. |

If a section is not applicable (e.g. no deployment target), keep the heading and
state "Not applicable" plus one line of rationale — do not silently drop it.

---

## 4. Anchoring & Evidence Rules

- **Anchor everything:** cite `path:line` or `path:line-range` for files,
  symbols, findings, and change recipes whenever available. This is the same
  anchor discipline used by plans/reports/handoffs in this workspace.
- If no code anchor exists (e.g. an external service, missing file, conceptual
  finding), say so explicitly (e.g. `no code anchor: evidence artifact`).
- Separate verified facts from hypotheses; label stale/uncertain statements.
- Link evidence by path rather than pasting large logs or code blocks.

---

## 5. Progress Ledger (`PROGRESS.md`)

`PROGRESS.md` tracks per-area state across missions. It is a Markdown table:

```markdown
| Area | State | Evidence | Notes |
|---|---|---|---|
| `internal/api` | implemented | `CODEBASE_MAP.md:120-145` | Endpoints landed; missing pagination |
```

- **States (fixed, linear):** `mapped` → `planned` → `implemented` → `verified`.
  Use only these four values in the `State` column.
- **Area:** stable area/module name matching the map (use the same names/paths as
  the file-by-file map where possible).
- **Evidence:** map anchor, plan path (`../plans/<plan>.md#T2`), commit SHA, or
  report/evidence path. Never leave it as `-` / `TBD`.
- **Notes:** short caveats, blockers, deferred work.

Rules:
- The planner/main session owns ledger promotions; subagents and workers may
  propose a status in their report but must not self-approve promotion.
- `verified` requires a recorded verification command/result (test, audit, soak,
  or independent review) in evidence.
- Update rows as work lands; the ledger is a current snapshot, not an append-only
  log (git history preserves transitions).

---

## 6. Coverage Modes

### Reverse-map (existing codebase)
1. Establish the baseline: `git status`, `git log -1`, toolchain version.
2. Measure sizes and test entries with commands; record method.
3. Build folder/file map from the real tree; walk entry points and wiring.
4. Add dependency edges, runtime flows, lock ownership, bounds, build matrix,
   deployment/ops source-of-truth, change recipes.
5. Record known gaps/risks; populate `PROGRESS.md` rows with honest states
   (typically `mapped` or `implemented`; use `verified` only with evidence).
6. Run `init_code_map.py --validate .agents/code-map`.

### Greenfield mapping (new app)
1. Create `.agents/code-map/CODEBASE_MAP.md` from `templates/CODEBASE_MAP.md`
   (baseline `uncommitted` until first commit).
2. Fill sections 1–3, 5, 9, 11 from the agreed architecture; mark sections that
   do not exist yet as "Not applicable / planned".
3. Seed `PROGRESS.md` with areas at `mapped` or `planned`.
4. As tasks land, update map sections and promote ledger rows (with evidence).

---

## 7. Freshness & Maintenance

- Update the map whenever a package/file, entry point, build tag/platform,
  resource cap, dependency edge, test entry, or deployment source changes.
- Refresh the baseline commit and re-run the authoritative commands in §14 of the
  map when a refresh is due; re-measure counts rather than editing them by hand.
- Do not copy large source excerpts into the map; summarize with anchors.
- When a plan lands or a map is archived, record it in the workspace changelog
  (when one exists) and update the ledger row.

---

## 8. Integration with Other Protocols

- **Plans (`.agents/plans/`):** reference map sections/anchors in Scope/Design;
  use "Where to change what" to bound write scope; update the ledger when plan
  tasks land.
- **Coordination (`.agents/coms/`):** thread messages link the map/ledger by
  path; independent reviews/audits use the map as baseline evidence, not as the
  spec. Coms never duplicates map content.
- **Decision / onboarding protocols (planned):** decisions annotate affected map
  areas; onboarding tours are generated from the map.
- **Workspace `AGENTS.md`:** may define additional artifact dirs (reports,
  handoffs, code-map); this protocol only owns `.agents/code-map/`.

---

## 9. Guardrails

1. **Map ≠ spec ≠ plan:** map describes current code; never use it to approve
   scope expansion or treat future design as implemented.
2. **No fabricated numbers:** every metric must come from a recorded command or
   artifact; write "not measured" when unavailable.
3. **No secrets:** never write API keys, tokens, credentials, or raw secret
   values into map/ledger files.
4. **No inferred irreversible actions:** a map entry or ledger state never
   authorizes `git push`, deletes, deploys, or publishes; those require explicit
   user instruction.
5. **No self-approval:** workers/subagents may propose state changes; the
   planner/main session validates evidence and approves ledger promotion.
6. **Read-only for audits:** the map is evidence; auditors record findings in
   their own report/message, not by rewriting the map without approval.

---

## 10. Verification Checklist

- [ ] `.agents/code-map/` has `PROTOCOL.md`, `templates/`, and (once authored)
      `CODEBASE_MAP.md` + `PROGRESS.md`.
- [ ] `python3 code_map_protocol/init_code_map.py --validate .agents/code-map`
      passes (and passes `examples/good`, fails every `examples/bad/*` with
      line-numbered errors).
- [ ] Map metadata has valid ISO date, repository, baseline commit, toolchain,
      verification line.
- [ ] All 14 map sections are present; anchors (`path:line`) are used wherever
      available.
- [ ] Ledger table uses `Area | State | Evidence | Notes`; every state is one of
      `mapped | planned | implemented | verified`; evidence is non-empty.
- [ ] Counts/metrics are measured and traceable; no secrets; no fabricated
      numbers; no inferred `git push`.
- [ ] `init_code_map.py --check --json` reports `runtime_ok`, `directives_ok`,
      `gitignore_ok`, `version_ok` true.
