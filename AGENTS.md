# AGENTS.md — agents-boilerplate workspace

Agent directives for this boilerplate collection repo.

<!-- protocol-block:question v2.0.0 -->
### ❓ Concise Question Protocol (`question_protocol/`)

1. **Label every question**: conversation-scoped monotonic `Q1, Q2, ...` (never reuse mid-conversation; reset only on new conversation). Single questions still use `Q1`.
2. **Label every choice**: `Qn-a/b/c...` case-insensitive — including binary (`yes/no`, `a/b`, `agree/disagree`, `proceed/cancel`). Default to **inline options** for token efficiency: `Q5. Retry? (a/backoff b/fixed-3 c/none)`.
3. **Free-form override**: accept `Qn: <text>` / `Qn. <text>` / `Qn= <text>` as aliases. Multi-select: `Q1-a,c` or `Q1-a+c`. Skip: `Qn: skip` / `skip Qn`.
4. **Delta asks**: new questions full-text once; carried opens collapse to one line (`Q2. … → shown, SHOW Q2 for full text`). Max 4 open. Late answers by original number MUST resolve.
5. **Importance flags**: `Qn!` = must-answer (persists through skip + compaction); plain `Qn` = answer-or-let-die (auto-parks if skipped, still answerable by number). User controls: `Qn! : keep asking`, `Qn: drop` kills it.
6. **Long sessions**: at >99 closed questions, PROPOSE `Archive Q1-Q99 and re-baseline to Q1?` — only on approval (archived refs `E1-Q5`).
7. **Compaction**: persist `.agent/protocol/question_workspace/state.json`; on resume `next_id = max(state, transcript max + 1)`, announce recovery and re-list `!` opens in full (plain opens IDs-only).
<!-- /protocol-block:question -->

<!-- protocol-block:tier-routing v2.0.0 -->
### 🎚️ Tier Routing Protocol (`tier_routing_protocol/`)

1. **Tasks declare tiers, never model IDs**: `T1` trivial, `T2` standard, `T3` hard. Green Team stamps Tier per task-row in `plan.md`.
2. **Resolve at runtime**: `python3 tier_routing_protocol/resolve_model.py --tier <T> --tool <name> --task <id>`. Raw IDs live only in `routing.yaml` `aliases:`.
3. **Precedence (later wins, always logged)**: tier default → `--force-tier` → `MODEL_ROUTE_OVERRIDE` → task pin (`/pin-model <alias>`, auto-releases on `[COMPLETED]`, `/unpin` releases early). No session pin exists.
4. **Failover, never hard-fail**: dead IDs fall down `fallbacks:` chains with a loud warning.
5. **Freshness**: weekly dumb cron writes `.agent/protocol/tier_routing_workspace/heartbeat.json` (sole cron output, gitignored); drift triggers a pending proposal + `Q1-a` approval turn. Stale heartbeat (>10d) = unknown, check live.
<!-- /protocol-block:tier-routing -->

<!-- protocol-block:handoff v2.0.0 -->
### 🔄 Session Handoff Protocol (`.agent/protocol/handoff_workspace/`)

Manual triggers only: `/handoff-start` captures state (`handoff.py start`), `/handoff-resume` continues it (`handoff.py resume`), `done` archives. All files stay project-local and gitignored.
<!-- /protocol-block:handoff -->

### 📏 Boilerplate Authoring Rules (this repo)

1. **Folder naming**: spaces become `_`, always append `_protocol` (e.g. `handoff_protocol/`, `question_protocol/`, `tier_routing_protocol/`, `traffic_light_protocol/`). Never kebab-case, never bare names. All runtime state lives under `.agent/protocol/` (e.g. `.agent/protocol/traffic_light_workspace/`, `.agent/protocol/redteam/`) — unmistakably distinct from source folders by construction; one-letter differences are a defect.
2. **Listing order**: protocol-listing tables and sections are alphabetical by protocol folder name (handoff, question, tier, traffic_light). The traffic-light command table keeps its own owner→alphabetical rule — different table, different sort key.
3. **README benefit section**: every boilerplate README carries `## 💡 Why use this?` right after the intro — one-line benefit plus a `Without this protocol | With this protocol` comparison table.
4. **Runtime gitignore**: each bootstrap CLI ensures the single `.agent/protocol/` line at init (idempotent, skip-if-present, stale per-path lines pruned); source folders stay committed. Users opt out by deleting the line.
5. **Changelog**: every change logged in `CHANGELOG.md` reverse-chronological order; author MUST follow `<model id> (<app name>)` format (e.g. `Gemini 3.8 Flash (Antigravity)`, `Muse Spark (OpenCode)`); never rewrite history entries. Every entry MUST conclude with the MilkTechERP `#### 📍 Horizon & Next Actionable Tasks` block detailing 1. Immediate Next Step, 2. Unfinished Work, and 3. Open Defects.
6. **New protocols**: follow `NEW_PROTOCOL_CHECKLIST.md` before first commit.
7. **Custom command naming**: team-scoped commands use `<verb>-<team>` with a short alias (`plan-greenteam`/`plan-green`, `exec-amber`, `send-red`); protocol-wide commands use `<verb>-<protocol>` (`verify-green-amber-red-team`, no alias). Document both forms in the canonical alias table and cover both in verification greps.
8. **Migration from `green_amber_red_team_protocol`**: When upgrading legacy projects, rename the directory: `git mv green_amber_red_team_protocol traffic_light_protocol` (or `mv`), update references in `AGENTS.md` and `README.md`, and run `python3 traffic_light_protocol/init_teams.py` which automatically and non-destructively migrates `.agent/protocol/green_amber_red_workspace` to `.agent/protocol/traffic_light_workspace` and stamps `"traffic-light": "2.0.0"` in `versions.json`.

