# 🚦 Traffic-Light Teaming Protocol Initialization Guide

> **Quick Start**: In any new repo, copy the `traffic_light_protocol/` folder and run:
> ```bash
> python3 traffic_light_protocol/init_teams.py
> ```
> Then tell your AI assistant: *"Read `traffic_light_protocol/TRAFFIC_LIGHT_PROTOCOL.md` and set up the teams."*

This guide provides a standardized instruction set for any AI coding assistant to bootstrap the **Traffic-Light Multi-Agent Teaming Protocol (Green / Amber / Red)** into any codebase or workspace.

---

## 🧭 Why Traffic Light?

| Signal | Color / Team | Functional Persona | Operational Meaning |
|:---|:---|:---|:---|
| 🟢 | **Green Team** | **Architect / Planner** | *"Green = Go Plan"* — Evaluates specs, maps affected files, drafts `plan.md`, and audits code. **Touches NO production code.** |
| 🟠 | **Amber Team** | **Developer / Executor** | *"Amber = Caution / In-Progress"* — Inspects the plan, confirms with user, writes code, runs tests, and logs task states. |
| 🔴 | **Red Team** | **Independent QA / Auditor** | *"Red = Stop / Attack & Verify"* — Tests from an isolated sandbox or outside environment with zero developer bias. |

---

## 🛠️ Step-by-Step Initialization Protocol

### Step 1: Copy the Toolkit

Copy the `traffic_light_protocol/` folder into the target repository root:

```bash
cp -r /path/to/agents-boilerplate/traffic_light_protocol ./
```

### Step 2: Run the Bootstrap Script

```bash
# Green+amber side (plan workspace + redteam exchange skeleton)
python3 traffic_light_protocol/init_teams.py

# Red side (in the SEPARATE red workspace: exchange skeleton only, no plan dirs)
python3 traffic_light_protocol/init_teams.py --side red
```

