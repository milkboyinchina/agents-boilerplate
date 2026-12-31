# Agent Coms Protocol (`.agents/coms/` + `.agents/plans/`)

Canonical protocol for agent-to-agent coordination and implementation planning
across **roles**, **sessions** (new or resumed), and **harnesses** (OpenCode,
Claude Code, Codex, subagents, CLI scripts, and human operators).

**Protocol version:** 1.3 (portable edition, based on the workspace-proven v1.3
2026-12-31) — adds the standardized **external AI channel (§11)**: pack-only
audit/review packets for external web AI, human relay, verbatim replies stored
as immutable comms messages in the thread folder, and the new controlled role
`external-auditor`. Carries v1.2 (2026-12-28) subagent single/multi-stream
execution and plan task division (§8), comms improvements (heartbeat/TTL
reclaim, write scope/locks metadata, self-approval ban, close checklist), and
**fail-closed explicit model declaration** for every subagent stream (§8.5).

This directory carries **coordination only** (intent, handoff deltas, verdicts,
blockers, locks). It is **never** a second copy of plans, code, or logs:

- Plans live in `.agents/plans/` (see §12)
- Test/benchmark artifacts live in the workspace evidence directory defined by
  its `AGENTS.md` (e.g., `results/` or `.agents/report/`)
- Code lives in git commits/branches
- Messages stay concise (**≤ 150 lines**); link artifacts by path/SHA.

**Workspace artifact map:** this protocol fixes only `.agents/coms/` (transport)
and `.agents/plans/` (plans). Each workspace's `AGENTS.md` maps its other
canonical artifacts — for example an evidence/report directory (`.agents/report/`
or `results/`), optional single-session handoff files (e.g. `.agents/handoff/`),
or a codebase map (e.g. `.agents/code-map/`). Messages point to those paths and
never duplicate their contents; a same-role rollover message may reference a
handoff file in the workspace handoff directory in addition to the 4-bullet
checkpoint.

**When to use vs. skip `.agents/coms/`:**
- **Use** for cross-session / cross-harness handoffs, independent reviews or
  audits, escalations/blockers, and exclusive resource work (locks).
- **Skip** for trivial 1-turn tasks, quick read-only questions, or
  self-contained single-session edits — do not open a thread when no handoff,
  review, or lock is needed.

---

## 1. Directory Layout

```text
.agents/
├── coms/
│   ├── PROTOCOL.md      # This file (read before using coms)
│   ├── templates/       # Starter templates (THREAD.md, message.md, lock.md, subagent-brief.md)
│   ├── active/          # Open threads: one folder per topic (<YYYYMMDD>-<NNN>-<slug>/);
│   │                    # thread may contain pack/ for external-AI packets (§11)
│   ├── locks/           # Exclusive resource leases (e.g., gpu.lock.md)
│   ├── broadcasts/      # Rare workspace-wide notices (e.g., branch freeze)
│   └── archive/         # Closed or superseded threads (moved whole-folder)
└── plans/
    ├── <slug>-YYYY-MM-DD.md   # Active plans (see §12)
    └── archive/               # Finished or rejected plans
```

Keep `active/` lean (target 1–5 live threads). Move finished or superseded
threads whole-folder from `active/<thread-id>/` to `archive/<thread-id>/`.

---

## 2. File Naming & Addressing

### Thread folder ID

```text
<YYYYMMDD>-<NNN>-<short-slug>
```

- `<YYYYMMDD>` is the **UTC** date the thread is opened.
- `<NNN>` is a zero-padded 3-digit sequence (`001`–`999`) scoped to that UTC
  date, assigned in thread-creation order so the operator can see step order
  across threads. Before opening a thread, scan both `active/` and `archive/`
  for `YYYYMMDD-*` and use `max(existing NNN) + 1` (or `001` if none); never
  reuse a number, even after a thread is archived.
- Legacy unnumbered thread folders keep their original IDs and are not
  retroactively renumbered; they do not consume a number. Legacy immutable
  messages also keep their original `thread:` frontmatter value.
- Thread folder IDs stay stable for the life of the thread; per-step ordering
  is carried by the message filename prefix below.

### Message filenames

Inside `active/<thread-id>/`, every message is an **immutable** file named:

```text
<YYYYMMDD>-<HHMMSS>-<NNN>Z-<from_role>-to-<to_role>-<type>.md
```

`<YYYYMMDD>-<HHMMSS>` is the **UTC** date/time of the message; `<NNN>` is a
zero-padded 3-digit **per-thread message step number** (`001`–`999`), assigned
in message-creation order within that thread so the operator can see which step
the thread is on; `Z` follows `<NNN>` as the UTC marker. Compute the next
number by counting existing message `.md` files in the thread folder (excluding
`THREAD.md`) and adding 1 (or `max(existing NNN) + 1` when numbered messages
exist); never reuse a number even if a message is superseded. Legacy messages
with other names keep their filenames and still count toward the next step
number. The message frontmatter `id` must match the filename stem including
the step number; `in_reply_to`/`supersedes` reference that `id`.

