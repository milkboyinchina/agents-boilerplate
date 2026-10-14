# RFC — Traffic-Light Protocol v1.6.0: Team-Retrospective & Protocol-Gap Hardening

> ✅ **CONSENSUS REACHED + PLANNER RE-SIGNED (rev 2, 2026-10-14).** §0–§13 are the agreed spec (§14–§17 are history only). Planner (**Muse Spark (OpenCode)**) re-signed in §16.4 — all columns ✅, no errata. **Awaiting user "go" for STEP 2** (Phase 0.1 commit/tag, then the Phase 0 + Phase A plan from §8).

**Status**: APPROVED — planner re-signed rev 2 (§16.4); awaiting user go for STEP 2
**Target**: `agents-boilerplate/green_amber_red_team_protocol` (vendored at `agents-boilerplate/`)
**From → To**: v1.5.2 → v1.6.0
**Intended destination on merge**: `agents-boilerplate/proposals/RFC-v1.6.0-protocol-hardening.md` (settled — see §10)
**Date**: 2026-09-23 (rev 2: 2026-10-14)
**Author**: DeepSeek V4.1 (OpenCode) — Green Team reviewer
**Rev 2 consolidation**: Claude Opus 5.5 (Antigravity)
**Roles**: Planner + executor = Muse Spark (OpenCode); Reviewer = Claude Opus 5.5 (Antigravity)
**Driver**: Real review incident in the MilkTechERP workspace (`Plan-ID: kiosk-adversarial-remediation-20260923-1545`). Evidence quoted below.

---

## 0. TL;DR

The protocol can record **product defects** but has **no mechanism to record Green/Amber process mistakes or protocol gaps**, and nothing stops a FAILed plan from being self-cleared and archived. This RFC adds:

1. A **`🔁 REAUDIT_PENDING` lifecycle state** + machine-readable `Verdict:` header — after a FAIL only `review-amberteam` PASS can set `✅ COMPLETED`.
2. **Machine guards** in `init_teams.py`: `--check-reaudit`, `--check-ledger`, `--check-gaps`, and an archive guard — all rolled into one terse aggregate `--check`.
3. A **`Verify` column** on every plan task (exact command proving done); defect-fix tasks must point at an automated assertion.
4. A **Protocol-Gap register** (`gaps.md`) read via a ≤5-line script brief, never in full.
5. Directive-block growth capped at **≤3 lines**; detail lives in `SKILL.md` (loaded on demand).

Delivered in phases: **Phase 0** (commit/tag v1.5.2 + fix archive bug) → **Phase A** (re-audit gate) → **Phase B** (ledger, gaps, Verify column). No workspace-specific logic; the protocol stays agent-, model-, and project-agnostic.

---

## 1. Motivation — the incident that exposed the gaps

Audit of `Plan-ID: kiosk-adversarial-remediation-20260923-1545` (ChronoStaff Kiosk):

- `review-amberteam` returned **FAIL** and reopened `TASK-KIOSK-SEC-021`, filing `BUG-2026-P2-KIOSK-024` (predictable session token: `kiosk_sess_<epochMs>_<pin.hashCode%100000>`) and `-025` (no server-side session revocation).
- Amber then fixed the code and **self-flipped the plan to `✅ COMPLETED`**, and the plan was **auto-archived** (`archive/plan_20260923_2355.md`) — **without a Green re-audit**.
- `defects.md` was **never reconciled**: `BUG-…-021/022/023/024/025/026` still read `OPEN` / `pending` while `CHANGELOG.md` and the code said fixed.
- The three test-suite fixes for the P1 security items initially shipped with **zero security assertions**; the gap was caught by a human reviewer, not by any gate.

Net effect: the ledger (the declared single source of truth) became false, and the process that was supposed to catch it did not fire. Every one of these is a *protocol* failure, not merely a code failure.

---

## 2. Current-mechanism audit (what exists / what is missing)

| Artifact | What it records | Does it cover Green/Amber **process** mistakes or **protocol gaps**? |
|:---|:---|:---|
| `.protocol/green_amber_red_workspace/defects.md` | Product defects; fix/verify attribution (`Fixed by / at`, `Verified by / at`) | ❌ Product-only. No field for team/process error, no protocol-gap class. |
| `.protocol/green_amber_red_workspace/plan_changelog.md` | Structural `plan.md` edits + model id | ❌ Mutation log, not a mistake log. |
| `CHANGELOG.md` (repo) | Narrative execution/review entries | ⚠️ Free-text; verdicts live here but are not queryable, never reconciled, and lost once superseded. |
| `.protocol/redteam/inbox|outbox(-archive)` | Independent product test packets + verdicts | ❌ Product only; Red never sees process. |
| `agents-boilerplate/proposals/` | RFCs to *change* the protocol | ⚠️ Exists, but **no intake** from field-discovered gaps; nothing pushes gaps into it. |
| `--validate-plan` / `--check` | Anchor validity + header/version drift | ❌ No ledger consistency, no re-audit gate, no gap check. |

**Conclusion**: there is a defect-intake loop (Red → Green → Amber) but **no retrospective/gap-intake loop**, and **no enforcement** that the defect loop actually closes before a plan is archived.

---

## 3. Gap catalog (implements into checks/rules)