This creates (green side):
- `.agent/protocol/traffic_light_workspace/` directory
- `.agent/protocol/traffic_light_workspace/archive/` subdirectory
- `.agent/protocol/traffic_light_workspace/README.md`
- `.protocol/redteam/` exchange skeleton (inbox/outbox + archives) + `config.yml` (`side: green`)
- Appends `.protocol/` to `.gitignore` (single line covers workspace + exchange)
- Appends Traffic-Light directives to `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, or `GEMINI.md` if present

Red side (`--side red`): only the `.protocol/redteam/` skeleton + `config.yml` (`side: red`) + brief/report templates (templates stay in the protocol copy). Commands refuse when run on the wrong side (each refusal names the correct workspace).

Use `--dry-run` to preview changes without writing:

```bash
python3 traffic_light_protocol/init_teams.py --dry-run
```

### Step 3: Seed an Initial Plan (Optional)

```bash
python3 traffic_light_protocol/init_teams.py --init-plan "Add user authentication" --template backend
```

Available templates: `generic`, `backend`, `frontend`, `mobile`, `devops`.

---

## 🚀 Command Reference (aliases accepted everywhere)

### `plan-greenteam <prompt>` (alias `plan-green`)
- **Role**: 🟢 Green Team
- Creates or overwrites `.agent/protocol/traffic_light_workspace/plan.md` with status `📋 PLANNED`. Repo-local only — NEVER `$HOME`, `~/.opencode/plan`, `/tmp`, or any path outside `<repo-root>/.protocol/`.
- Stamps a fresh `Plan-ID: <slug>-YYYYMMDD-HHMM` in the plan header (filename-derived, never reused).
- Auto-archives any existing `✅ COMPLETED` plan to `.agent/protocol/traffic_light_workspace/archive/plan_YYYYMMDD_HHMM.md`.
- Fallback (Q62-a): an existing `📋 PLANNED` or `⏳ IN_PROGRESS` plan is **auto-stashed** to `.agent/protocol/traffic_light_workspace/stash/plan_<plan-id>.md` (progress + surgical anchors preserved as-is) and the new plan starts fresh — announce the stashed Plan ID and the restore command (`plan-resume-greenteam <plan-id>`). Deliberate parking stays manual via `plan-stash-greenteam`.
- Mid-flight guard (Q64-a): if Amber is executing or a Red packet is open on the active plan, warn with both Plan IDs — *"Amber is executing `<active-id>`; start `<new-slug>` anyway? (confirm)"* — and require explicit confirmation before the stash-and-start.
- Lists exact affected files, effort estimates, and mandatory surgical anchors (file, symbol, lines, change) per task.
- **Does NOT modify source code.**

### `plan-stash-greenteam` (alias `stash-green`)
- **Role**: 🟢 Green Team
- Parks the active `plan.md` — whatever its status — to `.agent/protocol/traffic_light_workspace/stash/plan_<plan-id>.md`, preserving status, task checkboxes, progress, and surgical anchors verbatim. `plan.md` itself is removed (workspace returns to no-active-plan, not to a blank plan).
- Stash = unfinished plans only; completed plans keep going to `archive/`. `ls stash/` is the unfinished-plan count.
- Announce the Plan ID so user and agent reference the same plan from here on.

### `plan-resume-greenteam <plan-id>` (alias `resume-green`)
- **Role**: 🟢 Green Team
- Lists `.agent/protocol/traffic_light_workspace/stash/` when no ID is given (Plan ID + slug + timestamp + status line per entry) and restores the chosen file to `.agent/protocol/traffic_light_workspace/plan.md` with status and progress intact.
- Chain-safe: if a different unfinished plan is active, it stashes first (same fallback + mid-flight guard as `plan-greenteam`).
- Restoring a `✅ COMPLETED` plan from `archive/` is out of scope — completed plans stay done; rework starts as a new plan citing the old Plan ID.

### `review-greenteam` (alias `review-green`)
- **Role**: 🟢 Green Team — any agent or model playing planner (this is what keeps planning agent-agnostic across sessions and models).
- **Read-only phase**: agents MUST NOT edit `plan.md` or source files during `review-green`.
- QA-checks the plan: is it good or bad, revise or not?
- Anchor gate (mandatory): every task row — including verification/test tasks — MUST have a `**Task N:**` Surgical Anchors section (file, symbol, lines, change). Machine-check with `python3 traffic_light_protocol/init_teams.py --validate-plan .agent/protocol/traffic_light_workspace/plan.md` (exit 1 = REVISE). Also enforces: task-status consistency (COMPLETED/REAUDIT_PENDING lifecycle ⇒ all rows `[COMPLETED]`), premature-completion flag (COMPLETED + non-PASS verdict), glob-free File column, and CHANGELOG.md symbol exception.
- Pre-flight self-gate for `plan-greenteam`: before ending the turn, run `--validate-plan` and require exit 0; record pre-flight in task Notes (load applicable domain skill if present; repo-wide grep for added/renamed/removed keys, routes, symbols; anchor every consumer file). `generate_plan()` auto-logs creation.
- Header gate (warning): `Protocol Standard` must match `.protocol/versions.json`; attribution fields (`Planner`, `Reviewer A`) must be present.
- Second-opinion rule: plans with P1 defects or any T3 task require `Reviewer B` attribution before APPROVE.
- **APPROVE** → Amber may execute. **REVISE** → Green amends the plan, then re-reviews. Loop until APPROVE.

### `execute-amberteam` (alias `exec-amber`)
- **Role**: 🟠 Amber Team
- Reads `.agent/protocol/traffic_light_workspace/plan.md`.
- Evaluates dependencies and affected files.
- Uses Surgical Anchors as exact jump-points (file → symbol → lines) — no free-form file scanning.
- Stale anchors (path/symbol/lines drifted beyond ±10 or renamed): re-anchor the row with corrected values, note it in task Notes, Green re-checks at `review-amberteam`.
- Outputs a concise executive summary.
- **Asks user:** *"Should the agent proceed with executing the plan and its tasks?"* — the confirmation gate survives the rename; "execute" never means "skip approval".
- Upon confirmation, switches header to `⏳ IN_PROGRESS` and begins coding.
- On finish (initial pass or post-FAIL fix): set Lifecycle Status to `🔁 REAUDIT_PENDING` (never `✅ COMPLETED`) and mark every finished task row `[COMPLETED]`; only a `review-amberteam` PASS may set `✅ COMPLETED`.

### `review-amberteam` (alias `review-amber`)
- **Role**: 🟢 Green Team (Auditor)
- Runs when Amber Team finishes coding.
- Inspects `git diff`, static analysis, and unit tests.
- Runs every task's `Verify` command; a defect-citing task with no covering test anchor (and no accepted `(manual-verify:)` reason) fails the review.
- Re-checks any Amber re-anchored rows (corrected path/symbol/lines + Notes entry) before clearing.
- If clean: updates plan status to `✅ COMPLETED` and prompts user to dispatch Red Team.
- If defects found: flags tasks as `[ERROR]` or `[INCOMPLETE]` with remediation instructions.
- Every verdict is emitted as the 4-line stub (`Verdict: PASS|FAIL` / `Defects: <ids|none>` / `Gaps: <ids|none>` / `Next: <action>`); a missing stub fails the review.

### `send-redteam` (alias `send-red`)
- **Role**: 🟢 Green Team (audit-gate handoff)
- Runs after `review-amberteam` passes and the user confirms dispatching Red Team.
- If `redteam_enabled: false` in `.protocol/redteam/config.yml`: reply "red team is not available" and stop.
- Builds a timestamped packet `packet_green_YYYYMMDD_HHMM/` in this workspace's `.protocol/redteam/inbox/`: brief (stamped), artifacts, defect-report template, Plan-ID citation (so red findings map to the exact plan even after stash/resume cycles) + anchor file list (repo-relative paths per task, so the packet stays useful without source access), cross-ack of the previous packet done (or explicitly still-open).
- New packet per mission cycle; append only for same-cycle top-ups. Always inform the user either way.
- Delivery: `redteam_accessible: true` → copy to the red workspace's `.protocol/redteam/inbox/`; `false` → ask the user to carry it (brief stamps `return_to:` so the path is concrete).
- Amber Team stays out of the QA loop: the team that passed review hands off, the team that wrote the code does not.

### Plan Header, Attribution, and Mutation Authorization

Every `plan.md` MUST carry:
- `Protocol Standard: Traffic-Light Protocol vX.Y.Z` matching `.protocol/versions.json`.
- `Planner (Green Team): <model id> (<app>)`.
- `Reviewer A (Green Team): <model id> (<app>)`.
- `Reviewer B (Green Team): <model id> (<app>)` when the plan contains P1 defects or any T3 task.

Structural changes to `plan.md` may only be made by:
- `plan-greenteam` (new plan),
- `plan-greenteam --edit` / `--log-edit "MODEL: action"` (explicit edit — logged to `plan_changelog.md`, hash re-snapshotted), or
- human user direct edits.

Amber Team execution updates are authorized in place: task status cells, re-anchored lines + Notes entries, and Lifecycle/Active Task flips during `execute-amberteam` (log structural re-anchors via `--log-edit`). After any FAIL verdict Amber's Lifecycle flip is limited to `🔁 REAUDIT_PENDING`; only a `review-amberteam` PASS may set `✅ COMPLETED`.

Any other model mutation during read-only phases MUST halt and ask the user whether to revert, keep, or formally approve the change. `--check` reports `plan_modified_since_snapshot` for drift review.

### Red Team commands (own session, own workspace copy, `side: red`)

Red Team testing happens in an **isolated session** with zero developer bias. Red works only inside its own `.protocol/redteam/` folders and never touches source.

### `test-redteam` (alias `test-red`)
- **Role**: 🔴 Red Team
- Reads own `.protocol/redteam/inbox` latest packet, makes a test plan, runs black-box tests.
- Sequential dual-red (high-risk opt-in): B reads A's outbox findings from its own inbox copy, then tests adversarially against them too.

### `finish-redteam` (alias `finish-red`)
- **Role**: 🔴 Red Team
- Writes the verdict packet `packet_red_YYYYMMDD_HHMM/` to own `.protocol/redteam/outbox/`: filled defect report (PASS/FAIL + matrix), cross-ack of the inbound green packet done, author-tagged sections (append, never rewrite prior findings).
- Reachable workspace: Green pulls it at `review-redteam`. Air-gap: hand it to the carrier for `return_to:`.

### `recheck-redteam` (alias `recheck-red`)
- **Role**: 🔴 Red Team
- Reads own inbox + outbox, diffs inbox findings against the packet's open-defects snapshot (never duplicate an already-reported defect), then asks the user: plan a retest, or take other action? Never auto-starts a new test cycle.

### Defect ledger (`.agent/protocol/traffic_light_workspace/defects.md`, green side)

Single-writer-per-field, append-only history. **Red writes findings** — via defect reports only, never this file. **Green transcribes** findings here at `review-redteam` and owns every fix-lifecycle field (`ACKED → IN_FIX → FIXED → VERIFIED → CLOSED`, each stamped who + when + packet ref + Plan-ID). Linked-task cells cite the anchor for precision (`Task 2 (views.py::ViewSet L50–L90)`). Amber's fixes flip linked task rows; Green reconciles. Reopening a `CLOSED` defect creates a NEW row referencing the old ID. Template: `templates/defect_ledger.md`; created empty by init (never overwritten). Red-side visibility comes through per-packet open-defect snapshots — `recheck-redteam` diffs before reporting so sequential teams never duplicate. IDs: `BUG-YYYYMMDD-NNN` + severity.

### `review-redteam` (alias `review-red`)
- **Role**: 🟢 Green Team inspection (Red Team keeps no narrative control)
- Collects the report: reachable workspace → copy red `outbox` packet into green `outbox`; air-gap → user drops it there; validate the brief stamp on intake.
- Displays the defect remediation matrix and records the verdict (see below).
- Transcribes every finding into `defects.md` (`OPEN`, stamped found-by/at + packet ref) and reconciles Amber task rows on fix (`ACKED → IN_FIX → FIXED → VERIFIED → CLOSED`, every transition stamped).
- Then archives inbox + outbox packets to their `*-archive` folders (only acked-done packets; unacked → warn + ask).

### Red Team verdict handling

- **PASS** → plan stays `✅ COMPLETED`. Packets archived. Next `plan-greenteam` archives the plan normally.
- **FAIL** → Green Team reopens affected tasks as `[ERROR]` or `[INCOMPLETE]`, flips Lifecycle Status back to `⏳ IN_PROGRESS`, and hands to Amber Team for fixes. Amber fixes, `review-amberteam` re-audits, and the Red Team gate (`send-redteam` → tests → `finish-redteam` → `review-redteam`) re-runs.
- `✅ COMPLETED` means *implementation complete and Green-audited*; the Red Team gate is a separate verdict on top, never a silent second completion.

### `verify-green-amber-red-team` (no alias — always spelled out)
- **Role**: 🟢 Green Team drift audit. Convention checklist (no CLI yet):
- Verify Amber side: plan schema, directive blocks match boilerplate version, CLI `--check` green.
- Verify Red side: brief version vs templates, packet states (staged-undelivered, delivered-no-report + age, archived-complete), wrong-side evidence (wrong-infix packets), `config.yml` side/reachability sanity.
- Verify ledger: findings without IDs, transitions missing who/when/packet stamps, `FIXED`-but-never-`VERIFIED` aging, red-side ledger writes (forbidden — findings travel via reports only), linked tasks missing anchor refs.
- Verify anchors: `--check` reports `anchors_ok` (+ `anchors_violations`); `--validate-plan <path>` gates `review-greenteam`.
- Verify guards: `--check-reaudit <path>`, `--check-ledger [path]`, `--check-gaps [--brief --team <t>]` — all flags of `verify-green-amber-red-team`; failures-only text, full detail with `--json`.
- Present a drift matrix and ask the user (`Q1-a` style): realign? Realignment = re-issue brief, re-inject directives, archive orphans — only on approval.

### Red Team packet exchange (`.protocol/redteam/`)

Both sides carry this layout (created by `init_teams.py --side green|red`):

```
.protocol/redteam/
├── config.yml            # side: green|red, redteam_enabled, redteam_accessible,
│                         # redteam_path, return_to  (LOCAL values per workspace)
├── inbox/                # ACTIVE inbound packets
├── outbox/               # ACTIVE outbound packets
├── inbox-archive/        # acked-done packets
└── outbox-archive/       # acked-done packets
```

(Everything under `.protocol/` is gitignored by the single `.protocol/` line.)

* Active = in inbox/outbox; inactive = in archives. Latest packet = active mission.
* Isolation default: **isolated dir**; high-risk: **air-gap**; low-risk fast loops may share. Switchable in `config.yml`; documented per mission.
* Sequential dual-red: Green → A → user carries A-outbox → B inbox → B `recheck-redteam` → test → `finish-redteam` appends; either FAIL = FAIL (fail-closed, Green arbitrates).

---

## 💰 Cost & Model Tier Guidance (advisory)

The traffic-light cycle has an asymmetric token cost. Use this to pick who plans vs. reviews; model IDs are never hardcoded here — map roles to concrete models in your harness/router.

**Token shape (from real sessions):**
- `execute-amberteam` is **5–10× more token-heavy** than planning (edits 15+ files, runs lint/test loops, updates docs).
- `review-greenteam` re-reads **~90% of the same files** the planner read (anchors, line numbers, removed keys). Input tokens overlap heavily.

**Role guidance:**
- **`execute-amberteam` → lowest adequate model.** Biggest token sink; strong anchors make free/low-cost models reliable. Drop to a cheaper model unless anchors are stale/ambiguous.
- **`plan-greenteam` + `review-greenteam` → frontier/paid model** by default, **or** a free/low-cost model **only if** it records the pre-flight below. A missed touchpoint makes the paid reviewer pay for *review + full rewrite* (~1.3× baseline).
- **T3 architectural / multi-consumer plans → strong model runs `plan-greenteam` once and skip `review-greenteam`** (Workflow B, ~65–75%). Cheaper than fixing a broken free plan.
- **Routine T2 features → free planner + 1-turn APPROVE review** (Workflow C, ~45–55%).

**Pre-flight (planner records in task Notes before handoff):**
1. Load any applicable domain skill if one exists for the touched area; otherwise skip.
2. Grep all consumers of any key/field being removed or renamed.
3. `--validate-plan` exits 0.

`review-greenteam` emits a **soft warning** when pre-flight is unrecorded (no new exit code — advisory, not a gate).

**Anti-pattern (Workflow A, ~100% baseline):** free planner skips validation/grep → paid reviewer rewrites the whole plan. Avoid: this costs *more* paid tokens than the strong model planning once.

---

## 📋 Standard `.agent/protocol/traffic_light_workspace/plan.md` Template

When `plan-greenteam` creates a plan, it MUST follow this format:

```markdown
# [Feature / Fix Goal]
> **Lifecycle Status**: `📋 PLANNED`
> **Protocol Standard**: Traffic-Light Protocol vX.Y.Z
> **Planner (Green Team)**: <Agent Name> (Timestamp)
> **Reviewer A (Green Team)**: <model id> (<app>)
> **Executor (Amber Team)**: Pending
> **Verdict**: —
> **Active Task**: None
> **Plan-ID**: `<slug>-YYYYMMDD-HHMM`