<!-- protocol-block:traffic-light v2.2.0 -->
### 🚦 Traffic-Light Team Collaboration Protocols

1. **Single Source of Truth**: All active implementation plans MUST live in `.agent/protocol/traffic_light_workspace/plan.md`. Every plan carries a `Plan-ID: <slug>-YYYYMMDD-HHMM` header (filename-derived, never reused) — cited in packets, defect rows, and stash listings so agent and user track the same plan. Repo-local only — NEVER `$HOME`, `~/.opencode/plan`, `/tmp`, or any path outside `<repo-root>/.agent/protocol/`. CWD at execution time IS the repo root; resolve all plan/packet paths relative to it. `defects.md` is status-authoritative; CHANGELOG entries are derived summaries citing the ledger row.
2. **Auto-Archiving**: Before creating a new plan via `plan-greenteam`, if the current plan is `✅ COMPLETED`, move it to `.agent/protocol/traffic_light_workspace/archive/plan_YYYYMMDD_HHMM.md`. If it is unfinished (`📋 PLANNED` / `⏳ IN_PROGRESS`), auto-stash it to `.agent/protocol/traffic_light_workspace/stash/plan_<plan-id>.md` instead — announce the Plan ID + restore command. Mid-flight work (Amber executing, Red packet open): warn with both Plan IDs and require explicit confirmation first.
3. **Core Shortcuts** (aliases accepted everywhere):
   - `plan-greenteam <prompt>` (`plan-green`): Green Team drafts a fresh `.agent/protocol/traffic_light_workspace/plan.md` (`📋 PLANNED`, fresh Plan-ID) detailing all affected files and surgical anchors. Touches NO source code. **Pre-flight self-gate (MANDATORY):** before ending the turn, run `init_teams.py --validate-plan .agent/protocol/traffic_light_workspace/plan.md` and require exit 0; record pre-flight in task Notes (load applicable domain skill if present; repo-wide grep for every added/renamed/removed key, route, or symbol; anchor every consumer file). `generate_plan()` auto-logs creation via `--log-edit`; do not hand off with violations.
   - `plan-stash-greenteam` (`stash-green`): Park the active plan to `stash/` (status + progress preserved verbatim); workspace returns to no-active-plan.
   - `plan-resume-greenteam <plan-id>` (`resume-green`): List `stash/` when no ID is given; restore the chosen plan to `plan.md` intact (a different active unfinished plan stashes first).
   - `review-greenteam` (`review-green`): Any agent/model playing planner QA-checks the plan (APPROVE → execute, REVISE → amend + re-review). Machine anchor validation (`--validate-plan`) must pass before APPROVE.
   - `execute-amberteam` (`exec-amber`): Amber Team inspects `.agent/protocol/traffic_light_workspace/plan.md`, summarizes it, and asks the user: *"Should the agent proceed with executing the plan and its tasks?"* On finish (initial pass or post-FAIL fix) Amber sets Lifecycle Status to `🔁 REAUDIT_PENDING` (never `✅ COMPLETED`) and marks every finished task row `[COMPLETED]`; only a `review-amberteam` PASS may set `✅ COMPLETED`.
   - `review-amberteam` (`review-amber`): Green Team audits Amber Team's git diff and automated tests before clearing completion. Every verdict is emitted as the 4-line stub (`Verdict` / `Defects` / `Gaps` / `Next`). FAIL ⇒ gaps.md row (or Gaps: none).
   - `send-redteam` (`send-red`): Green Team builds a timestamped packet in `.agent/protocol/redteam/inbox`, delivers it if the red workspace is reachable, else asks the user to carry it.
   - `review-redteam` (`review-red`): Green Team reads the defect report, records verdict PASS (stays `✅ COMPLETED`) or FAIL (reopen, back to `⏳ IN_PROGRESS`, Amber fixes, re-audit), then archives the packet.
   - `verify-green-amber-red-team`: Green Team audits configs, packets, versions, and plan anchors, then asks whether to realign.
   - Red Team (own session): `test-redteam` (`test-red`) plans + tests a packet; `finish-redteam` (`finish-red`) writes the outbox verdict; `recheck-redteam` (`recheck-red`) revisits inbox + outbox and asks what to do next.
