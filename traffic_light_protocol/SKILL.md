---
name: initialize-teams
description: Bootstraps the Traffic-Light Multi-Agent Teaming Protocol (Green Team Planner, Amber Team Executor, Red Team QA) in any repository or workspace. Use whenever the user asks to initialize, bootstrap, or set up green/amber/red teams, traffic light teaming, or agent collaboration workflows.
---

# Initialize Green, Amber, Red Teams Skill

Use this skill whenever the user says:
- *"Initialize green amber red teams"*
- *"Set up traffic light teaming method"*
- *"Bootstrap team workflow"*

---

## 🚦 Traffic-Light Teaming Protocol Overview (12 commands, aliases accepted)

| Color / Team | Role | Description | Core Commands |
|:---|:---|:---|:---|
| **🟢 Green Team** | **Architect / Planner** | Plans with surgical anchors, parks/resumes plans, QA-checks plans (any agent/model), audits implementation, bridges Red Team packets, triages verdicts, audits drift. **Touches NO production code.** | `plan-greenteam` (`plan-green`)<br>`plan-stash-greenteam` (`stash-green`)<br>`plan-resume-greenteam` (`resume-green`)<br>`review-greenteam` (`review-green`)<br>`review-amberteam` (`review-amber`)<br>`send-redteam` (`send-red`)<br>`review-redteam` (`review-red`)<br>`verify-green-amber-red-team` |
| **🟠 Amber Team** | **Developer / Implementer** | Confirms with user, writes code, runs tests, updates task statuses, fixes Red FAIL findings on re-open. | `execute-amberteam` (`exec-amber`) |
| **🔴 Red Team** | **Independent QA / Auditor** | Reads own `.protocol/redteam/inbox`, tests in an isolated sandbox, writes own `.protocol/redteam/outbox`. Never touches source. | `test-redteam` (`test-red`)<br>`finish-redteam` (`finish-red`)<br>`recheck-redteam` (`recheck-red`) |

---

## 🛠️ Autonomous Execution Steps

When invoked, the agent MUST execute these steps in order:

### Step 1: Locate the Toolkit

If the user has already copied the `traffic_light_protocol/` folder into the workspace, use it. Otherwise, create the equivalent structure manually.

### Step 2: Run the Bootstrap Script (Preferred Path)

If `traffic_light_protocol/init_teams.py` exists, run it deterministically:

```bash
# Green+amber side (default)
python3 traffic_light_protocol/init_teams.py

# Red side (separate workspace: exchange skeleton only)
python3 traffic_light_protocol/init_teams.py --side red
```

Useful flags:
- `--dry-run` to preview changes.
- `--force` to overwrite the generated README.
- `--init-plan "Title" --template backend` to seed an initial plan (green side).
- `--side green|red` to stamp `.agent/protocol/redteam/config.yml` (omitted: keep existing, default green).

### Step 3: Create Workspace Directory Structure (Fallback)

If the script is unavailable, create the directories manually:

```bash
mkdir -p .agent/protocol/traffic_light_workspace/archive .agent/protocol/traffic_light_workspace/stash
mkdir -p .agent/protocol/redteam/{inbox,outbox,inbox-archive,outbox-archive}
```

### Step 4: Ensure Workspace Gitignore

Prevent transient plans and packet contents from leaking into version control:

```bash
grep -qxF ".agent/protocol/" .gitignore 2>/dev/null || echo ".agent/protocol/" >> .gitignore
```

### Step 5: Create `.agent/protocol/traffic_light_workspace/README.md`

Write the standard local reference file documenting team personas, commands, and lifecycle states.

### Step 6: Inject Directives into Master Rules

