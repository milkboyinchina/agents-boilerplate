# Plan: Archive the old boilerplate protocols and replace them with the oldesk protocol

- **Status:** Completed (2026-12-31) — approved D1-a, D2-a, D3-b, D4
- **Changelog:** 2026-12-31 v1.0 created; 2026-12-31 v1.1 decisions locked + executed (see §11)
- **Date:** 2026-12-31
- **Workspace:** `agents-boilerplate`
- **Source of truth for the new protocol:** `/home/milkboy/Documents/hardware/oldesk/AGENTS.md` and `/home/milkboy/Documents/hardware/oldesk/.agents/coms/PROTOCOL.md` (v1.2, 2026-12-28)

---

## 1. The short answer

**Yes, archive all four old protocols — but don't "copy oldesk's AGENTS.md over" as-is.**

Oldesk's `AGENTS.md` is not a single protocol. It is three different things mixed together:

1. **A reusable coordination protocol** — `.agents/coms/PROTOCOL.md` v1.2: threads, immutable UTC messages, roles, single baton-holder, locks, fresh-session audits, subagent streams, fail-closed model declaration. This is the real "new protocol".
2. **A reusable planning convention** — plans live in `.agents/plans/<slug>-YYYY-MM-DD.md`, every plan has a task list and a mandatory "Task division / execution streams" section.
3. **Oldesk-only operations content** — hardware facts (RX 580, VRAM/GTT limits), model paths and hashes, K16 rules, benchmark rules, "do not change CPU governor" etc. This describes one test bench, not something other projects can adopt.

So the plan is: **archive the old protocols, then build one new boilerplate (`agent_coms_protocol/`) from parts 1 and 2 only.** Part 3 stays in oldesk where it belongs.

---

## 2. What exists here today vs. what oldesk actually uses

| Old protocol here | Oldesk's replacement | Verdict |
|:---|:---|:---|
| `traffic_light_protocol/` (Green/Amber/Red teams, `plan.md`, packets, defects ledger, 12 commands) | `.agents/coms/` threads + `.agents/plans/` + planner/coder/reviewer/auditor roles | **Retire.** Fully superseded. |
| `handoff_protocol/` (`/handoff-start`, `/handoff-resume` CLI) | `HANDOFF.md` file + a same-role "rollover" message in `.agents/coms/` | **Retire.** The useful idea (the 4-bullet checkpoint) is folded into the new protocol. |
| `question_protocol/` (`Q1`, `Q1-a`, ...) | Not used in oldesk at all | **Retire.** Not part of your current workflow. |
| `tier_routing_protocol/` (`T1/T2/T3` → model registry, pins, cron heartbeat) | Explicit per-stream `provider/model` declaration, fail-closed, human-declared; no registry, no tiers | **Retire.** The new rule replaces it. |

There is already a draft proposal for the replacement in `proposals/agent-coms-protocol-proposal.md`, but it is an older draft: it lacks the v1.2 additions that oldesk actually uses (subagent single/multi streams §8, fail-closed model declaration §8.5, numbered thread/message IDs, heartbeat/TTL reclaim, log proof). The plan is to bring that proposal up to the real oldesk v1.2 spec rather than design from scratch.

---

## 3. What gets archived (not deleted)

Move the four folders (with git history intact, via `git mv`) into a new top-level `archive/` folder:

```
archive/
  traffic_light_protocol/
  handoff_protocol/
  question_protocol/
  tier_routing_protocol/
```

Also:

- Move/annotate the two related drafts that are now obsolete or stale only if you agree: `proposals/agent-coms-protocol-proposal.md` gets rewritten as the new spec's home, and the question/tier references in `README.md`, `TODO.md`, `AGENTS.md`, `COMPARISON.md`, `NEW_PROTOCOL_CHECKLIST.md` are cleaned up.
- The old runtime state `.agent/protocol/` in this workspace stays where it is (it is gitignored) — it is just leftover local data, not part of the repo.
- Nothing is deleted; anyone can still read the old protocols from `archive/` or git history.

---

## 4. What replaces them

One new boilerplate folder: **`agent_coms_protocol/`** (name already reserved in `TODO.md` and the proposal).

Contents, all generalized for any project (no oldesk hardware, hosts, model names or paths):