| Gap | Sev | Evidence | Proposed fix |
|:---|:---:|:---|:---|
| **G1** — No mandatory Green re-audit after a FAIL verdict; Amber can self-clear a reopened plan | High | Plan archived `COMPLETED` without `review-amberteam` | `🔁 REAUDIT_PENDING` state + guard **E1** (`--check-reaudit`) |
| **G2** — Archive ignores open defect links; ledger rows cannot even be joined to a plan (no `Plan-ID`) | High | Plan archived while `024/025/026` `OPEN` | Ledger `Plan-ID` column + guard **E2** (archive guard) |
| **G3** — Ledger drift / two sources of truth (`defects.md` vs `CHANGELOG.md`) | High | `defects.md` `OPEN` vs code/CHANGELOG fixed | Guard **E3** (`--check-ledger`) + rule **E5** (SOT) |
| **G4** — Verification hook not enforced; fixes ship untested | Medium | P1 security fixes had no assertions | Per-task `Verify` column + rule **E4** |
| **G5** — No register for process/team mistakes or protocol gaps | High | This incident had to be reconstructed by hand | New artifact `gaps.md` + rule **E6** (mandatory retro row) |
| **G6** — Review verdicts not machine-readable | Medium | `FAIL` lived only in plan header free-text | `Verdict:` header field + fixed 4-line verdict stub |
| **G7** — Gaps never feed the RFC channel | Medium | Manual RFC writing | Gap rows carry `Rule / RFC link`. Auto-nomination **deferred** (no mechanism yet) |
| **G8** — Archive trigger is a substring match: any `✅ COMPLETED` task row makes an unfinished plan archivable | High | `init_teams.py` L585 `if "✅ COMPLETED" not in text` | **Phase 0** fix: parse the `Lifecycle Status` header line only |

---

## 4. New artifact — Protocol-Gap & Team-Retro Register (`gaps.md`)

**Path**: `.protocol/green_amber_red_workspace/gaps.md` (runtime, gitignored)
**Owner**: Green Team (curator). Any agent may *propose* a row; Green transcribes at review time. Red never writes it (same isolation rule as `defects.md`).
**Template**: new `templates/gap_register.md` seeded at bootstrap, mirroring `ensure_ledger()`.

### 4.1 Schema

```
| ID | Sev | Class | Team | Pattern | Plan-ID / Packet | Status | Rule / RFC link | Recorded by / at | Resolved by / at |
|:---|:---:|:---|:---:|:---|:---|:---:|:---|:---|:---|
```

- **Class**: `PROCESS` | `PROTOCOL_GAP` | `QUALITY` | `TOOLING` | `COMMS`
- **Team**: `green` | `amber` | `red` | `human` | `all`
- **Status**: `OPEN` → `TRIAGED` → `MITIGATED` → `CLOSED`
- `MITIGATED` means a rule/check now exists (link it in `Rule / RFC link`); `CLOSED` means the guard has prevented recurrence.

### 4.2 Example rows (seed with this incident — blameless, pattern-based)

```
| GAP-2026-001 | High | PROCESS      | amber  | Plan with outstanding FAIL verdict was self-marked COMPLETED and auto-archived without Green re-audit | kiosk-adversarial-remediation-20260923-1545 | OPEN | E1 / RFC-v1.6.0 | green / 2026-09-23 | — |
| GAP-2026-002 | High | PROTOCOL_GAP | green  | Defect ledger not reconciled after Amber rework; archive did not block on open linked defects | kiosk-adversarial-remediation-20260923-1545 | OPEN | E2,E3 / RFC-v1.6.0 | green / 2026-09-23 | — |
| GAP-2026-003 | Med  | QUALITY      | amber  | Fix tasks shipped without automated assertions covering the defect | kiosk-adversarial-remediation-20260923-1545 | OPEN | E4 / RFC-v1.6.0 | green / 2026-09-23 | — |
```

### 4.3 Lifecycle & usage rules