Examples:
- `20261211-140510-001Z-planner-to-coder-handoff.md`
- `20261211-143205-002Z-coder-to-tester-request.md`
- `20261211-144820-003Z-tester-to-coder-test-report.md`
- `20261211-150112-004Z-coder-to-reviewer-review-req.md`
- `20261211-152214-005Z-reviewer-to-human-escalation.md`
- `20261231-090000-001Z-planner-to-external-auditor-audit-req.md`
- `20261231-091500-002Z-external-auditor-to-planner-audit-result.md`

Rules:
- Always use **UTC** timestamps (`YYYYMMDD-HHMMSS-NNNZ`). Distinct `<NNN>`
  values keep same-second messages unique; the legacy `-2`, `-3` suffix is not
  needed for new messages.
- **Never edit or overwrite a sent message.** To correct or replace one, write a
  new message with `supersedes: <prior-message-id>`.
- **One baton-holder per message:** `<to_role>` in the filename and `to_role` in
  frontmatter must name the **single** role expected to act next. Put observers
  in `cc_roles: [...]` (FYI only; observers do not take the baton).

---

## 3. Controlled Roles & Message Types

### Roles (fixed vocabulary — do not invent ad-hoc names)

| Role | Scope |
|---|---|
| `planner` | Scopes tasks, owns `.agents/plans/`, defines acceptance criteria, assigns handoffs |
| `coder` | Edits code, shaders, scripts, configs; makes local commits |
| `executor` | Runs live ops, remote SSH actions, builds, service restarts |
| `tester` | Runs smoke tests, benchmarks, regression checks, validity gates |
| `reviewer` | Reviews code/config diffs for correctness, edge cases, style |
| `auditor` | Independent compliance, invariant, security, and policy audit |
| `researcher` | Read-only investigation (docs, upstream code, logs, hypotheses) |
| `external-auditor` | External web AI (no workspace access, pack-only, human-relayed) performing read-only audit/review/research requested by the planner; advisory only (§11) |
| `human` | Approval and escalation gate (pushes, destructive ops, deadlocks) |

### Message Types (`<type>`)

`handoff` | `request` | `response` | `review-req` | `review-result` |
`audit-req` | `audit-result` | `test-report` | `blocker` | `escalation` |
`claim` | `close`

### Message Status (`status`)

`action-required` | `fyi` | `approved` | `changes-requested` | `blocked` |
`resolved`

---

## 4. Schemas

Use the copy-ready files in `.agents/coms/templates/`:

- `templates/THREAD.md` — single mutable routing header per thread. Core
  fields: `status`, `parent_thread`, `next_actor`, `claimed_by`, `claimed_at`,
  `heartbeat_at`, `plan_ref`, `repo_ref`, `round`, `updated_at`. Optional
  fields: `stream_mode` (`single` default | `multi`), `stream_id`, `model`
  (exact `provider/model` required for subagent stream threads), `write_scope`,
  `resource_locks`, and the external-channel fields `channel` (`workspace`
  default | `external-web`), `external_service`, `pack_ref`, `pack_sha256`,
  `pack_manifest` (§11).
  If `THREAD.md` ever lags behind a message file, the latest timestamped
  message is the source of truth.
- `templates/message.md` — immutable message envelope. Key required fields:
  - `from_role` and `from_agent: <harness>/<model>/<session-id>` (identifies
    harness and session cleanly across systems); external web AI uses
    `channel: external-web` and, on the reply,
    `from_agent: external/<service>/<model-reported>` (§11)
  - `to_role` (single baton-holder) and `to_session`:
    - `any` — default; any session of `to_role` may pick it up
    - `new` — **fresh session required** (must be a different session than
      `from_agent`, never self-claimed; used for anti-bias reviews/audits and
      context rollovers)
    - `<session-id>` — pinned session (use only when strictly required)
  - `in_reply_to` and `supersedes` (lineage)
  - `lock_transfer` (optional; path like `locks/gpu.lock.md` only when a
    same-role rollover hands off an active lock mid-run)
  - `valid_for` (`repo`, `branch`, `commit`, `plan_version`) — **staleness guard**
  - `stream_mode` (`single` default | `multi`) and optional `stream_id` — ties
    the message to a subagent work stream (§8)
  - `model` — exact `provider/model` assignment for the target subagent stream
    (required on task briefs / subagent stream messages; no default, see §8.5).
    External AI messages declare the exact service + declared model
    (`model: <service>/<declared-model>`) and set `channel: external-web`,
    `external_service`, `access: pack-only`, `pack_ref`, `pack_sha256`, and
    `pack_manifest`; replies also record `model_reported`, `relayed_by: human`,
    `relay_timestamp`, `external_timestamp`, optional `conversation_ref`, and
    `verbatim: true` (§11).
- `templates/lock.md` — exclusive resource lease placed in `locks/<resource>.lock.md`
  with owner, harness/session, acquired UTC time, TTL, and release condition.
- `templates/subagent-brief.md` — planner→subagent task brief (scope, task
  IDs, stream mode/id, write scope, locks, acceptance criteria, stop-on-fail
  gates, evidence paths, report format). Use it for every delegated subagent
  work unit; replies follow the subagent report contract in §5 and §8.4.

---

## 5. Role Output Contracts

Avoid vague prose ("looks good", "fixed"). Each role must supply verifiable facts:

- **`planner` (`handoff`)**: `plan_ref` task ID, exact scope, out-of-scope
  boundaries, and measurable acceptance criteria; plus the plan's **Task
  division / execution streams** assignment (stream mode/id, write scope,
  locks, evidence paths, gates — §8.3).
- **Any subagent role (`coder` / `executor` / `tester` / `reviewer` /
  `auditor` / `researcher`)**: execute only the briefed scope; persist evidence
  incrementally under the briefed evidence path; return a concise structured
  report (completed vs remaining, commits/files/commands + exit codes, evidence
  paths, `PASS`/`FAIL`/`INCONCLUSIVE`, keep/revert/skip, ground-truth/restore
  state, blockers/open issues). Do not paste large logs; cite paths/hashes.
  Subagents must not spawn subagents unless the brief explicitly allows it.
- **`coder` (`review-req` / `request` / `response`)**: repo, branch, commit SHA,
  exact files touched, and which finding IDs (`F-01`, `F-02`) were addressed.
- **`reviewer` & `auditor` (`review-result` / `audit-result`)**: explicit
  verdict (`approved` or `changes-requested`), plus numbered findings (`F-01`,
  `F-02`, ...) classified as `BLOCKING` or `NON-BLOCKING`, with `file:line` and
  concrete pass criteria.
- **`external-auditor` (`audit-result` / `review-result` / `response`)**:
  external reply relayed and stored verbatim by the human; report the declared
  vs. reported model, UTC external timestamp, explicit verdict (`approved` or
  `changes-requested`), numbered findings (`F-01`, ...) tagged `BLOCKING` or
  `NON-BLOCKING`, answers to the numbered questions, and
  `UNVERIFIABLE_FROM_PACK` for missing evidence. Findings are pack-scoped and
  advisory until verified against workspace ground truth (§11).
- **`tester` & `executor` (`test-report`)**: exact commands executed, exit
  codes, artifact paths in the workspace evidence directory, explicit `PASS` / `FAIL` /
  `INCONCLUSIVE`, and restore/lock/temp state. Smoke tests must be labeled
  smoke tests (never reported as benchmarks).
- **`researcher` (`response`)**: separate verified facts (with file/commit/URL
  citations) from hypotheses.

---

## 6. Cross-Session & Cross-Harness Workflow (5 Steps)

Every agent — new session, resumed session, or different harness — follows this
sequence:

1. **Discover:**
   - Check `.agents/coms/locks/` for active resource leases.
   - Check `.agents/coms/broadcasts/` for active notices.
   - Scan `.agents/coms/active/*/THREAD.md` for `status: open` and
     `next_actor: <my_role>`.
   - Check the plan's **Task division / execution streams** section (§8.3) for
     your assigned stream mode (`single` default | `multi`), scope, and exact
     `model` assignment. In `single` mode only one subagent may be active at a
     time.
2. **Validate (Staleness & Ownership Gate):**
   - Read `THREAD.md` and the latest message(s) addressed to `<my_role>`.
   - Confirm `claimed_by` is `none` or stale past TTL (default **60 min**; check
     `heartbeat_at`/`claimed_at` — live subagents refresh `heartbeat_at` on
     long runs at least every 30 min or at task/phase boundaries).
   - Confirm no newer message already answered or superseded the request.
   - Verify `valid_for` (branch, commit SHA, plan version) still matches ground
     truth. If HEAD or the plan moved, **do not execute blindly** — emit a
     `blocker` message to the sender/planner asking to rebase.
   - **Model gate (§8.5):** confirm the stream/thread/brief declares an exact
     `provider/model` and that this session/harness can run it and matches it.
     If undeclared, ambiguous, unsupported, or mismatched: **do not claim or
     start**; emit `type: blocker`/`escalation` to `to_role: human`, set
     `THREAD.md` `status: waiting-human`, `next_actor: human`, and state the
     exact missing/mismatched model and harness. No silent fail/default.
3. **Claim:**
   - Update `THREAD.md`: set `claimed_by: <harness>/<model>/<session-id>`,
     `claimed_at: <UTC>`, and `heartbeat_at: <UTC>`.
   - If the task needs exclusive access to a shared resource (GPU runtime,
     service, device, model directory, branch/worktree), acquire
     `.agents/coms/locks/<resource>.lock.md` first. Never overlap an active
     unexpired lock. `stream_mode: multi` never permits overlapping exclusive
     hardware locks; hardware runs stay strictly serialized unless the user
     explicitly approves otherwise.
4. **Act & Hand Off:**
   - Perform work in the canonical workspace artifacts (code, plans, workspace evidence directory).
   - Persist evidence incrementally under the workspace evidence directory so a cancelled,
     rate-limited, or rolled-over run can resume from disk; refresh
     `THREAD.md` `heartbeat_at` at task/phase boundaries or at least every
     30 min during long runs.
   - Write a new immutable timestamped message (`<YYYYMMDD>-<HHMMSS>-<NNN>Z-...`
     per §2) addressed to the next role.
   - Update `THREAD.md`: set `next_actor` to the recipient, clear
     `claimed_by: none` / `claimed_at: null` / `heartbeat_at: null`, increment
     `round` (**except** on same-role session rollovers where
     `from_role == to_role` and `type: handoff` and `next_actor` remains that
     role), and refresh `repo_ref` and `updated_at`.
   - Subagents report to the planner/main session and may propose task
     statuses; only the planner/main session integrates results and marks plan
     tasks `DONE` unless the plan explicitly delegates that authority.
   - Delete any lock file in `.agents/coms/locks/` that you acquired (after
     restoring the leased resource to its prior state), unless explicitly
     handing it off via `lock_transfer` (§7).
