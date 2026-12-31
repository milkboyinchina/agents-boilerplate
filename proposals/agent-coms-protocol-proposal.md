# Proposal: `agent_coms_protocol/` — Cross-Agent Thread & Handoff Protocol

> **Status**: `IMPLEMENTED (2026-12-31)` — canonical spec now lives in [`../agent_coms_protocol/AGENT_COMS_PROTOCOL.md`](../agent_coms_protocol/AGENT_COMS_PROTOCOL.md); runtime layout is `.agents/coms/` + `.agents/plans/` (matching the oldesk production layout). Spec synced to oldesk v1.3 on 2026-12-31 (external AI channel §11). This file is kept as design history.
> **Target**: `agents-boilerplate` (new protocol, per `NEW_PROTOCOL_CHECKLIST.md`).
> **Folder**: `agent_coms_protocol/` (runtime dirs `.agents/coms/`, `.agents/plans/`).
> **Origin**: hardened in practice across multi-session, multi-harness runs (CLI and IDE agents, subagents) spanning planner / executor / reviewer / auditor roles; final implementation ported from oldesk `.agents/coms/PROTOCOL.md` v1.2 (2026-12-28) and synced to v1.3 (2026-12-31).
> **Date**: 2026-12-11 (updated 2026-12-31).

### Implementation delta vs this draft (v1.2 → v1.3 alignment)

The shipped `agent_coms_protocol/` adds what production use proved necessary:

- Numbered thread folders `<YYYYMMDD>-<NNN>-<slug>` and numbered immutable message files `<YYYYMMDD>-<HHMMSS>-<NNN>Z-<from>-to-<to>-<type>.md` with unique per-thread step numbers.
- §8 Subagent execution streams and plan **Task division / execution streams** (`stream_mode: single` default, `multi` declared with independence/write-scope/lock proof), plus `templates/subagent-brief.md`.
- §8.5 fail-closed exact `provider/model` declaration for every subagent stream (no default/inherit; missing/mismatched = escalate to human).
- Heartbeat/TTL reclaim (60 min claim TTL, 30 min heartbeat), `write_scope`/`resource_locks` metadata, no-self-approval rule, close checklist.
- §11 External AI channel (v1.3): controlled role `external-auditor`, immutable thread-local `pack/` (`00_INSTRUCTIONS.md`, `01_PROMPT.md`, numbered sources, `PACK_ALL.md`, `MANIFEST.sha256`), human relay, verbatim inbound comms message, external-channel fields (`channel`, `external_service`, `access`, `pack_ref`, `pack_sha256`, `pack_manifest`, `model_reported`, `relayed_by`, `relay_timestamp`, `external_timestamp`, `conversation_ref`, `verbatim`), guardrail 10, CLI 1.1.0 validator + 13 bad fixtures.
- `.agents/plans/` plan-management conventions (naming, archive, required sections).
- Decisions §8 resolved: root `.agents/coms/`; TTL 60 min; `round` per-thread; auto-archive manual. Old protocols archived under `archive/` on 2026-12-31.

---

## 1. Problem

Agents on the same project routinely need to talk to **each other** — not just to the human:

- A planner in one session hands a scoped task to an executor in another session (often another harness, often a fresh context window).
- A reviewer or auditor must issue a verdict that a *different* session will act on hours later.
- Two sessions must not run the same benchmark, restart the same service, or write the same working tree at the same time.
- A session hits context saturation or confirmation bias and should roll over to a fresh session **without losing state or repeating dead ends**.

Without a protocol, this collapses into file mess and silent miscommunication:

| Failure | What it looks like |
|---|---|
| **Wrong recipient** | A reply is written to a generic `notes.md`; two sessions both think it is for them, or neither does. |
| **Baton ambiguity** | Two sessions both "continue" the same task, or both wait because each assumes the other acted. |
| **Stale execution** | A new session executes a handoff written against an old commit/branch/plan version. |
| **Self-pickup / loops** | The session that wrote the handoff picks it up again; two agents ping-pong fixes past any sane limit. |
| **Resource collision** | Two sessions start the same benchmark / stop the same service / write the same config back up. |
| **Bias** | The author reviews their own change, or Reviewer B anchors on Reviewer A's findings. |
| **Regression of context** | A fresh session repeats experiments the previous session already proved dead. |

