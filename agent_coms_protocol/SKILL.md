# Agent Coms Protocol — Skill

## Triggers

Use this skill when:

- A task crosses sessions, harnesses, or subagent contexts (handoff, review, audit, escalation, lock).
- A workspace needs implementation plans tracked in `.agents/plans/`.
- A subagent stream or parallel work lane must be declared, briefed, or reported back.
- A bounded artifact set must go to an external web AI for a pack-only audit/review.
- An agent asks where plans live, how to hand off work, or how to avoid colliding on a shared resource.

Do **not** open a coms thread for trivial 1-turn tasks, quick read-only questions, or self-contained single-session edits.

## Rules to follow

1. Read `.agents/coms/PROTOCOL.md` (installed copy of `AGENT_COMS_PROTOCOL.md`) before using coms.
2. Plans live in `.agents/plans/<slug>-YYYY-MM-DD.md`; archive to `.agents/plans/archive/`. Never `/tmp`, `~/.opencode`, or outside the workspace. Workspace evidence/handoff/map dirs follow the workspace `AGENTS.md` (e.g. `.agents/report/`, `.agents/handoff/`, `results/`); point to them, never duplicate them in coms.
3. Every plan has a **Task division / execution streams** section: `stream_mode: single` default, `multi` only when declared with independent lanes, disjoint `write_scope`, no shared exclusive resource; every subagent lane declares exact `provider/model`.
4. Fail closed on model: missing, ambiguous, unsupported, or mismatched `provider/model` → do not start; emit `blocker`/`escalation` to `human`, set thread `status: waiting-human`, `next_actor: human`.
5. Threads: `YYYYMMDD-NNN-slug`; messages: immutable `YYYYMMDD-HHMMSS-NNNZ-<from>-to-<to>-<type>.md`; one `to_role` baton-holder; observers in `cc_roles`; `valid_for` staleness gate; `to_session: new` for independent reviews/audits.
6. Locks: `.agents/coms/locks/<resource>.lock.md` with owner + TTL; release and record restore state; never overlap an active lease.
7. Guardrails: loop breaker (`round > 3` or 2 identical failures → escalate to `human`), no secrets in coms, no fabricated numbers, no inferred `git push` or destructive actions.
8. Subagents never self-approve; planner/main session validates results and owns plan status updates.
9. External AI is pack-only (`external-auditor`): the immutable, secret-free packet lives only in the thread's `pack/` (`00_INSTRUCTIONS.md`, `01_PROMPT.md`, numbered sources, `PACK_ALL.md`, `MANIFEST.sha256`); the request uses `to_session: new`, `channel: external-web`, `external_service`, declared `model`, `access: pack-only`, `pack_ref`, `pack_sha256`, and `pack_manifest`; the human relays; the reply is a new immutable message in the same thread (`from_agent: external/<service>/<model-reported>`, `model_reported`, `relayed_by: human`, `verbatim: true`, relay/external UTC timestamps), never duplicated in the workspace evidence dir; treat findings as pack-scoped/advisory and verify workspace-state claims against ground truth.

## Steps (installing)

1. Run `python3 agent_coms_protocol/init_coms.py` from the target workspace root (add `--dry-run` first if unsure).
2. Confirm `--check --json` reports `runtime_ok`, `directives_ok`, `gitignore_ok`, `version_ok` true.
3. Run `--validate .agents/coms` (empty runtime is valid).
4. Remove the old boilerplate folders / runtime if migrating from the archived protocols; keep `.agents/` as the single runtime location.
5. Upgrading an existing runtime: run `--backup`, then run the init with `--force` to refresh copied `PROTOCOL.md` + templates; existing threads, plans, and locks are preserved and stale directive blocks auto-upgrade.

## Completion criteria

- `.agents/coms/{PROTOCOL.md,templates/,active/,locks/,broadcasts/,archive/}` and `.agents/plans/archive/` exist.
- Directive block `<!-- protocol-block:agent-coms v1.1.0 -->` present in an agent directive file (e.g. `AGENTS.md`).
- `.gitignore` covers the runtime dirs listed in the README.
- If a workspace has active work, a plan exists in `.agents/plans/` with a valid Task division / execution streams section, and any open cross-session work has a thread in `.agents/coms/active/`.
- External-AI threads include the hash-verified `pack/` (`PACK_ALL.md` + `MANIFEST.sha256`), an outbound request with `to_session: new`, and a verbatim inbound reply message in the same thread folder.