## 1. Problem Context & Architectural Scope
[Brief explanation of the objective, constraints, and architecture]

## 2. Execution Sequence

| # | Task | Status | Who | Affected / Edited Files | Effort | Notes / Reason |
|:--|:---|:---:|:---:|:---|:---:|:---|
| 1 | [Task 1] | `[PLANNED]` | Amber Team | • `path/to/file` | ~10m | |
| 2 | [Task 2] | `[PLANNED]` | Amber Team | • `path/to/file` | ~10m | |
| 3 | Verification & Tests | `[PLANNED]` | Amber Team | • `path/to/tests` | ~10m | |

### 📐 Surgical Anchors
<!-- Mandatory per task — including verification/test tasks (anchored to their test files). File = repo-relative path (new files: full new path). Symbol = function/class/method (new files: `(new file)`). Lines = approximate range (new files: `L1–Ln (new)`). Change = INSERT | REPLACE | DELETE | ADD FIELD -->
**Task 1: [Task 1]**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `path/to/file` | `symbolName()` | L10–L25 | REPLACE | [Surgical edit reason] |

**Task 2: [Task 2]**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `path/to/file` | `AnotherSymbol` | L50–L75 | INSERT | [Surgical edit reason] |

**Task 3: Verification & Tests**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `path/to/tests` | `test_symbolName()` | L1–L30 | REPLACE | [Assert the Task 1–2 edits] |