5. **Close & Archive:**
   - When acceptance criteria are satisfied (`status: resolved` or `approved`),
     write `<YYYYMMDD>-<HHMMSS>-<NNN>Z-<role>-to-planner-close.md` (or
     `-to-human-close.md`) summarizing the outcome and artifact links (evidence
     paths, restore state, locks released/clean, temp files removed, open
     issues/follow-ups).
   - Set `THREAD.md` `status: closed`, `next_actor: none`, `claimed_by: none`,
     `claimed_at: null`, `heartbeat_at: null`.
   - Move the whole folder `active/<thread-id>/` → `archive/<thread-id>/`.

**Minimal human relay:** When a human relays a handoff between external sessions, give them only the message file path — do not repeat its contents as a long copy-paste prompt.

**External-AI threads (§11):** external web AI has no workspace access and never claims or heartbeats a thread; the planner opens the thread, the human relays the immutable `pack/` to a fresh web chat (`to_session: new`), and the planner records the reply verbatim as a new immutable message in the same thread before continuing the workflow.

**Batch when safe:** Prefer the largest safe sequential handoff (fewer relays and fewer stop/probe/restore cycles) provided every work unit still isolates one variable, keeps separate commits/evidence artifacts, enforces stop-on-fail gates, and leaves independent reviews/audits in a separate `to_session: new` thread.

---

## 7. Fresh Session Policy & Same-Role Rollovers

A fresh session (`to_session: new`) protects against **confirmation bias**,
**context staleness**, and **fixation**.

### When a new session is warranted

| Trigger | Policy | Why |
|---|---|---|
| **Independent review or audit** (`review-req`, `audit-req`) | **Required** (`to_session: new`) | Prevents self-review / confirmation bias from the session that wrote or argued for the change |
| **Context saturation or compaction** | **Required** | Eliminates stale assumptions, half-remembered diffs, and dropped constraints |
| **Major phase, branch, or hypothesis pivot** | **Recommended** | Stops discarded hypotheses or old phase state from bleeding into new work |
| **Tunnel vision / repeated failures** (after 2 dead ends) | **Recommended** | Breaks fixation while preserving a concise "already tried" list |
| **Cross-harness handoff** | **Required** | Cleanly transitions state between harnesses |

**When staying in the same session is fine:** tightly coupled follow-ups within
the same phase and clean context (e.g., applying 1–2 `BLOCKING` review fixes on
a diff just written, or completing remaining reps of one diagnostic).

### Same-role / session-rollover rules (`from_role == to_role`, `type: handoff`)

1. **Prevent self-pickup:** Set `to_session: new`. A session must **never**
   claim a message where `to_session: new` and `from_agent` matches itself.
2. **Do not increment `round`:** Session rollovers are continuations, not
   review/fix ping-pong cycles; keep `THREAD.md` `round` unchanged so the loop
   breaker (`round > 3`) is not falsely tripped.
3. **Required checkpoint payload:** Include 4 concise bullets in the message body:
   - **Completed vs. remaining** checklist
   - **Live state** (uncommitted diffs, services/PIDs, temp paths)
   - **Already tried / dead ends** (so the fresh session does not repeat them)
   - **Exact resume step** (first command or verification to run)
4. **Lock handling:** Prefer restoring clean state and deleting any lock before
   rolling over. If a live mid-run transfer is unavoidable, set
   `lock_transfer: locks/<resource>.lock.md` in frontmatter; the incoming
   session must immediately update `owner_agent`, `acquired_at`, and
   `expires_at` in the lock file upon claiming.
5. **Cold-start grounding:** Any fresh session claiming `to_session: new` must
   verify critical facts directly from ground truth (`git status`/`log`,
   `.agents/plans/`, workspace evidence directory, service/resource state) rather than trusting
   prior prose alone.

---

## 8. Subagent Execution Streams & Plan Task Division

The main session acts as **planner/integrator** and delegates concrete work
units to subagents. A **stream** is one sequential lane of delegated work
carried by one subagent at a time, executing one or more plan tasks in order.

### 8.1 Single-stream is the default (`stream_mode: single`)

- **Default:** every plan and every delegation uses **one active subagent at a
  time**. The planner waits for its structured report before launching the next
  task/stream.
- No parallel subagents while a writer/executor subagent is active; subagents
  must not spawn their own subagents unless the plan/brief explicitly allows
  it.
- This protects shared hardware/workspace state (resource locks, git worktree,
  generated binaries/artifacts, evidence directories) and avoids provider
  rate-limiting cancelling concurrent subagents.
- Single-stream still uses the rest of this protocol: one thread per
  cross-session/review/lock collaboration; plan task statuses are updated by
  the planner after validating the subagent report.

### 8.2 Multi-stream is exceptional and must be declared (`stream_mode: multi`)

Use multi-stream **only** when all of the following hold and the plan records
the rationale in its **Task division / execution streams** section:

1. **Independence:** tasks do not depend on each other's output; each stream has
   a disjoint, explicit `write_scope` (or is read-only).
2. **No shared exclusive resource:** no two streams touch the same GPU runtime,
   lock, benchmark host, service, model directory, or shared output file at the
   same time; shared locks (`locks/`) still serialize access and only one
   holder is allowed. Hardware/benchmark runs stay strictly one at a time
   unless the user explicitly approves otherwise.
3. **Isolation:** parallel writers use separate git worktrees/branches or
   separate files; parallel reviewers/auditors use separate child threads with
   `to_session: new`.
4. **Coordination cost is worth it:** fan-out reduces wall time (e.g.,
   independent read-only research/audit tracks, isolated worktree tasks) more
   than it adds in merge/comms overhead.
5. **Explicit model assignment for every lane:** the plan and each child thread
   / brief MUST declare the exact model (`provider/model`, plus variant/effort
   if applicable) for **every** multi-stream lane before launch (§8.5). Missing,
   ambiguous, or harness-incompatible models block the task start and escalate
   to the human; no default or inherited model is permitted.

Multi-stream mechanics follow §9 (one child thread per parallel stream, set
`parent_thread`, `stream_mode: multi`, `stream_id`, `model`, `write_scope`,
`resource_locks`; all child streams report back to the planner; fan-in
synthesis is blocked by any `BLOCKING` finding). If any condition is uncertain,
fall back to **single-stream**.

### 8.3 Required plan section — Task division / execution streams

Every plan in `.agents/plans/` MUST include a **Task division / execution
streams** section (near the task list / design) that specifies:

- `stream_mode: single` (default) or `stream_mode: multi` (with rationale).
- Stream/lane IDs (`S1`, `S2`, ...) and which plan task IDs/phases each lane
  executes, in order.
- Dependencies/ordering, handoff/fan-in point, and which tasks can be delegated
  to a subagent versus kept by the planner.
- **Model assignments:** exact `provider/model` (plus variant/effort if used)
  for every subagent stream lane — mandatory for every multi-stream lane and
  for every single-stream subagent brief; no implicit/default model is allowed
  (§8.5).
- Per-stream write scope / worktree/branch and required resource locks
  (`locks/<resource>.lock.md`).
- Evidence paths (workspace evidence directory, e.g. `results/raw/<dated-run>/...` or `.agents/report/...`), acceptance/stop-on-fail
  gates, and the required structured report back to the planner.
- For multi-stream: explicit independence proof, merge/integration order, and
  how shared writes are avoided/serialized.

If a plan lacks this section, the planner must add it before launching
subagents; the implicit default is `single` with tasks executed sequentially in
plan order. **However, model assignment is never implicitly defaulted:** if a
delegated subagent stream has no declared model, or its model is not valid for
the target harness/provider, the task must not start — emit a `blocker`/
`escalation` to `human` and wait for the human to declare the model (§8.5).
The planner remains the sole owner of plan status updates and final
integration; subagents report structured results and may propose statuses.

### 8.4 Subagent brief & report contract

- **Before launching a subagent**, give it a brief (template
  `templates/subagent-brief.md` or an equivalent message): plan path/version,
  task IDs, `stream_mode`/`stream_id`, **exact `model`**, scope and
  out-of-scope, ground truth (`git status`, commit/branch, current artifact
  hashes), invariants, required locks, evidence paths, stop-on-fail gates, and
  report format. Preflight the model against the harness; missing, unsupported,
  or mismatched model = hard stop + human escalation (§8.5).
- **During work**, the subagent persists results/evidence incrementally to
  the workspace evidence directory (so a cancelled/rate-limited/rolled-over run can resume from
  disk), respects all locks and restore/cleanup rules, and never edits another
  stream's files or another thread's messages.
- **On completion**, the subagent writes a concise structured report to the
  planner/main session and, when a coms thread exists, a new immutable message
  per §2. Required content: completed vs remaining, commits/files/commands and
  exit codes, evidence paths in the workspace evidence directory,
  `PASS`/`FAIL`/`INCONCLUSIVE`, keep/revert/skip, ground-truth/restore state
  (services, processes, locks, temp files), blockers and open issues. No large
  log paste; cite paths/hashes.
- **No self-approval:** a subagent never marks its own task `DONE`/`approved`
  or archives a thread/plan unless the plan explicitly delegates and the
  planner validates; independent review/audit still follows §7 (`to_session:
  new`).

### 8.5 Fail-closed model declaration (no default model)

- **Every subagent stream MUST declare its exact model** reference
  (`provider/model`, plus variant/effort/reasoning setting if used) in the
  plan's **Task division / execution streams** section, in the subagent brief,
  and in the stream `THREAD.md`/message `model` field. `stream_mode: multi`
  requires explicit model assignments for **all** lanes before launch.
- **No default / no inheritance:** never assume a default model, never inherit
  the main-session model, and never let a harness choose a subagent model when
  the plan/brief does not declare one. "Undeclared" is not permission to pick
  one — it is a blocking defect.