A shared chat log, a single `STATUS.md`, or a folder of loosely named `.md` files cannot solve this: they have no single baton-holder, no staleness gate, no claim mechanism, and no guarantee of harness neutrality.

---

## 2. 💡 Why use this?

Today, cross-session coordination is improvised: a handoff goes into chat, a status blob into `NOTES.md`, a review into a PR comment, and the next session guesses what still applies. Symptoms: two agents claim the same task, reviews arrive against an old commit, a new session re-runs a failed experiment, and the "owner" of a task is unknowable.

| Without this protocol | With this protocol |
|---|---|
| Two sessions both act on (or both ignore) the same handoff | One immutable message names one **single baton-holder** role; `THREAD.md` records `next_actor` and `claimed_by` |
| A fresh session executes a stale handoff | Every message carries `valid_for` (branch/commit/plan version); mismatch produces a `blocker`, not silent execution |
| The author reviews their own change; parallel reviewers anchor on each other | `to_session: new` forces an independent session; parallel reviewers get isolated child threads |
| Two sessions collide on one GPU, service, or working tree | `.agents/coms/locks/` leases serialize shared resources with owner + TTL |
| Cross-harness handoffs lose state | Plain Markdown + YAML envelopes are readable/writable by any harness, any model, any CLI |
| Context saturation forces a cold restart that repeats work | Same-role rollover with a 4-bullet checkpoint + `to_session: new` continues exactly where the old session stopped |

**Core idea:** coordination is a **transport layer**, not a second project record. `.agents/coms/` stores only intent, deltas, verdicts, blockers, and locks — plans, code, and evidence stay in their canonical homes.

---

## 3. Design Principles