Change types: `INSERT` = new code/file, `REPLACE` = modify in place, `DELETE` = remove code, `ADD FIELD` = schema/state/prop addition. Stale anchors (drifted beyond ±10 lines or renamed): Amber re-anchors the row + notes it; Green re-checks at `review-amberteam`. Validate with `--validate-plan <path>`; `--check` reports `anchors_ok`.

## 3. Verification Plan
[Exact commands to run to prove correctness]
```

---

## ✅ Initialization Verification Checklist

- [ ] Folder `.agent/protocol/traffic_light_workspace/` exists in project root.
- [ ] Subfolder `.agent/protocol/traffic_light_workspace/archive/` exists.
- [ ] Subfolder `.agent/protocol/traffic_light_workspace/stash/` exists (unfinished parked plans; `ls stash/` = unfinished count).
- [ ] `.gitignore` contains `.agent/protocol/traffic_light_workspace/`.
- [ ] `.agent/protocol/traffic_light_workspace/README.md` documents team personas and commands.
- [ ] Master agent directives reference the 12 commands + aliases: `plan-greenteam` (`plan-green`), `plan-stash-greenteam` (`stash-green`), `plan-resume-greenteam` (`resume-green`), `review-greenteam` (`review-green`), `execute-amberteam` (`exec-amber`), `review-amberteam` (`review-amber`), `send-redteam` (`send-red`), `verify-green-amber-red-team`, `review-redteam` (`review-red`), `test-redteam` (`test-red`), `finish-redteam` (`finish-red`), `recheck-redteam` (`recheck-red`).
- [ ] `.protocol/redteam/` skeleton exists with `config.yml` (`side:` stamped); all runtime gitignored via `.protocol/`.
- [ ] `defects.md` exists green-side (from template, never overwritten); every row stamped; no red-side ledger writes.
- [ ] `plan.md` tasks carry mandatory Surgical Anchors sub-sections (file, symbol, lines, change) — including verification tasks; `--validate-plan` passes and `--check` reports `anchors_ok: true`.

---

## 🤝 Coexistence with Session Handoff Rules

This protocol is **complementary** to per-session handoff rules (e.g., OpenCode's `handoff.md`).

- `handoff.md` preserves context when a single session is interrupted.
- `traffic_light_workspace` structures planning and execution across multiple agents and sessions.

Both can be active in the same workspace without conflict.

---

## 🔌 Existing-sandbox adapter note (e.g. ERP QA sandbox)

Sandboxes built before this standard keep their layout and triggers — the mission brief *declares* local equivalents instead of renaming working infrastructure:

| Standard field | ERP sandbox equivalent |
|:---|:---|
| `DEFECT_REPORT.md` verdict | `TEST_DEFECTS_REPORT.md` § verdict + `DEFECT_FIX_CHECKLIST.md` Bug rows |
| Defect ID `BUG-YYYYMMDD-NNN` | `BUG-2026-P*-*` hybrid IDs (map 1:1 at transcribe time) |
| Fix lifecycle states | Checklist `Status`: `❌ OPEN` → `⏳ FIXED`/`✅ VERIFIED` (+ `Fix Commit`) |
| `test-redteam` trigger | `amber-code` (new code ready for QA) |
| `recheck-redteam` trigger | `read-fix` / `verify-fix` / `check-fix` (re-test fixed bugs) |

Green transcribes ERP Bug rows into `defects.md` using the same who/when/packet stamps; ERP keeps its files.