- **Fail-closed on missing or mismatched model:** if the model is undeclared,
  ambiguous, unsupported or wrong for the harness/provider, or the launched
  session's actual model does not match the declared model, **the task must not
  start**. Do not silently fail or fall back; emit a new immutable message to
  `to_role: human` (`type: blocker` or `escalation`, `status: blocked`), set
  `THREAD.md` `status: waiting-human`, `next_actor: human`, and state the exact
  missing/mismatched `provider/model`, harness, and required action.
- **Human declaration gate:** only the human may declare or correct the model.
  Record the human's declaration in the plan/thread (approver + UTC timestamp)
  and re-verify it against the harness before starting/retrying the task.
- This rule applies to `single` and `multi` streams alike: single-stream is the
  default *for concurrency*, never a license to default a subagent model.

---

## 9. Fan-Out / Fan-In Mechanics (1 Planner + Multiple Parallel Workers)

Multi-stream mechanics — use **_only_** when `stream_mode: multi` is declared
per §8.2. When one `planner` coordinates multiple concurrent `executor`,
`coder`, `reviewer`, or `auditor` sessions, enforce **one parallel worker = one
thread folder** (never share a single `THREAD.md` baton across simultaneous
actors):

1. **Child threads (`parent_thread`):** Open one thread per parallel track or
   independent review/audit under `active/` (e.g., `...-review/`,
   `...-audit-invariance/`, `...-exec-track-a/`) and set
   `parent_thread: <parent-thread-id>`, `stream_mode: multi`, `stream_id: S1`
   (etc.), **`model` (exact declared `provider/model`, mandatory — §8.5)**,
   `write_scope`, and `resource_locks` in each child's `THREAD.md`.
2. **Independent parallel reviews/audits (anti-bias):** Give parallel reviewers
   or dual auditors separate child threads with `to_session: new` so neither
   anchors on the other's findings before delivering its own verdict.
3. **Shared-resource serialization:** Parallel workers must still respect
   `.agents/coms/locks/`:
   - Only one session at a time may hold a given exclusive resource lock
     (hardware/runtime is single-holder).
   - Parallel coders must use isolated git worktrees/branches, or serialize
     writes with a branch lock (`locks/branch-<name>.lock.md`).
   - Parallel streams must never modify the same file/path; if `write_scope`
     overlaps, serialize or fall back to single-stream.
4. **Fan-in synthesis:** Each child reports back to `to_role: planner` and is
   archived once complete. The `planner` synthesizes all child verdicts in the
   parent thread; **any** `BLOCKING` finding from any child holds advancement
   until resolved.

---

## 10. Guardrails

1. **Loop Breaker:** If `round` exceeds **3** without convergence, or an agent
   hits **2 consecutive identical failures**, stop immediately and emit
   `type: escalation` to `to_role: human` (setting `THREAD.md`
   `status: waiting-human`, `next_actor: human`).
2. **Resumed-Session Rule:** A resumed session must **always** re-read
   `THREAD.md`, `ls` the thread folder, and re-check `locks/` before acting;
   never trust stale in-context memory.
3. **No Secrets:** Never write API keys, tokens, credentials, or raw secret
   contents into any file under `.agents/coms/`.
4. **No Fabricated Numbers:** Never estimate or extrapolate metrics in messages;
   cite measured artifacts or explicitly state "not measured".
5. **No Inferred `git push`:** A handoff or approval in `.agents/coms/` never
   authorizes `git push` to `origin` or any other irreversible action (delete,
   deploy, publish, reboot). Those always require explicit user instruction in
   the current request.
6. **Subagent Stream Gate:** Default `stream_mode: single` — only one active
   subagent at a time; never launch parallel subagents unless the plan declares
   `multi` and §8.2 conditions hold; subagents must not spawn subagents unless
   explicitly allowed.
7. **Stale Claim / Heartbeat:** Refresh `THREAD.md` `heartbeat_at` on long runs
   (at least every 30 min or at task/phase boundaries). A claim with no
   heartbeat/update past TTL (default **60 min**) is stale and may be reclaimed
   only after recording the reclaim; never overlap a live lock.
8. **Close/Archive Completeness:** Before moving a thread to `archive/`, verify
   evidence paths exist, restore/lock/temp state is recorded, and the planner
   has validated the final report.
9. **Fail-Closed Model Declaration:** Every subagent stream must declare its
   exact `provider/model`; never use a default, inherited, or guessed model. If
   the model is undeclared, ambiguous, unsupported by the harness, or does not
   match the launched session, do not start the task — emit `blocker`/
   `escalation` to `human` (`THREAD.md` `status: waiting-human`,
   `next_actor: human`) and wait for the human's declaration. Silent fallback
   is prohibited.
10. **External AI Pack-Only & Verbatim:** External web AI has no workspace
    access; send only an immutable, secret-free `pack/` and treat its findings
    as pack-scoped/advisory (§11). Store the reply verbatim as a comms message
    in the same thread folder — never edit it and do not duplicate it in the
    workspace evidence directory as the canonical record.

---

## 11. External AI Channel — Pack-Only Audit/Review with Web Chat

Standardizes sending an audit/review packet to an external web AI (e.g.
`chatgpt.com`, Gemini web, etc.) that has **no workspace access**, and storing
its reply in `.agents/coms/` — not in the workspace evidence directory or
another folder. The whole exchange (pack + request + verbatim reply) lives in
one thread folder and archives together.