```
agent_coms_protocol/
  README.md                 # what it is, quick start, mandatory "Why use this?" table
  AGENT_COMS_PROTOCOL.md    # full spec, ported from oldesk v1.2
  SKILL.md                  # trigger phrases + steps for agents
  init_coms.py              # zero-dep Python CLI (init / --check / --validate / --uninstall / --backup)
  templates/
    THREAD.md
    message.md
    lock.md
    subagent-brief.md
  examples/
    good/                   # valid thread + messages
    bad/                    # invalid cases (two baton-holders, stale valid_for, self-pickup, secret)
```

The spec keeps, word-for-word where possible, the rules oldesk already runs on:

- `.agents/coms/` layout: `PROTOCOL.md`, `templates/`, `active/`, `locks/`, `broadcasts/`, `archive/`
- Thread folder IDs `YYYYMMDD-NNN-slug`, immutable message files `YYYYMMDD-HHMMSS-NNNZ-from-to-type.md`
- Fixed roles (planner, coder, executor, tester, reviewer, auditor, researcher, human)
- Message types, statuses, `valid_for` staleness gate, single baton-holder, `to_session: new` for independent review/audit
- 5-step workflow: discover → validate → claim → act/hand-off → close/archive
- Locks with owner + TTL, stale claim/heartbeat reclaim (60 min TTL, 30 min heartbeat)
- Subagent execution streams: `stream_mode: single` default, `multi` only when declared with disjoint write scope and no shared exclusive resource
- Fail-closed exact model declaration per stream (`provider/model`), no default, no inheritance, human escalation if missing or mismatched
- Guardrails: loop breaker (round > 3 or 2 identical failures), no secrets, no fabricated numbers, no inferred `git push`