1. **Harness-agnostic.** Plain Markdown files with YAML frontmatter. No daemon, no database, no API, no model-specific feature. Any harness (OpenCode, Claude Code, Antigravity, Codex, Cursor, Gemini, Qwen, a shell script) can participate with ordinary file tools. Nothing in the protocol requires a specific tool.
2. **Project-agnostic.** No assumptions about language, repo layout, build system, or domain. `repo_ref` and `valid_for` are free-form strings interpreted by the project that adopts it.
3. **Workspace-agnostic.** The protocol root is `.agents/coms/` with plans in `.agents/plans/` (matching the collection's `.agents/` runtime convention). All paths inside messages/templates are **relative to the protocol root**, never absolute, never machine-specific.
4. **Coordination ≠ record.** Plans, diffs, benchmarks, and logs stay in `plans/`, git, and `results/`. Coms carries pointers only. Hard cap **≤ 150 lines** per message.
5. **One baton-holder.** Exactly one role is expected to act on any message; `cc_roles` are FYI only.
6. **Immutable messages.** Sent messages are never edited. Corrections are new messages with `supersedes`.
7. **Staleness is a first-class error.** `valid_for` is checked before every execution; a mismatch produces a `blocker`, never silent work.
8. **Freshness is a feature.** Independent review, context saturation, and phase pivots mandate a fresh session (`to_session: new`).
9. **Zero secrets in coms.** Never API keys, tokens, credentials, or raw secret values.
10. **Laziness by default.** Do **not** open a thread for trivial 1-turn tasks, quick read-only questions, or self-contained single-session edits.

---

## 4. Specification

### 4.1 Layout (root `.agents/coms/`)

```text
<root>/                          # .agents/coms/
├── PROTOCOL.md                  # canonical rules (this spec, project-adapted)
├── templates/                   # THREAD.md, message.md, lock.md
├── active/                      # open threads: <YYYYMMDD>-<kebab-slug>/
├── locks/                       # exclusive resource leases, <resource>.lock.md
├── broadcasts/                  # rare workspace-wide notices
└── archive/                     # closed/superseded threads, moved whole-folder
```

`active/` target: **1–5** live threads. Finished threads move whole-folder to `archive/`; no deletions of thread history.

### 4.2 Identity (no registry, no pre-registration)

A session's identity is **self-declared at claim/send time**, never centrally registered (a registry file goes stale and creates write races).

- **Role** — fixed vocabulary, assigned by context, not permanent:

| Role | Scope |
|---|---|
| `planner` | Scopes tasks, owns the plan documents, defines acceptance criteria |
| `coder` | Edits code, configs, scripts; makes local commits |
| `executor` | Runs builds, SSH/remote actions, service restarts, live ops |
| `tester` | Runs tests, benchmarks, regression and validity checks |
| `reviewer` | Reviews diffs for correctness, edge cases, style |
| `auditor` | Independent compliance, invariant, security, or policy audit |
| `researcher` | Read-only investigation; facts vs. hypotheses |
| `external-auditor` | External web AI (no workspace access, pack-only, human-relayed) for read-only audit/review/research; advisory only |
| `human` | Approval/escalation gate (pushes, destructive ops, deadlocks) |

- **Agent identity** — `from_agent: <harness>/<model>/<session-id-or-alias>`
  - Prefer a harness-exposed ID (e.g. an environment variable or session UUID).
  - If none exists, the session coins a short, stable alias for its lifetime, e.g. `executor-<task>-<HHMM>`.
  - Aliases are **per-session-local**; they never need to be known by the sender in advance.

- **Anti-bias rule:** the same session must not be both author (`coder`/`executor`) and reviewer (`reviewer`/`auditor`) of the same change on the same thread.

### 4.3 Thread header (single mutable routing file)

`active/<thread-id>/THREAD.md` — the only file meant to be updated per thread:

```yaml
---
thread_id: YYYYMMDD-short-slug
parent_thread: null             # optional: parent id for fan-out child threads
status: open                    # open | blocked | waiting-human | closed | superseded
next_actor: coder               # single role in the baton, or none
claimed_by: none                # <harness>/<model>/<session-id-or-alias> or none
claimed_at: null                # ISO-8601 UTC (default TTL: 60 min)
plan_ref: <path-to-plan>#<TASK-ID>
repo_ref: <repo> @ <branch-or-rev> (<short-sha-or-na>)
round: 0                        # increments per handoff; loop breaker at > 3
updated_at: YYYY-MM-DDTHH:MM:SSZ
---
## Objective
Goal and definition of done.
## Acceptance Criteria
- [ ] Criterion
```

If `THREAD.md` lags behind message files, the **latest timestamped message wins**.

### 4.4 Message envelope (immutable)

Filename: `<YYYYMMDD>-<HHMMSS>Z-<from_role>-to-<to_role>-<type>.md`
(UTC; duplicate same-second messages get `-2`, `-3`; filename mirrors frontmatter, doesn't replace it.)

```yaml
---
id: YYYYMMDD-HHMMSSZ-<from_role>-to-<to_role>-<type>
thread: YYYYMMDD-short-slug
timestamp: YYYY-MM-DDTHH:MM:SSZ
from_role: planner              # fixed vocabulary
from_agent: <harness>/<model>/<session-id-or-alias>
to_role: executor               # single baton-holder
cc_roles: []                    # FYI only, never take the baton
to_session: any                 # any | new (fresh session required) | pinned id
type: handoff                   # handoff | request | response | review-req |
                                # review-result | audit-req | audit-result |
                                # test-report | blocker | escalation | claim | close
status: action-required         # action-required | fyi | approved |
                                # changes-requested | blocked | resolved
in_reply_to: null               # prior message id
supersedes: null                # replaced message id
lock_transfer: null             # optional: locks/<resource>.lock.md (mid-run only)
valid_for:                      # staleness gate
  repo: <repo-or-scope>
  branch: <branch-or-na>
  commit: <short-sha-or-na>
  plan_version: "<version-or-na>"
---
## Summary
3–5 lines.
## Context & Evidence (Pointers Only)
- Plan / task: <path>#<TASK-ID>
- Commit / files: <repo> @ <sha> — <paths>
- Results / logs: <paths>
## Findings / Action Requested
- [ ] Concrete, verifiable request
## Constraints / Watchouts
Invariants, active locks, rollback notes, scope boundaries.
```

### 4.5 Role output contracts (what must be true to be "done")

- **planner**: `plan_ref` task id, in-scope vs. out-of-scope, measurable acceptance criteria.
- **coder**: repo, branch, commit SHA, files touched, addressed finding IDs.
- **reviewer / auditor**: explicit verdict (`approved` | `changes-requested`); findings numbered `F-01…` labeled `BLOCKING` | `NON-BLOCKING`, with `file:line` and pass criteria.
- **tester / executor**: exact commands, exit codes, artifact paths, `PASS` | `FAIL` | `INCONCLUSIVE`. Smoke tests are labeled smoke tests, never reported as benchmarks. Every run records per-resource lock state and, where applicable, service restoration.
- **researcher**: verified facts (with file/commit/URL citations) separated from hypotheses.

### 4.6 Lifecycle (5 steps, mandatory for every actor)

1. **Discover:** check `locks/`, `broadcasts/`, and every `active/*/THREAD.md` for `status: open` and `next_actor: <my_role>`.
2. **Validate:** `claimed_by: none` (or TTL expired, default 60 min); no newer answer/supersede; `to_session` matching your session (`new` must not equal the sender); `valid_for` still matches ground truth (git HEAD, plan version). Mismatch → `blocker` message; do not execute.
3. **Claim:** set `claimed_by` + `claimed_at`. Acquire `locks/<resource>.lock.md` **before** touching any shared resource. Never overlap an unexpired lock.
4. **Act & hand off:** work in canonical artifacts; write a new immutable message to the next role; update `THREAD.md` (`next_actor`, `claimed_by: none`, `round+1` — except same-role rollovers, see §4.8, refresh `repo_ref`/`updated_at`); release owned locks.
5. **Close & archive:** acceptance met → write `*-to-planner-close.md` (or `-to-human-close.md`); set `status: closed`, `next_actor: none`; move folder to `archive/`.

### 4.7 Lock files

`locks/<resource>.lock.md`, YAML header: `resource`, `owner_role`, `owner_agent`, `thread`, `acquired_at`, `ttl_minutes`, `expires_at`, `resource_state_before`; body: reason + release checklist. Resource names are `kebab-case` and **defined by the adopting project** (examples are not normative). An expired lock is stale: the next claimant records the takeover (old owner, timestamps) in the thread, then rewrites the lock.

### 4.8 Fresh-session policy & same-role rollovers

A fresh session (`to_session: new`) protects against **confirmation bias, context staleness, and fixation**.

| Trigger | Policy | Why |
|---|---|---|
| Independent `review-req` / `audit-req` | **Required** | No self-review; no anchoring on prior reviewers |
| Context saturation / compaction | **Required** | Drops stale assumptions and half-remembered diffs |
| Cross-harness handoff | **Required** | Clean transition of state between harnesses |
| Major phase / branch / hypothesis pivot | **Recommended** | Old phase state must not bleed into new work |
| Tunnel vision after 2 dead ends | **Recommended** | Breaks fixation while keeping a "already tried" list |

Same-role rollover rules (`from_role == to_role`, `type: handoff`):

1. `to_session: new`; a session must never claim a message whose `from_agent` is itself.
2. `round` does **not** increment (a rollover is a continuation, not a review cycle).
3. Checkpoint payload required: **completed vs. remaining**, **live state** (uncommitted diffs, remote PIDs/services, temp paths), **already tried / dead ends**, **exact resume step**.
4. `lock_transfer` is permitted only when a live mid-run transfer is unavoidable; the incoming session must rewrite the lock's `owner_agent` / `acquired_at` / `expires_at` immediately on claim. Otherwise restore clean state and release the lock before rollover.
5. A session claiming `to_session: new` must re-derive critical facts from ground truth (`git status`/`log`, plan docs, artifacts, resource state), never from prior prose alone.

### 4.9 Fan-out / fan-in (1 planner + N parallel workers)

- **One parallel worker = one thread folder.** Never share one `THREAD.md` baton across simultaneous actors.
- Child threads set `parent_thread`; each ends `to_role: planner` and archives on completion.
- Parallel reviewers/auditors get **separate child threads** with `to_session: new` (zero cross-bias).
- Shared resources still serialize through `locks/`; parallel coders use isolated worktrees/branches or a branch lock.
- Fan-in: the planner synthesizes child verdicts in the parent thread; **any** `BLOCKING` finding holds advancement.

### 4.10 Guardrails

1. **Loop breaker:** `round > 3` without convergence, or 2 consecutive identical failures → `type: escalation`, `to_role: human`, `status: waiting-human`.
2. **Resumed sessions** re-read `THREAD.md`, `ls` the thread folder, and re-check `locks/` before acting; never trust in-context memory.
3. **No secrets** under the coms root, ever, including inside quoted logs.
4. **No fabricated numbers:** cite measured artifacts or state "not measured".
5. **No inferred releases/pushes/deploys:** a coms approval never authorizes irreversible actions (git push, publish, delete, reboot, deploy); those require explicit human instruction under the adopting workspace's rules.
6. **External AI is pack-only and verbatim:** external web AI has no workspace access and receives only a thread-local, secret-free `pack/` with declared hashes; a human relays; store its reply verbatim as an immutable comms message in the same thread (never duplicate it in the workspace evidence directory); findings are pack-scoped/advisory until verified against ground truth (§11).

---

## 5. Interactions with Existing Boilerplates

| Existing protocol | Relationship |
|---|---|
| `traffic_light_protocol/` | **Orthogonal.** Traffic-Light is the planning→execution→audit *policy* (plan.md, hashes, packets, verdicts). Agent Coms is the *transport* for carrying those artifacts between sessions/harnesses. Neither requires the other; installed together, a Green handoff or Red verdict can travel as a coms message that still points at the traffic-light artifacts. |
| `handoff_protocol/` | **Complementary.** Handoff saves **one** session's state for the next context window (a resume snapshot). Agent Coms routes **work between roles/sessions** and adds claims, staleness gates, and locks. A rollover handoff per §4.8 can *reference* a `handoff_protocol` file instead of duplicating it. |
| `question_protocol/` | **No overlap.** Questions are human-facing labels. Coms messages never carry Q-counters; if a question blocks a thread, the thread holds `status: blocked` with a pointer. |
| `tier_routing_protocol/` | **No overlap.** Tier routing selects models. Coms may carry the resolved alias in prose, but never becomes a second tier registry. |

---

## 6. Implementation Plan (per `NEW_PROTOCOL_CHECKLIST.md`)

Proposed `agent_coms_protocol/` folder:

```text
agent_coms_protocol/
├── README.md                    # quick start, layout, lifecycle, benefit table (mandatory shape)
├── AGENT_COMS_PROTOCOL.md       # full numbered spec (this document, project-adapted)
├── SKILL.md                     # triggers, autonomous steps, completion criteria
├── init_coms.py                 # zero-dep Python 3 bootstrap: --check --dry-run --json --quiet --validate --uninstall
├── templates/
│   ├── THREAD.md
│   ├── message.md
│   └── lock.md
└── examples/
    ├── good/                    # valid thread + messages (fan-out + rollover)
    └── bad/                     # invalid: two baton-holders, stale valid_for, self-pickup, secret key
```

- **Runtime:** `<project>/.agents/coms/` + `<project>/.agents/plans/`; `.gitignore` covers runtime-only dirs, while `PROTOCOL.md` and templates stay tracked.
- **Validator (`--validate`):** filename↔frontmatter agreement, single `to_role`, valid enum values, UTC timestamp format/order, no secrets pattern, archived-thread immutability, `valid_for` present. Line-numbered errors.
- **Root integration:** README table row + section; `AGENTS.md` directive block; CHANGELOG entry with `📍 Horizon & Next Actionable Tasks`.
- **Zero hardcoding:** no project names, paths, model IDs, hostnames, or machine-specific values in committed files. Role list is fixed; resource names are user-defined at adopt time.

### Acceptance criteria (proposal-level)

- [ ] Spec passes a **workspace-agnosticism review**: zero absolute paths, zero project/host/model names, zero harness-only features in normative rules.
- [ ] An adopting agent can implement from `PROTOCOL.md` + `templates/` alone, with no reference to the origin workspace.
- [ ] `--validate` passes good fixtures and fails each bad fixture with line numbers.
- [ ] Bootstrap is idempotent (second run `[SKIP]`/`[OK]`); lifecycle test (init → use → archive) passes in a temp workspace.
- [ ] `git grep` finds no stale names, no TODO placeholders, no secrets.

---

## 7. Non-Goals

- Not a chat system, not a message queue daemon, not real-time pub/sub.
- Not a second plan/ADR/log store; it links, never duplicates.
- Not a model router or tier registry.
- Supersedes the archived `handoff_protocol/`, `question_protocol/`, `tier_routing_protocol/`, and `traffic_light_protocol/`; their old workflows are no longer installed.
- No enforcement of any irreversible action; approvals in coms are **transport**, not authorization.

---

## 8. Resolved Decisions (2026-12-31)

1. **Protocol root name:** `.agents/coms/` (with plans in `.agents/plans/`) — **locked**, matching the oldesk v1.2 workspace layout; the old `.agent/protocol/` convention is retired.
2. **Claim TTL default:** 60 min, heartbeat at least every 30 min on long runs — **locked**.
3. **`round` semantics:** per-thread only; same-role rollovers do not increment — **locked**.
4. **Auto-archive:** manual move after close message — **locked**; a CLI helper can come later.
