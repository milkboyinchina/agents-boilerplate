# Subagent Task Brief (planner → subagent)

Use with the `message.md` envelope (or as the delegated work-unit section in a
plan). One brief = one stream lane / work unit. Default is
`stream_mode: single`; `multi` only when declared in the plan per
`PROTOCOL.md` §8.

## Routing
- Plan / version: `<.agents/plans/... vX.Y>`
- Task IDs / phases: `<P1-T1, ...>`
- Stream: `<stream_mode: single|multi>` / `<stream_id: S1 or null>`
- **Model (exact `provider/model`, required):** `<provider/model[#variant]>` — must match the harness; **never default/inherit**. If missing, unsupported, or mismatched: do not start; emit `blocker`/`escalation` to `human` and wait for human declaration (`PROTOCOL.md` §8.5).
- Thread / parent: `<thread-id or parent-thread-id>`

## Scope
- **In scope:** `<exact work units>`
- **Out of scope:** `<explicit boundaries / do-not-touch>`
- **Write scope / worktree / branch:** `<paths, worktree, branch>`
- **Required locks:** `<locks/<resource>.lock.md, or none>`

## Ground Truth Inputs
- Repo / commit / dirty state: `<...>`
- Current artifacts / hashes: `<build artifacts, model, scripts>`
- Required reading: `<AGENTS.md, plan, docs, evidence paths>`

## Acceptance & Gates
- Acceptance criteria: `<measurable criteria>`
- Stop-on-fail gates: `<invariants, tests, locks, restore checks>`
- Evidence paths: `<workspace evidence dir>/raw/<dated-run>/...` (e.g. `.agents/report/` or `results/`; persist incrementally)

## Report Back (structured, pointers only)
Return to planner/main session with: completed vs remaining; commits/files/
commands + exit codes; evidence paths/sha256; `PASS`/`FAIL`/`INCONCLUSIVE`;
keep/revert/skip; ground-truth/restore state (services, processes, locks, temp
files); blockers/open issues. No large log paste; cite paths/hashes.