Inspect which agent directive files exist in the project (`AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `GEMINI.md`) and append the standard teaming directives without duplicating existing entries. If none exists, the bootstrap asks (Q1-a) to create `AGENTS.md` — same idempotency guarantees (`--yes` assumes yes for scripted installs).

---

## 📋 Required Directives to Inject

```markdown
### 🚦 Traffic-Light Team Collaboration Protocols

1. **Single Source of Truth**: All active implementation plans MUST live in `.agent/protocol/traffic_light_workspace/plan.md`. Every plan carries a `Plan-ID: <slug>-YYYYMMDD-HHMM` header (filename-derived, never reused) — cited in packets, defect rows, and stash listings so agent and user track the same plan. Repo-local only — NEVER `$HOME`, `~/.opencode/plan`, `/tmp`, or any path outside `<repo-root>/.agent/protocol/`. CWD at execution time IS the repo root; resolve all plan/packet paths relative to it.
2. **Auto-Archiving**: Before creating a new plan via `plan-greenteam`, if the current plan is `✅ COMPLETED`, move it to `.agent/protocol/traffic_light_workspace/archive/plan_YYYYMMDD_HHMM.md`. If it is unfinished (`📋 PLANNED` / `⏳ IN_PROGRESS`), auto-stash it to `.agent/protocol/traffic_light_workspace/stash/plan_<plan-id>.md` instead — announce the Plan ID + restore command. Mid-flight work (Amber executing, Red packet open): warn with both Plan IDs and require explicit confirmation first.
3. **Core Shortcuts** (aliases accepted everywhere):
   - `plan-greenteam <prompt>` (`plan-green`): Green Team drafts a fresh `.agent/protocol/traffic_light_workspace/plan.md` (`📋 PLANNED`, fresh Plan-ID) detailing all affected files and surgical anchors (every task incl. verification). Touches NO source code.
   - `plan-stash-greenteam` (`stash-green`): Park the active plan to `stash/` (status + progress + surgical anchors preserved verbatim); workspace returns to no-active-plan.
   - `plan-resume-greenteam <plan-id>` (`resume-green`): List `stash/` when no ID is given; restore the chosen plan to `plan.md` intact (anchors intact; a different active unfinished plan stashes first).
   - `review-greenteam` (`review-green`): Any planner QA-checks the plan (APPROVE → execute, REVISE → amend). Anchor gate: `init_teams.py --validate-plan <plan>` must pass (exit 0, incl. task-status + premature-completion guards).
   - `execute-amberteam` (`exec-amber`): Amber Team inspects `.agent/protocol/traffic_light_workspace/plan.md`, uses anchors as exact jump-points (no free-form scanning; stale anchors get re-anchored + noted), summarizes it, and asks user: *"Should the agent proceed with executing the plan and its tasks?"* On finish (initial or post-FAIL fix) sets Lifecycle to `🔁 REAUDIT_PENDING` (never `✅ COMPLETED`) and marks finished rows `[COMPLETED]`; only `review-amberteam` PASS may set `✅ COMPLETED`.
   - `review-amberteam` (`review-amber`): Green Team audits Amber Team's git diff and automated tests before clearing completion. FAIL ⇒ gaps.md row (or Gaps: none).
   - `send-redteam` (`send-red`): Green Team builds a timestamped packet, delivers if reachable, else asks the user to carry it.
   - `review-redteam` (`review-red`): Green Team records verdict PASS (done) or FAIL (reopen → fix → re-audit), transcribes findings into `defects.md` (`OPEN`, stamped, single-writer rule), then archives the packet.
   - `verify-green-amber-red-team`: Green Team audits configs, packets, versions, then asks whether to realign.
   - Red Team (own session): `test-redteam` (`test-red`), `finish-redteam` (`finish-red`), `recheck-redteam` (`recheck-red`).
4. **Packets**: `.agent/protocol/redteam/inbox|outbox` active (`packet_green|red_YYYYMMDD_HHMM`), archives inactive; cross-ack required; `.agent/protocol/redteam/config.yml` declares `side:` + reachability.
5. **Surgical Anchors (mandatory per task)**: Every task row in `plan.md` — including verification/test tasks — MUST include a "Surgical Anchors" sub-section (file, symbol, lines, change: `INSERT` | `REPLACE` | `DELETE` | `ADD FIELD`; new symbols: `(new symbol)`; new files: full new path, `(new file)`, `L1–Ln (new)`). Green Team populates anchors during `plan-greenteam`; Amber Team uses them as exact jump-points (no free-form scanning; stale anchors get re-anchored + noted, Green re-checks). Stash/resume/archive preserve anchors verbatim; `send-redteam` cites Plan-ID + anchor file list.
6. **Plan Header & Attribution**: Every `plan.md` MUST carry `Protocol Standard: Traffic-Light Protocol vX.Y.Z` matching `.agent/protocol/versions.json`, `Planner (Green Team):`, and `Reviewer A (Green Team):` headers. Add `Reviewer B` when the plan contains P1 defects or any T3 task.
7. **Read-Only Plan Mode**: `plan-greenteam` (drafting) and `review-greenteam` are strictly read-only. Agents MUST NOT edit `plan.md` or source files during these phases. Mutable execution requires `execute-amberteam` or explicit `plan-greenteam --edit`.
 8. **Plan Mutation Authorization**: Structural changes to `plan.md` only via `plan-greenteam`, `plan-greenteam --edit` / `--log-edit` (logged + re-snapshotted), or human edits. Amber execution updates authorized in place (status cells, re-anchors + Notes, Lifecycle/Active Task flips). Other mutations during read-only phases MUST halt and ask the user to revert/approve. Structural edits logged to `.agent/protocol/traffic_light_workspace/plan_changelog.md`; `--check` reports drift. Machine guard: `--check`/`--validate-plan` fail when a `✅ COMPLETED` or `🔁 REAUDIT_PENDING` Lifecycle coexists with any non-`[COMPLETED]` task row, and flag `premature_completion` when `✅ COMPLETED` coexists with a non-PASS verdict.
 9. **Cost & Model-Tier Guidance (advisory)**: `execute-amberteam` is the biggest token sink — run it on the lowest adequate model (strong anchors make free/low-cost models reliable). `plan-greenteam` + `review-greenteam` re-read ~90% of the same files, so a missed touchpoint makes the paid reviewer pay for review + full rewrite (~1.3x). Before handoff, the planner (free or paid) MUST record a pre-flight in task Notes: (a) load any applicable domain skill if present, else skip; (b) grep all consumers of any removed/renamed key; (c) `--validate-plan` exits 0. `review-greenteam` emits a soft warning when pre-flight is unrecorded. For T3 architectural/multi-consumer plans, have the strong model run `plan-greenteam` once and skip `review-greenteam` (cheaper than fixing a broken plan). See `TRAFFIC_LIGHT_PROTOCOL.md` "Cost & Model Tier Guidance".
```

---

## ✅ Completion Criteria

Before responding to the user, verify:
- [ ] `.agent/protocol/traffic_light_workspace/` exists (green side).
- [ ] `.agent/protocol/traffic_light_workspace/archive/` exists (green side).
- [ ] `.agent/protocol/traffic_light_workspace/stash/` exists (green side).
- [ ] `.gitignore` contains the single `.agent/protocol/` line.
- [ ] `.agent/protocol/redteam/` skeleton + `config.yml` (`side:` stamped) exist.
- [ ] `.agent/protocol/traffic_light_workspace/README.md` documents personas, commands, lifecycle, and read-only boundaries.
- [ ] At least one master agent directive file references the 12 Traffic-Light commands and v2.0.0 rules.
- [ ] `defects.md` exists green-side (from template, never overwritten); rows stamped; no red-side ledger writes.
- [ ] `plan.md` carries required header fields and every task has Surgical Anchors; `--validate-plan` passes (defect-citing tasks prove with a test `Verify` cell or accepted `manual-verify`).
- [ ] Reviews emit the 4-line verdict stub (`Verdict: PASS|FAIL` / `Defects: <ids|none>` / `Gaps: <ids|none>` / `Next: <action>`); a review without the stub is rejected and re-run.
- [ ] Pre-flight reads gap patterns via `--check-gaps --brief --team <t>` (at most 5 lines, never the full register); every FAIL verdict has a `gaps.md` row citing its Plan-ID (or a `Gaps: none` product-defect-only note); `--check-gaps` passes.
