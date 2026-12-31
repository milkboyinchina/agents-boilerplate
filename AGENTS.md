# AGENTS.md — agents-boilerplate workspace

Agent directives for this boilerplate collection repo.

<!-- protocol-block:agent-coms v1.0.0 -->
### 🤝 Agent Coms Protocol (`.agents/coms/` + `.agents/plans/`)

1. **Coordination only in coms**: cross-session work uses `.agents/coms/` threads (fixed roles, immutable UTC messages, single baton-holder, `valid_for` staleness gate, `to_session: new` for independent reviews). Skip coms for trivial 1-turn work.
2. **Plans live in `.agents/plans/`**: named `<slug>-YYYY-MM-DD.md`; archive finished/rejected plans to `.agents/plans/archive/`; never `/tmp` or `~/.opencode`.
3. **Mandatory plan streams section**: every plan has `Task division / execution streams` with `stream_mode: single` (default) or `multi` (declared with disjoint write scope and no shared exclusive resource), lane task assignments, per-lane write scope/locks/evidence/gates.
4. **Fail-closed model declaration**: every subagent stream declares its exact `provider/model` in the plan, brief, thread and message; no default or inheritance; missing/unsupported/mismatched = do not start, escalate to `human`.
5. **Lock shared resources**: acquire `.agents/coms/locks/<resource>.lock.md` before exclusive access; respect TTL/heartbeat; release and record restore state.
6. **Guardrails**: loop breaker at round > 3 or 2 identical failures -> escalate to `human`; no secrets in coms; no fabricated numbers; no inferred `git push` or destructive actions.
<!-- /protocol-block:agent-coms -->

### 📏 Boilerplate Authoring Rules (this repo)

1. **Folder naming**: spaces become `_`, always append `_protocol` (e.g. `agent_coms_protocol/`). Never kebab-case, never bare names. All runtime state lives under `.agents/` (`.agents/coms/`, `.agents/plans/`) — unmistakably distinct from source folders by construction; one-letter differences are a defect.
2. **Listing order**: protocol-listing tables and sections are alphabetical by protocol folder name. Retired protocols live under `archive/` and are not active boilerplates.
3. **README benefit section**: every boilerplate README carries `## 💡 Why use this?` right after the intro — one-line benefit plus a `Without this protocol | With this protocol` comparison table.
4. **Runtime gitignore**: each bootstrap CLI ensures its runtime gitignore lines at init (idempotent, skip-if-present, stale per-path lines pruned); source folders stay committed. Users opt out by deleting the lines.
5. **Changelog**: every change logged in `CHANGELOG.md` reverse-chronological order; author MUST follow `<model id> (<app name>)` format (e.g. `Gemini 3.8 Flash (Antigravity)`, `Muse Spark (OpenCode)`); never rewrite history entries. Every entry MUST conclude with the MilkTechERP `#### 📍 Horizon & Next Actionable Tasks` block detailing 1. Immediate Next Step, 2. Unfinished Work, and 3. Open Defects.
6. **New protocols**: follow `NEW_PROTOCOL_CHECKLIST.md` before first commit.
7. **Retired protocols**: `handoff_protocol/`, `question_protocol/`, `tier_routing_protocol/`, and `traffic_light_protocol/` were archived under `archive/` on 2026-12-31 and replaced by `agent_coms_protocol/`. Do not install or reference them for new work; their history remains in `archive/` and `CHANGELOG.md`.