4. **Packets**: `.agent/protocol/redteam/inbox|outbox` hold ACTIVE timestamped packets (`packet_green|red_YYYYMMDD_HHMM`); `*-archive` holds inactive ones. New packets cross-ack the previous packet done; only acked-done packets archive. `.agent/protocol/redteam/config.yml` declares `side:` (green|red), reachability, and the redteam kill switch.
5. **Surgical Anchors (Mandatory per Task)**: Every task row in `plan.md` MUST include a "Surgical Anchors" sub-section listing, for each edit point:
   - **File**: exact repo-relative path (new files: full new path)
   - **Symbol**: function / class / method / field name that will change. Use `(new symbol)` for new methods/classes and `(new file)` for new files.
   - **Lines**: approximate line range (±10 lines acceptable; new files: `L1–Ln (new)`)
   - **Change**: `INSERT` | `REPLACE` | `DELETE` | `ADD FIELD` — INSERT = new code/file/symbol, REPLACE = modify in place, DELETE = remove code, ADD FIELD = schema/state/prop addition
   Verification & test tasks anchor their test files like any other task. Green Team populates anchors during `plan-greenteam`; Amber Team uses them as exact jump-points — no free-form file scanning. Stale anchors (path/symbol/lines drifted beyond ±10 or renamed): Amber re-anchors the row with corrected values, notes it in task Notes, and Green re-checks at `review-amberteam`. Stash/resume/archive preserve anchors verbatim; `send-redteam` cites the Plan-ID + anchor file list in the packet.
6. **Plan Header & Attribution**: Every `plan.md` MUST carry:
   - `Protocol Standard: Traffic-Light Protocol vX.Y.Z` matching `.agent/protocol/versions.json`.
   - `Planner (Green Team): <model id> (<app>)`.
   - `Reviewer A (Green Team): <model id> (<app>)`.
   - `Reviewer B (Green Team): <model id> (<app>)` when the plan contains P1 defects or any T3 task.
7. **Read-Only Plan Mode**: `plan-greenteam` drafting and `review-greenteam` are strictly read-only. Agents MUST NOT edit `plan.md` or source files during these phases. Transition to mutable execution requires explicit user command `execute-amberteam` or `plan-greenteam --edit`.
 8. **Plan Mutation Authorization**: Structural changes to `plan.md` may only be made by `plan-greenteam` (new plan), `plan-greenteam --edit` / `--log-edit` (explicit edit, logged + re-snapshotted), or human edits. Amber Team execution updates are authorized in place: task status cells, re-anchored lines + Notes entries, and Lifecycle/Active Task flips during `execute-amberteam` (log structural re-anchors via `--log-edit`). After any FAIL verdict Amber's Lifecycle flip is limited to `🔁 REAUDIT_PENDING`; only a `review-amberteam` PASS may set `✅ COMPLETED`. Any other model mutation during read-only phases MUST halt execution and ask the user whether to revert, keep, or formally approve the change. All structural edits are logged to `.agent/protocol/traffic_light_workspace/plan_changelog.md` with timestamp and model ID; `--check` reports `plan_modified_since_snapshot` for drift review. Machine guard: `--check`/`--validate-plan` fail when a `✅ COMPLETED` or `🔁 REAUDIT_PENDING` Lifecycle coexists with any non-`[COMPLETED]` task row, and flag `premature_completion` when `✅ COMPLETED` coexists with a non-PASS verdict.
9. **Cost & Model-Tier Guidance (advisory)**: `execute-amberteam` is the biggest token sink — run it on the lowest adequate model (strong anchors make free/low-cost models reliable). `plan-greenteam` + `review-greenteam` re-read ~90% of the same files, so a missed touchpoint makes the paid reviewer pay for review + full rewrite (~1.3x). Before handoff, the planner (free or paid) MUST record a pre-flight in task Notes: (a) load any applicable domain skill if present, else skip; (b) grep all consumers of any removed/renamed key; (c) `--validate-plan` exits 0. `review-greenteam` emits a soft warning when pre-flight is unrecorded. For T3 architectural/multi-consumer plans, have the strong model run `plan-greenteam` once and skip `review-greenteam` (cheaper than fixing a broken plan). See `TRAFFIC_LIGHT_PROTOCOL.md` "Cost & Model Tier Guidance".
<!-- /protocol-block:traffic-light -->