### 11.1 When to use

- **Use** for independent pack-only audit/review/research of a bounded
  artifact set (study, plan, diff, evidence pack) when the external model is
  the intended second opinion or no workspace-access auditor is available.
- **Skip** for anything that needs repository/source/log ground truth beyond
  what can be included in a pack; for approval gates that require verification
  of workspace state, use a workspace-access `auditor` session (§7/§8) or have
  the planner verify against ground truth after the external reply.
- External AI operates in the normal thread model: `stream_mode: single`
  default; one external audit/review thread per artifact set; no concurrent
  external lanes unless the plan declares `multi` (§8.2).

### 11.2 Role, model declaration, and fresh conversation

- Use controlled role **`external-auditor`** as the baton-holder on both the
  request (`planner → external-auditor`) and the reply (`external-auditor →
  planner`).
- `from_agent` (reply): `external/<service>/<model-reported>`. The planner
  records the **declared** model in the request (`model:
  <service>/<declared-model>`) and the **reported** model in the reply
  (`model_reported` and the `from_agent` suffix).
- **Fail-closed declaration (analogous to §8.5):** the human must declare the
  exact service and model before the packet is sent. If undeclared, ambiguous,
  or the reply reports a different/unknown model, record `model_reported:
  unknown` and treat the reply as advisory; emit a `blocker`/`escalation` to
  `human` if the audit gate depends on it.