Plus the plan-management convention that goes with it (from oldesk's `AGENTS.md` / global rule):

- Plans live in `.agents/plans/<slug>-YYYY-MM-DD.md`, archived to `.agents/plans/archive/`
- Required sections (header/status, changelog, task list with statuses, objective, design, decisions, verification, rollback, scope)
- Every plan must include a **Task division / execution streams** section naming stream mode, lanes, exact model per lane, write scope, locks, evidence paths and gates

**Handoff:** folded in, not a separate CLI. A same-role rollover (`from_role == to_role`, `type: handoff`, `to_session: new`) is a coms message carrying the 4-bullet checkpoint (done/remaining, live state, dead ends, exact resume step), optionally pointing at a plain `HANDOFF.md` file. No `/handoff-start` commands.

---

## 5. What is NOT copied from oldesk

These stay in oldesk and are not part of the general protocol:

- Hardware/OS/model inventory (RX 580, Vulkan, llama.cpp, qwen4, K16 archive, disk space)
- Oldesk hard constraints about benchmarks, models, services, sudo, reboots
- K16 rules and oldesk-specific paths/hashes
- The exact oldesk reporting format for experiments

A short note in the new protocol's README can point out that workspaces add their own `AGENTS.md` constraints on top (which oldesk already does).

---

## 6. Decisions I need from you

**D1. Runtime folder name.** Oldesk uses `.agents/coms/` and `.agents/plans/`. This repo's old rule used `.agent/protocol/`.
- (a) Match oldesk exactly: `.agents/coms/` and `.agents/plans/` — recommended, so the same files work in oldesk without changes.
- (b) Keep the collection convention: `.agent/protocol/coms_workspace/` and `.agent/protocol/plans_workspace/`.

**D2. How big should the new boilerplate be?**
- (a) Full boilerplate per this repo's checklist: spec + templates + `init_coms.py` (with `--check`, `--validate`, `--backup`, `--uninstall`) + good/bad examples — recommended, matches every other protocol in the collection.
- (b) Minimal: just `PROTOCOL.md` + templates copied from oldesk, no CLI. Faster, but breaks the repo's own `NEW_PROTOCOL_CHECKLIST.md`.

**D3. What about the old protocols' live state in this workspace?**
- (a) Leave `.agent/protocol/` as-is (gitignored) and just archive the source folders — recommended.
- (b) Also remove the local `.agent/protocol/` runtime state.

**D4. Proposal files.** There are unreviewed pending edits already in this repo (`CHANGELOG.md`, `TODO.md`) and two untracked proposals (`agent-coms-protocol-proposal.md`, `RFC-v1.5.2-...md`).
- Should the new work be committed separately from those (leave them untouched), or should the stale RFCs be archived too? — my recommendation: leave them untouched, commit the archive + new protocol in their own change.

---

## 7. Execution steps (once decisions are made)

1. **Freeze the old state.** Confirm `git status`; note the two already-modified files so they are not mixed into this change accidentally.
2. **Archive old protocols.** `git mv` the four folders into `archive/`; commit as its own step.
3. **Write the new spec.** Update `proposals/agent-coms-protocol-proposal.md` to the real oldesk v1.2 spec, then create `agent_coms_protocol/` (README, spec, SKILL, templates, examples, CLI if D2-a).
4. **Rewrite the root docs.** `README.md` (drop old protocol table/rows, add the new one), `AGENTS.md` (remove the four old protocol directive blocks, inject the new coms/plan directive block), `TODO.md` (remove the completed agent_coms item, mark old protocols archived), `NEW_PROTOCOL_CHECKLIST.md` if any path examples change, `COMPARISON.md` (retire or trim old transcripts).
5. **Validate.**
   - `python3 -m py_compile` on any new CLI
   - `--help`, `--dry-run`, `--check`, `--check --json`
   - Validator passes the good example and fails each bad example with line numbers
   - Init is idempotent in a temp workspace; init → use → uninstall/archive lifecycle works
   - Repo-wide grep finds no leftover references to the four archived protocols outside `archive/` and history
6. **Log it.** Add a `CHANGELOG.md` entry (newest-first, with the required author format and `📍 Horizon & Next Actionable Tasks` block).
7. **Report back** with the archived paths, new files, and validation output.

---

## 8. Verification checklist

- [x] `archive/` contains the four old protocol folders and nothing broke their internal relative links without a note
- [x] No active doc (`README.md`, `AGENTS.md`, `TODO.md`, `NEW_PROTOCOL_CHECKLIST.md`, `COMPARISON.md`) still instructs agents to use the archived protocols
- [x] New protocol has zero oldesk-specific paths, hosts, hardware names, or model IDs
- [x] Templates in `agent_coms_protocol/templates/` match oldesk's `.agents/coms/templates/` (minus project specifics)
- [x] A test agent can follow the new README start to finish in an empty temp folder
- [x] `agent_coms_protocol/` files contain no secrets

---

## 9. Rollback

Because the old folders are moved with `git mv` into `archive/` and committed, rolling back is just reverting the commit(s) — the four folders come back exactly as they were. Nothing under oldesk is touched at all; oldesk only provided the reference text, so its files remain the live copy if anything here goes wrong.

---

## 10. Out of scope

- No changes to anything inside `/home/milkboy/Documents/hardware/oldesk/` (source is read-only reference)
- No porting of oldesk hardware/benchmark rules
- No rework of the collection's other proposals (`squad`, `architect`, `memory`, etc.) beyond the stale-reference cleanup in step 4
- No deletion of the archived protocols or their git history


---

## 11. Execution record (2026-12-31)

- **Decisions locked:** D1-a (`.agents/coms/` + `.agents/plans/`), D2-a (full boilerplate with zero-dep CLI, templates, examples), D3-b (removed local `.agent/protocol/` runtime state), D4 (pre-existing RFC left untracked; this change committed separately).
- **Archived:** `git mv` of `handoff_protocol/`, `question_protocol/`, `tier_routing_protocol/`, `traffic_light_protocol/` into top-level `archive/`; cleaned ignored `__pycache__`/`.pytest_cache` leftovers.
- **Added:** `agent_coms_protocol/` (`README.md`, `AGENT_COMS_PROTOCOL.md` v1.2 portable, `SKILL.md`, `init_coms.py`, `templates/` ×4, `examples/good/` + 9 `examples/bad/` fixtures); proposal updated to IMPLEMENTED with v1.2 delta and resolved decisions.
- **Docs:** root `README.md`, `AGENTS.md` (directive block `<!-- protocol-block:agent-coms v1.0.0 -->`), `TODO.md`, `CHANGELOG.md`, `COMPARISON.md`, `CONTRIBUTING.md`, `NEW_PROTOCOL_CHECKLIST.md`, `.gitignore` (`.agents/coms/{active,archive,locks,broadcasts}/` + `versions.json`).
- **Validation:** `py_compile` clean; `--help`/`--dry-run`/`--check --json`; `examples/good` exit 0; all 9 bad fixtures exit 1 with line numbers; temp lifecycle init (idempotent) → validate → backup → uninstall (idempotent) → restore passed; grep shows no stale old-protocol active references; no oldesk-specific terms in new files.
- **Commit:** local commit only (no push); stale `proposals/RFC-v1.5.2-contract-enumeration-and-amber-review-gate.md` left untracked.