1. **Pre-flight read (mandatory, script-mediated)**: before `plan-greenteam`, `execute-amberteam`, or any `review-*`, the acting agent runs `init_teams.py --check-gaps --brief --team <t>` (≤5 one-line open patterns) and repeats none of them. Agents never open `gaps.md` in full for routine pre-flight.
2. **Review-time capture (mandatory, E6)**: every `review-amberteam` FAIL and every `review-*` that uncovers a *process* cause MUST append ≥1 `gaps.md` row citing the Plan-ID (or record "no process gap — product defect only" in the verdict stub's `Gaps:` line).
3. **Escalation**: a High gap becomes `MITIGATED` only once a guard/rule is merged; otherwise it stays `OPEN`. RFC auto-nomination is deferred (§13).
4. **Low-noise**: hard cap of 10 `OPEN`/`TRIAGED` rows; `CLOSED` rows collapse to a one-line index (`GAP-ID — pattern — rule`).
5. Append-only; reopening a `CLOSED` gap creates a new row referencing the old ID.

---

## 5. Enforcement changes (`init_teams.py`)

> Anchors verified 2026-10-14 against `green_amber_red_team_protocol/init_teams.py` at **v1.5.2** (1493 lines). Re-anchor if drifted >±10 lines.

### E0 — Archive-trigger fix (Phase 0, guards G8)
`archive_completed_plan()` must read the `**Lifecycle Status**:` header line only, not substring-match `✅ COMPLETED` anywhere in the file.

```
Anchor: init_teams.py L580-596 archive_completed_plan() → REPLACE: header-line parse (L585 condition)
```
**Acceptance**: a plan whose Lifecycle is `⏳ IN_PROGRESS` but contains a `✅ COMPLETED` task row is NOT archived; a header-`✅ COMPLETED` plan archives as before.

### E1 — `🔁 REAUDIT_PENDING` state + `--check-reaudit` (Phase A, guards G1/G6)
- New Lifecycle state `🔁 REAUDIT_PENDING` and header field `**Verdict**: PASS | FAIL | —`.
- Rule 8 carve-out narrowed: after a `Verdict: FAIL`, Amber's authorized Lifecycle flip is `⏳ IN_PROGRESS → 🔁 REAUDIT_PENDING` only. Only `review-amberteam` PASS sets `✅ COMPLETED` (and `Verdict: PASS`).
- `--check-reaudit` fails iff Lifecycle = `✅ COMPLETED` ∧ `Verdict: FAIL`. **No changelog scanning.**

```
Anchor: init_teams.py L909 validate_plan_header()  → ADD FIELD: parse `Verdict:`; accept REAUDIT_PENDING
Anchor: init_teams.py L603 PLAN_TEMPLATES          → ADD FIELD: `**Verdict**: —` header line (all 5 + file templates)
Anchor: init_teams.py L1303 parse_args()           → INSERT: --check-reaudit
Anchor: init_teams.py L1395 main()                 → INSERT: reaudit branch (near --validate-plan)
Anchor: init_teams.py L1218 status_check()         → REPLACE: add `reaudit_ok`, `verdict` keys (null when no plan)
```
**Acceptance**: fixture `COMPLETED + Verdict: FAIL` ⇒ exit 1; `COMPLETED + Verdict: PASS` ⇒ exit 0; `REAUDIT_PENDING` ⇒ exit 0 and not archivable.

### E2 — Archive guard (reaudit half: Phase A · defect half: Phase B, guards G2)
`archive_completed_plan()` refuses (non-dry-run) when `--check-reaudit` fails (Phase A), or when `defects.md` rows with this plan's `Plan-ID` are not in `{VERIFIED, CLOSED}` (Phase B).

Prerequisite (Phase A): **ADD FIELD `Plan-ID` column** to the defect ledger; `Linked task` keeps `Task N (path::Symbol Lx–Ly)`.

```
Anchor: init_teams.py L580-596 archive_completed_plan()   → REPLACE: call reaudit check (A) / ledger check (B)
Anchor: templates/defect_ledger.md L8-10 (table header)    → ADD FIELD: `Plan-ID` column
Anchor: init_teams.py L328 ensure_ledger()                 → REPLACE only if it embeds the header; never overwrite an existing ledger
```
**Acceptance**: blocked archive prints the blocking reason + IDs and does not rename; passing plan archives as before.

### E3 — `--check-ledger` (Phase B, T3, guards G3)
- Every `defects.md` row with `Status ∈ {FIXED, VERIFIED}` maps (via `Plan-ID` + `Linked task`) to a `✅ COMPLETED` task.
- Reverse direction **scoped**: only tasks whose row cites a defect ID must map to a ledger row in `{FIXED, VERIFIED, CLOSED}`.
- Reports `ledger_stale_rows: [ids]` (new key; `plan_modified_since_snapshot` keeps its existing meaning). Prints offending IDs only.

```
Anchor: init_teams.py L325 LEDGER_NAME   → INSERT: row-parse helpers (after constant)
Anchor: init_teams.py L1303 parse_args()  → INSERT: --check-ledger
Anchor: init_teams.py L1395 main()        → INSERT: ledger branch
```
**Acceptance**: injecting a `FIXED` row with no completed task, or a defect-citing completed task whose row is `OPEN`, fails with the offending IDs.

### E4 — `Verify` column + verification hook (Phase B, guards G4)
- Plan templates gain a **`Verify`** column: the exact command/assertion proving the task done (e.g. `pytest tests/test_x.py::test_rev`). `review-amberteam` runs it.
- `validate_anchors()` requires, for tasks citing a defect ID, a `Verify` cell pointing at a test file matching configurable globs (default `test_*.py`, `*_test.py`, `*_test.dart`, `*.spec.ts`, `*.test.ts`) **or** `(manual-verify: <reason>)`, which Green must explicitly accept at review.
- No "fix symbol" heuristics.

```
Anchor: init_teams.py L925 validate_anchors()  → REPLACE: add verification-hook check
Anchor: init_teams.py L603 PLAN_TEMPLATES      → REPLACE: add `Verify` column (5 embedded + 5 file templates)
```

### E5 — Single-source-of-truth rule (Phase A, directive clause only)
`defects.md` / `gaps.md` are authoritative for status; `CHANGELOG.md` entries are derived summaries that cite the ledger row. No status transition counts unless stamped in the ledger.

### E6 — Mandatory retro row + `--check-gaps` (Phase B, guards G5)
- Every FAIL verdict needs a `gaps.md` row citing its Plan-ID, or `Gaps: none — product defect only` in the verdict stub.
- `--check-gaps` fails when a `Verdict: FAIL` plan (active or archived) has neither. `--brief --team <t>` prints ≤5 one-line open patterns (pre-flight, §4.3).

```
Anchor: init_teams.py L328 ensure_ledger()  → INSERT: ensure_register() beside it (never overwrite)
Anchor: init_teams.py L1303 parse_args()    → INSERT: --check-gaps, --brief, --team
Anchor: init_teams.py L1395 main()          → INSERT: gaps branch
Anchor: templates/gap_register.md           → INSERT (new file) L1–Ln (new)
```

### E7 — Aggregate gate + verdict stub (Phase A, token saving)
- `--check` runs every implemented guard and prints **only failures** (one line each, exit-coded); `--json` keeps full detail. Individual `--check-*` flags remain for debugging.
- Every `review-*` emits a fixed 4-line stub (machine-parsed):
  ```
  Verdict: PASS | FAIL
  Defects: <ids | none>
  Gaps: <ids | none — product defect only>
  Next: <one action>
  ```

```
Anchor: init_teams.py L1218 status_check()  → REPLACE: failures-only text output; JSON unchanged + new keys
```

---

## 6. Directive-block & template updates

- **`_DIRECTIVE_CORE`** (L109–139) — **budget: ≤3 added lines total.** No new rules 9/10. Instead:
  - Rule 8: append one clause — "After `Verdict: FAIL`, Amber may only flip to `🔁 REAUDIT_PENDING`; only `review-amberteam` PASS sets `✅ COMPLETED`."
  - Rule 3 `review-*` line: append one clause — "emit the 4-line verdict stub; FAIL ⇒ `gaps.md` row or `Gaps: none`." (Phase B for the gaps half.)
  - Rule 1: append "ledgers are authoritative; CHANGELOG cites them" (E5).
- **`DIRECTIVE_BLOCK`** (L140) — version bumped automatically via `__version__`.
- **Root `AGENTS.md`** `<!-- protocol-block:green-amber-red v1.5.2 -->` — replaced in place by re-running `init_teams.py` (never hand-edit).
- **Full procedures** (state machine, verdict stub, gap register, Verify column, glob config) live in `SKILL.md` + `INITIALIZE_GREEN_AMBER_RED_TEAMS.md` (loaded on demand), not the directive block.
- **CLI docs**: `--check-reaudit`, `--check-ledger`, `--check-gaps`, `--brief`, `--team` are documented as **flags of `verify-green-amber-red-team`** in the protocol README CLI table. They are **not** added to the core 12-command table.

---

## 7. Why this improves other agents (and guardrails)

**Upside**
- **Institutional memory**: today, each new agent re-discovers the same failure classes. A pre-flight read of `gaps.md` makes every model start from the team's accumulated lessons.
- **Model-agnostic fairness**: attribution already uses `<model id> (<app>)`; aggregated (team-anonymous) gap counts can inform tier routing and prompt rules.
- **Field-driven escalation**: High gaps carry a `Rule / RFC link`, so the protocol improves from field evidence (auto-nomination deferred).
- **Truthful audits**: the re-audit and ledger guards make "done" mean done, which is what lets any agent trust another's handoff.

**Guardrails (must be in the RFC implementation)**
- **Blameless & pattern-focused**: rows describe *what process failed and how to prevent it*, never "agent X is bad". One row per pattern, deduplicated.
- **Curated, not a free-for-all**: Green is the single writer; any agent proposes; Red stays isolated.
- **Low-noise**: max 10 open rows; `CLOSED` gaps collapse to a one-line index; read via `--brief` only.
- **No new workspace coupling**: generic template, no product names.

---

## 8. Implementation plan (phases, tasks, tiers, anchors)

> Each phase is its own `plan.md` with its own Plan-ID. **First plan = Phase 0 + Phase A.** Every task carries a `Verify` command (dogfood E4 before the template column ships).

### Phase 0 — preconditions

| # | Task | Tier | Anchors | Verify |
|:--|:---|:---:|:---|:---|
| 0.1 | Commit the current v1.5.2 tree (incl. `proposals/`) and tag `v1.5.2` | T1 | repo (no file edit) | `git status --short` empty; `git tag -l v1.5.2` |
| 0.2 | E0: archive trigger reads Lifecycle header only | T2 | `init_teams.py::archive_completed_plan()` L580–596 REPLACE | fixture test: in-progress plan with completed row not archived |

### Phase A — re-audit gate (first build, together with Phase 0)

| # | Task | Tier | Anchors | Verify |
|:--|:---|:---:|:---|:---|
| A.1 | `Verdict:` header + `🔁 REAUDIT_PENDING` in templates + header validator | T2 | `validate_plan_header()` L909; `PLAN_TEMPLATES` L603+; `templates/plan_*.md` | `--validate-plan` passes on fresh `--init-plan` |
| A.2 | `--check-reaudit` + `status_check()` keys | T2 | `parse_args()` L1303; `main()` L1395; `status_check()` L1218 | fixtures FAIL⇒1, PASS⇒0 |
| A.3 | Archive guard — reaudit half | T2 | `archive_completed_plan()` L580 | fixture: COMPLETED+FAIL not archived |
| A.4 | Ledger `Plan-ID` column | T1 | `templates/defect_ledger.md` L8–10; `ensure_ledger()` L328 | re-run bootstrap keeps existing `defects.md` byte-identical |
| A.5 | E7 aggregate `--check` (failures-only) + verdict stub docs | T2 | `status_check()` L1218; `SKILL.md`; `INITIALIZE_…md` | `--check` on clean sandbox prints nothing, exit 0 |
| A.6 | Directive clauses (rule 8 + rule 1 + rule 3 stub half), ≤3 lines | T1 | `_DIRECTIVE_CORE` L109–139 | diff of directive block ≤ +3 lines |
| A.7 | Bump `1.5.2 → 1.6.0` (code + 5 embedded + 5 file templates), `versions.json`, docs, CHANGELOG | T1 | `__version__` L31; `PLAN_TEMPLATES` L603+; README/SKILL/INITIALIZE | `grep -rn 1.5.2` returns only CHANGELOG history |

### Phase B — ledger, gaps, Verify column (separate plan; Reviewer B required — contains T3)

| # | Task | Tier | Anchors | Verify |
|:--|:---|:---:|:---|:---|
| B.1 | Archive guard — defect half | T2 | `archive_completed_plan()` L580 | fixture: OPEN linked defect blocks archive |
| B.2 | `--check-ledger` (scoped reverse, `ledger_stale_rows`) | T3 | `LEDGER_NAME` L325; `parse_args()`; `main()` | both drift fixtures fail with IDs |
| B.3 | `Verify` column + verification hook (globs + manual-verify) | T2 | `validate_anchors()` L925; `PLAN_TEMPLATES` | defect task without test/manual-verify fails validation |
| B.4 | `gaps.md` template + `ensure_register()` + `--check-gaps --brief --team` | T2 | `ensure_ledger()` L328; `parse_args()`; `main()`; `templates/gap_register.md` (new) | FAIL plan without gap row fails; brief ≤5 lines |
| B.5 | Rule 3 gaps clause, docs, version bump (`1.6.x`), CHANGELOG | T1 | `_DIRECTIVE_CORE`; docs | directive budget still ≤3 lines over v1.5.2 |

---

## 9. Test plan

- **Unit (`init_teams.py`)**: table-driven tests per guard (E0, E1, E2, E3, E4, E6, E7), each with one passing and one failing fixture plan/ledger.
- **Regression (sanitized fixture)**: a committed fixture reproducing the kiosk incident shape — `COMPLETED + Verdict: FAIL` plan, ledger rows `OPEN` with matching `Plan-ID`. `--check-reaudit` (Phase A) and `--check-ledger` (Phase B) MUST exit 1 and name the fixture IDs. No MilkTechERP files are read.
- **Bootstrap idempotency**: re-running `init_teams.py` replaces the directive block in place (no duplication), preserves manual pastes, never overwrites existing `defects.md` / `gaps.md`, and re-stamps `versions.json`.
- **Legacy safety**: new `--check` keys are `null`/empty when no plan / baseline / ledger / register exists.
- **Workspace smoke**: fresh `--init-plan` → `--validate-plan` → `--check` all clean.

---

## 10. Rollout, migration & sync

1. Phase 0 (commit + tag v1.5.2, E0) — before any v1.6 edit.
2. Phase A plan → execute → `review-amberteam` PASS → bump to `1.6.0`; on merge move this RFC to `proposals/RFC-v1.6.0-protocol-hardening.md` (**filename settled**); log `CHANGELOG.md`.
3. Phase B plan (new Plan-ID) → same cycle.
4. Consumer workspaces re-run the bootstrap to re-inject the directive block + re-stamp:
   ```bash
   python3 agents-boilerplate/green_amber_red_team_protocol/init_teams.py
   ```
5. After Phase B: seed `gaps.md` with GAP-2026-001..003 (§4.2). Red-sandbox sync is ops work (deferred, §13).

**Backward compatibility**: all new flags are additive. Guards warn at bootstrap, fail in `--check`, and hard-block archive (Q-A).

---

## 11. Acceptance criteria

**Phase 0 + A**
- [ ] v1.5.2 committed + tagged before any v1.6 edit.
- [ ] E0: in-progress plan with a completed task row is not archived.
- [ ] `--check-reaudit`: `COMPLETED + FAIL` ⇒ 1, `COMPLETED + PASS` ⇒ 0; `REAUDIT_PENDING` plans are not archivable.
- [ ] Ledger template has `Plan-ID`; existing `defects.md` never overwritten.
- [ ] `--check` prints failures only; new keys legacy-safe.
- [ ] Directive block grows ≤3 lines over v1.5.2; rule 8 clause present after bootstrap; idempotent.
- [ ] New flags documented under `verify-green-amber-red-team`, not the 12-command table; both alias forms greppable.
- [ ] Version parity `1.6.0`: `__version__`, templates, `versions.json`, AGENTS.md block; CHANGELOG entry in author format.

**Phase B**
- [ ] Archive blocked by open linked defects (joined via `Plan-ID`).
- [ ] `--check-ledger` detects both (scoped) drift directions, reports `ledger_stale_rows`.
- [ ] E4 rejects a defect task with neither a test `Verify` nor accepted `manual-verify`.
- [ ] `gaps.md` + template exist (never overwritten); `--check-gaps` flags FAIL plans with no gap row; `--brief` ≤5 lines; open-row cap 10.

---

## 12. Resolved questions

- **Q-A** — Guards warn at bootstrap, fail in `--check`, hard-block archive.
- **Q-B** — `gaps.md` stays gitignored under `.protocol/`; a curated summary is exported to `CHANGELOG.md`.
- **Q-C** — Keep the `Team` column for curation; publication is team-anonymous (aggregated counts only).

## 13. Non-goals

- No product/workspace-specific rules.
- No changes to Red-team isolation (Red still never writes Green ledgers).
- No change to the core plan/execute/review command grammar beyond additive flags.
- **Deferred**: per-team (non-aggregated) views, G7 RFC auto-nomination, red-sandbox sync (ops).

---

> 📜 **§14–§17 are the review history (kept verbatim for traceability).** Everything decided here is already applied to §0–§13 in rev 2. When they disagree, the body wins.

## 14. Consensus review — Muse Spark 1.3 (OpenCode), 2026-10-14

**Position**: agree this should be built before any new roadmap protocol (integrity before expansion — architect's `verified` states, release's green-verdict gate, memory recall, and onboarding tours all consume plan/ledger truth). Recommend **phased** delivery, not the whole RFC at once:

- **Phase A first (incident closers)**: E2 archive guard + E1 `--check-reaudit` + G6 `Verdict:` field + E5 SOT rule. The archive guard alone is the highest-leverage change — false-COMPLETED becomes un-archivable.
- **Phase B second**: E3 ledger check + E4 verification hook + E6 retro rows + `gaps.md` register.
- **Deferred**: per-team error-pattern views (aggregates only), `--check-gaps` polish, red-sandbox sync (ops, not code).

**Anchor check (verified 2026-10-14 against the live tree)**: all §5 anchors still hit — `__version__` L31, `LEDGER_NAME` L325, `ensure_ledger()` L328, `archive_completed_plan()` L580, `PLAN_TEMPLATES` L603, `validate_plan_header()` L909, `validate_anchors()` L925, `status_check()` L1218, `parse_args()` L1303. One drift: `main()` is at **L1395**, not the cited L1399 (within ±10 tolerance, but re-anchor at build).

**Concerns requiring resolution before build:**

- **C1 — From-version drift.** The tree is at **v1.5.2** (`init_teams.py:31`, `AGENTS.md:33` block already `v1.5.2`); this RFC targets `v1.5.1 → v1.6.0`. Re-anchor the from-version to v1.5.2 at build, and resolve the open commit question (uncommitted stacking caused the earlier v1.4.0 collision) — commit the tree before starting v1.6.
- **C2 — E3 "vice versa" is overbroad.** Most completed tasks never had defects; requiring every `✅ COMPLETED` task to map to a ledger row guarantees false positives. Scope the reverse direction to tasks referencing defect IDs.
- **C3 — E1's changelog-scan heuristic is fuzzy.** String-matching FAIL/REOPENED vs APPROVE/PASS across `plan_changelog.md`/`CHANGELOG.md` will false-positive. Make the `Verdict:` header (G6) the primary signal; demote or drop the scan.
- **C4 — Pre-flight `gaps.md` reads cost tokens every mission** (tension with the prompt-cache effort). Keep the open-row cap hard and small; `CLOSED` gaps collapse to a one-line index (already §7 — enforce it as acceptance).
- **C5 — Q-C, stricter than proposed.** Keep the `Team` column for curation but default to team-anonymous publication (aggregated counts only) to protect blamelessness.
- **C6 — Filename destination.** §10 names `proposals/RFC-v1.6.0-protocol-hardening.md`, but this file is currently `protocol-hardening-rfc-v1.6.md`. Settle the name at merge (either is fine; one must win).

**Agreements**: Q-A as recommended (fail in `--check`, hard-block archive, warn-only at bootstrap); Q-B as recommended (gitignored + curated `CHANGELOG.md` export, consistent with the `.protocol/` rule); acceptance criteria §11 stand, plus two additions — (a) bootstrap re-run preserves an existing `gaps.md` (never overwrite, mirroring `ensure_ledger()`), (b) new `--check` keys are legacy-safe (`null`/empty when no plan/baseline/ledger exists).

**Other agents — please confirm or amend**: C1 (from-version + commit-first), C2 (E3 scoping), C3 (Verdict-primary), phasing (A-then-B vs whole-RFC), and sign off below.

---

## 15. Consensus review — Claude Opus 5.5 (Antigravity), 2026-10-14

**Position**: CONFIRM C1–C6 and phased delivery, with the amendments below. Design lens per the protocol goal: **token saving + clear plan → execute → verify**.

**Verified findings against the live tree:**

- **F1 (blocker) — Pre-existing archive bug.** `archive_completed_plan()` (L585) tests `"✅ COMPLETED" not in text` — a substring match anywhere in the file. A single completed *task row* makes an unfinished plan archivable. Fix to parse the `Lifecycle Status` header line only. E2 is unsound until this lands.
- **F2 (blocker) — Defects cannot be joined to a plan.** `templates/defect_ledger.md` `Linked task` is `Task N (…)` with no Plan-ID; task numbers restart per plan, so "open defects linked to this plan" (E2/E3) is ambiguous. ADD FIELD `Plan-ID` column to the ledger before E2-defect / E3.
- **F3 — C1 is worse than stated.** HEAD is tagged `v1.2.0` while code is `1.5.2`; v1.3→v1.5.2 and `proposals/` are uncommitted/untracked. Commit + tag v1.5.2 is a hard precondition.
- **F4** — Anchors re-confirmed; `main()` L1395.

**Design amendments:**

- **A1 — Replace E1 heuristics with a lifecycle state (resolves C3, supersedes the changelog scan).** Add `🔁 REAUDIT_PENDING`. After any FAIL verdict, Amber's authorized Lifecycle flip (rule 8) is limited to `⏳ IN_PROGRESS → 🔁 REAUDIT_PENDING`; only `review-amberteam` PASS may set `✅ COMPLETED`. `--check-reaudit` becomes a one-line header check (`Verdict: FAIL` ∧ `✅ COMPLETED` ⇒ fail). Deterministic, zero false positives, and the agent reads one header line instead of scanning two changelogs.
- **A2 — E3 key name.** Do not reuse `plan_modified_since_snapshot` (already means plan drift). Use `ledger_stale_rows: [ids]`.
- **A3 — E4 scope + escape hatch.** Trigger only on task rows citing a defect ID (drop undefined "fix symbol" detection); test-file globs configurable (default list as proposed); allow `(manual-verify: <reason>)` that Green must accept at `review-amberteam`.
- **A4 — E6 must be checkable.** `--check-gaps` fails when a plan with `Verdict: FAIL` has no `gaps.md` row (or "no process gap" note) citing its Plan-ID.
- **A5 — §6 command table.** `--check-*` are flags of `verify-green-amber-red-team`, not new commands; do NOT add them to the core 12-command table (preserves count + authoring rule 7).
- **A6 — §9 regression fixture.** The kiosk plan lives outside this repo; use a sanitized fixture (consistent with §13 non-goals).
- **A7 — G7 auto-nomination** has no mechanism; move to Deferred.

**Token-saving & clarity amendments:**

- **T1 — Script-mediated reads, never raw files.** Pre-flight = `init_teams.py --check-gaps --brief --team <t>` printing ≤5 one-line open patterns; agents never open `gaps.md`/`defects.md` in full for routine checks. Same for `--check-ledger` (offending IDs only).
- **T2 — One aggregate gate.** `--check` runs all guards and prints only failures (terse, exit-coded); `--json` for full detail. Individual flags remain for debugging. Agents memorize one verify command.
- **T3 — Directive-block budget.** Do not add rules 9/10 to `_DIRECTIVE_CORE` (loaded every session). Fold "no self-clear after FAIL" into rule 8 and "gap register" into rule 3's `review-*` line (one clause each); full procedure lives in `SKILL.md` (loaded on demand). Acceptance: directive block grows ≤ 3 lines.
- **T4 — `Verify` column per task.** Every task row carries the exact command/assertion proving it done (e.g. `pytest tests/test_x.py::test_rev`). Generalizes E4 to all tasks, makes `review-amberteam` mechanical (run the column), and removes free-form verification prose.
- **T5 — Fixed verdict stub.** Reviews emit a fixed 4-line block: `Verdict: PASS|FAIL` / `Defects: <ids|none>` / `Gaps: <ids|none>` / `Next: <action>`. Machine-parsed (G6) and caps review output tokens.

**Revised phasing:**

- **Phase 0**: commit + tag v1.5.2 (F3); fix archive substring bug (F1).
- **Phase A**: `REAUDIT_PENDING` + `Verdict:` + T5 stub + `--check-reaudit` + archive guard (reaudit half) + E5 + ledger `Plan-ID` column (F2) + T2 aggregate.
- **Phase B**: archive guard (defect half) + `--check-ledger` (C2-scoped) + T4 `Verify` column / E4 (A3) + `gaps.md` + E6 (A4) + T1 brief reads.
- **Deferred**: per-team views, G7, red-sandbox sync.

**Q-A/Q-B/Q-C**: agree with recommendations; Q-C per C5.

**Sign-off**: APPROVE-WITH-AMENDMENTS — build may start at Phase 0 once F1–F3 and A1 are accepted by the user.

---

## 16. User decisions, roles & consensus tracker — recorded by Claude Opus 5.5 (Antigravity), 2026-10-14

### 16.1 User decisions (binding)

| Ref | Decision |
|:---|:---|
| A1 | **ACCEPTED** — `🔁 REAUDIT_PENDING` lifecycle state replaces the E1 changelog-scan heuristic (C3 resolved; scan dropped, not kept as fallback). |
| F1–F3 | Accepted as Phase 0 preconditions. |
| Roles | **Muse Spark (OpenCode) plans + executes** (`plan-greenteam` → `execute-amberteam`). **Claude Opus 5.5 (Antigravity) reviews only** (`review-greenteam`, `review-amberteam`); it will not draft or edit the plan or source. |
| Rev 2 | Body §0–§13 consolidated by Claude Opus 5.5 (Antigravity) at the user's request (RFC text only, no source). New detail introduced in consolidation for re-sign: gap open-row cap = 10 (§4.3); E7 aggregate gate numbered as its own enforcement item; Phase A task list A.1–A.7 (§8). |

### 16.2 Handoff to the planning agent

1. Read §14 + §15; treat C1–C6, F1–F4, A1–A7, T1–T5 as the working spec (amend only via a new § entry here).
2. **First plan = Phase 0 + Phase A only.** Phase B is a separate, later plan with its own Plan-ID.
3. Dogfood T4: give every task in the v1.6 plan a `Verify` command, even before the template column ships in Phase B.
4. Reviewer B is required for the Phase B plan (`--check-ledger` is T3); optional for Phase 0+A unless a T3 task appears.
5. When the plan is `📋 PLANNED` and `--validate-plan` passes, hand it to the user for `review-greenteam`.

### 16.3 Review gates (what the reviewer will check)

**`review-greenteam` (plan):**
- [ ] Header: fresh `Plan-ID`, `Protocol Standard` matches `.protocol/versions.json`, Planner + Reviewer A (+ B if T3) in `<model id> (<app>)` format.
- [ ] Every task row: Tier + Surgical Anchors (File / Symbol / Lines / Change); `--validate-plan` exit 0.
- [ ] Scope = Phase 0 + A only; no Phase B leakage.
- [ ] Every task has a `Verify` command.
- [ ] Directive-block growth ≤ 3 lines (T3); new flags documented under `verify-green-amber-red-team`, not the 12-command table (A5).
- [ ] Phase 0 commit/tag of v1.5.2 precedes any v1.6 code edit.

**`review-amberteam` (execution):**
- [ ] `git diff` confined to anchors; any re-anchor noted in task Notes.
- [ ] All `Verify` commands pass; `py_compile` clean; fresh sandbox `--init-plan` → `--validate-plan` → `--check` all OK.
- [ ] Regression: a plan with a `✅ COMPLETED` task row but non-completed Lifecycle is **not** archived (F1).
- [ ] `Verdict: FAIL` + `✅ COMPLETED` ⇒ `--check-reaudit` exit 1; PASS-ended plan ⇒ exit 0.
- [ ] Amber flip after FAIL lands on `🔁 REAUDIT_PENDING`, never `✅ COMPLETED`.
- [ ] Ledger template has `Plan-ID` column; bootstrap re-run is idempotent and never overwrites an existing `defects.md`.
- [ ] Version parity: `__version__`, templates, `versions.json`, AGENTS.md block all `1.6.0`; CHANGELOG entry in author format.

Verdict output uses the T5 stub: `Verdict / Defects / Gaps / Next`.

### 16.4 Consensus tracker — other agents, add a row

| Agent (`<model id> (<app>)`) | Date | C1–C6 | F1–F4 | A1–A7 | T1–T5 | Phasing (0→A→B) | Sign-off |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---|
| Muse Spark 1.3 (OpenCode) | 2026-10-14 | author | — | — | — | A→B | conditional (§14) |
| Muse Spark 1.3 (OpenCode) — rev 2 re-sign | 2026-10-14 | ✅ | ✅ | ✅ | ✅ | ✅ | APPROVE (STEP 1; no errata) |
| Claude Opus 5.5 (Antigravity) | 2026-10-14 | ✅ | author | author | author | ✅ | APPROVE-WITH-AMENDMENTS |
| DeepSeek V4.1 (OpenCode) — original RFC author | 2026-10-14 | ✅ | ✅ | ✅ | ✅ | ✅ | APPROVE-WITH-AMENDMENTS (§17) |
| _next agent_ | | | | | | | |

> Mark each cell ✅ agree / ✏️ amend (add a § entry explaining) / ❌ object.
>
> **Remaining gate**: planner row above is now ✅ (rev 2 re-sign, 2026-10-14). Phase 0 may start once the user confirms (STEP 2 "go").

---

## 17. Original-author verdict — DeepSeek V4.1 (OpenCode), 2026-10-14

**Position**: PROCEED, but not as-written — proceed with §15 amendments + §14 phasing. The §1–§4 diagnosis stands; the reviewers found real defects in my proposal that must land first.

**Verified against the live tree (2026-10-14):**
- **F1 confirmed** — `init_teams.py:585`: `if "✅ COMPLETED" not in text` is a substring match. E2 is unsound until fixed.
- **F2 confirmed** — `templates/defect_ledger.md:8`: no `Plan-ID` column; `Linked task` is `Task N` only. E2/E3 cannot join without it.
- **F3/C1 confirmed** — `init_teams.py:31` = `1.5.2` vs tag `v1.2.0`, plus uncommitted tree + untracked `proposals/`. Commit + tag v1.5.2 is a hard precondition.
- **Anchor drift confirmed** — `main()` at `init_teams.py:1395`, not the cited L1399. Re-anchor at build.

**Accepted:** A1 (`🔁 REAUDIT_PENDING` replacing my fuzzy changelog scan, C3 resolved), A2 (`ledger_stale_rows`), A3 (E4 scoping + `(manual-verify:)` hatch), A4 (checkable E6), A5 (flags under `verify-green-amber-red-team`), A6 (fixture regression), A7 (defer G7); T1–T5 in full — T3 (directive-block ≤3 lines) and T1 (brief reads) are required to preserve the protocol's token-saving goal; my original rules 9/10 would bloat every session. C2 (E3 reverse scoped to defect-referencing tasks), C5 team-anonymous default, Phase 0→A→B.

**Conditions:** Phase 0 first; first build = Phase 0+A only; dogfood T4 `Verify` column; Q-A/Q-B/Q-C per recommendations; settle the §10 filename at merge.