- **`to_session: new` required:** each independent audit round uses a **fresh
  web conversation** (do not reuse a chat that saw earlier drafts or the
  planner's reasoning). For an intentional re-review continuation, state it in
  the request and record `conversation_ref`; default is a new chat.
- The external AI has no session to claim; `claimed_by` stays `none` and
  `heartbeat_at` is not used. When `next_actor: external-auditor`, the thread
  is waiting on human relay.

### 11.3 Thread folder layout (pack inside the thread)

```text
.agents/coms/active/<thread-id>/
├── THREAD.md
├── pack/                                  # immutable outbound packet (single copy)
│   ├── 00_INSTRUCTIONS.md                 # human relay steps; not sent to AI
│   ├── 01_PROMPT.md                       # auditor role/scope/questions/output format
│   ├── 02_STUDY.md … 0N_*.md              # numbered source artifacts/excerpts
│   ├── PACK_ALL.md                        # single combined paste fallback
│   └── MANIFEST.sha256                    # sha256 of every pack file incl. PACK_ALL.md
├── <YYYYMMDD>-<HHMMSS>-<NNN>Z-planner-to-external-auditor-audit-req.md
└── <YYYYMMDD>-<HHMMSS>-<NNN>Z-external-auditor-to-planner-audit-result.md
```

- The pack is the **only sanctioned copy** of excerpts inside coms; canonical
  source artifacts still live in `.agents/plans/`, the workspace evidence
  directory, or the repo. Never create a second pack copy in the workspace
  evidence directory.
- Once sent, a pack is **immutable**. Any correction or new artifact set =
  new version directory `pack-v2/` (or `pack/<v2>/`) with new hashes and a new
  request message with `supersedes: <prior-request-id>`.
- `00_INSTRUCTIONS.md` tells the human how to deliver the pack (upload order
  or paste `PACK_ALL.md`, split if size-limited) and that the reply must be
  pasted back into this thread. It is not part of the AI prompt.

### 11.4 Outbound packet + request message

Required in `01_PROMPT.md`:

- Role/scope: independent read-only auditor, **no workspace or internet
  access**, audit only the pack; never guess missing code/evidence — mark it
  `UNVERIFIABLE_FROM_PACK`.
- Ground truth in pack: artifact names + paths + sha256, repo/branch/commit,
  prior findings summary (if any).
- Numbered audit questions to verify independently.
- Output contract: model/harness line + UTC timestamp, `VERDICT: approved |
  changes-requested`, numbered findings `F-01…` tagged `BLOCKING` or
  `NON-BLOCKING` with evidence pointers, answers to questions, and a **hard
  length cap (≤120 lines recommended, ≤150 lines max)** so the verbatim reply
  fits one comms message. No code edits, no re-drafting the study.
- No secrets/credentials/tokens in any pack file (§10, guardrail 3); exclude
  unrelated personal data.

Outbound request message (`type: audit-req` or `review-req`/`request`):

```yaml
from_role: planner
to_role: external-auditor
cc_roles: [human]              # human performs the relay
to_session: new                # fresh web conversation required
type: audit-req
status: action-required
channel: external-web
external_service: <service>
model: <service>/<declared-model>   # human-declared service + model (no guessing)
access: pack-only
pack_ref: pack/PACK_ALL.md
pack_sha256: <sha256>
pack_manifest: pack/MANIFEST.sha256
valid_for:
  repo: <workspace/repo>
  branch: <branch-or-na>
  commit: <short-sha-or-na>
  plan_version: "<version-or-na>"
```

Body: concise summary, pack pointer + hashes, output contract, and the human
relay instruction. The human relays only the thread/message path (minimal
relay §6) or the `pack/` path — no long copy-paste prompt in chat.

### 11.5 Inbound reply — verbatim in coms (not another folder)

The human opens a fresh chat on the service, delivers `01_PROMPT.md` +
`02…0N` (or pastes `PACK_ALL.md`), and brings the reply back. The planner (or
delegated human) writes it as a new immutable message in the **same thread
folder**:

```text
<YYYYMMDD>-<HHMMSS>-<NNN>Z-external-auditor-to-planner-audit-result.md
```

Frontmatter:

```yaml
from_role: external-auditor
from_agent: external/<service>/<model-reported>
to_role: planner
to_session: any
type: audit-result            # or review-result/response
status: approved | changes-requested
channel: external-web
external_service: <service>
model_reported: "<model line from reply, or 'unknown'>"
relayed_by: human
relay_timestamp: <UTC when human pasted it back>
external_timestamp: <UTC stated in reply>
conversation_ref: <chat URL/ID or null>
access: pack-only
pack_ref: pack/PACK_ALL.md
pack_sha256: <sha256>
pack_manifest: pack/MANIFEST.sha256
verbatim: true
in_reply_to: <request-message-id>
```

- **Verbatim rule:** the body below the frontmatter is the external reply
  **verbatim** — no editing, trimming, or reformatting. Planner commentary
  belongs in a separate follow-up message (or clearly separated under
  `## Planner note (not part of external reply)`), never mixed into the
  verbatim report.
- **No duplicate in the workspace evidence directory.** The comms message is
  the canonical record; cite its message id and the sha256 of the verbatim
  reply body in plans, evidence, or changelog. If a reply exceeds 150 lines,
  save the full verbatim text as `pack/reply-<NNN>.md` in the same thread
  folder (still coms) and put verdict + findings summary + sha256 in the
  message body; never move it to the workspace evidence directory.
- `THREAD.md` records `channel: external-web`, `external_service`, `pack_ref`,
  `pack_sha256`, and `pack_manifest`; `next_actor: external-auditor` while
  waiting for relay, then `next_actor: planner` on receipt.
- **Validation gate:** external findings are pack-scoped and advisory.
  Workspace-state claims must be verified against ground truth by the planner
  or a workspace-access auditor before any approval/close; record refuted
  pack-scope findings in the thread (e.g., path exists in workspace but was
  absent from the pack).
- Close and archive per §6; move the whole thread folder (including `pack/`
  and verbatim reply messages) to `archive/`.

---

## 12. Plans (`.agents/plans/`)

All implementation plans live in the workspace at `.agents/plans/` — never in
`/tmp`, `~/.opencode`, or another directory outside the workspace.

- **Naming:** active plans use `<slug>-YYYY-MM-DD.md` (lowercase kebab-case
  slug; the date is creation or the latest major revision).
- **Archive:** finished or rejected plans move to `.agents/plans/archive/`
  keeping their original names; record the archive in the workspace changelog
  when one exists.
- **Required sections** (in order):
  1. Header — status, scope, effort, risk, current status, next task, progress
  2. Changelog — `Date | Version | Change | By`, updated on every revision
  3. Task list — ordered, phase-grouped IDs with `TODO` / `IN PROGRESS` /
     `BLOCKED` / `DONE`, files touched, per-phase exit criteria
  4. Objective / findings — problem statement and verified evidence
  5. Task division / execution streams — mandatory (§8.3): stream mode, lanes,
     task assignment, exact model per lane, write scope, locks, evidence paths,
     gates, report contract
  6. Design — the proposed change
  7. Decisions — open or locked choices with recommendations
  8. Verification — static checks, tests, manual QA
  9. Rollback — how to revert safely
  10. Out of scope — explicitly deferred work
- **Tracking:** keep the task list, changelog, "current status", and "next
  task" pointers accurate — they are the resume point for any session. Work
  through phases in order; do not mark a phase done until exit criteria are
  met.
- **Plan mutation discipline:** planner/main session owns plan status updates
  and final integration; subagents report structured results and may propose
  statuses, never self-approve. When a plan is finished or superseded, archive
  it instead of deleting it and add a final changelog entry.

---

## 13. Verification Checklist

- [ ] `.agents/coms/` has `PROTOCOL.md`, `templates/`, `active/`, `locks/`,
      `broadcasts/`, `archive/`; `.agents/plans/` and `.agents/plans/archive/`
      exist.
- [ ] `python3 agent_coms_protocol/init_coms.py --validate .agents/coms` passes
      (and passes `examples/good`, fails every `examples/bad/*` fixture with
      line numbers).
- [ ] Every thread folder matches `<YYYYMMDD>-<NNN>-<slug>` and every message
      filename/id matches `<YYYYMMDD>-<HHMMSS>-<NNN>Z-<from>-to-<to>-<type>.md`.
- [ ] Every message has one `to_role`, valid enums, `valid_for`, and no secrets.
- [ ] Every subagent stream declares its exact `provider/model`; missing model
      escalated to `human` and task not started.
- [ ] Every plan carries a **Task division / execution streams** section.
- [ ] External AI threads use only a thread-local `pack/` (hash-verified by
      `pack_ref`/`pack_sha256` and `MANIFEST.sha256`), `external-auditor` as
      baton-holder, `to_session: new` on the request, and a verbatim inbound
      reply in the same thread folder (no duplicate in the workspace evidence
      directory).
- [ ] No secrets, no fabricated numbers, no inferred irreversible actions.
