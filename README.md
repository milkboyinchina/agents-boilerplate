# agents-boilerplate

So you're CTO-ing a team of AIs now. Congratulations — middle management, but the employees are tireless and the coffee budget is zero.

This is a collection of reusable, model-agnostic agent tooling and boilerplates for AI coding assistants (Antigravity, Claude Code, Cursor, Gemini, Google AI Studio, Qwen, Codex).

Each folder is self-contained — your agent can copy any of them into a project and implement it there. New here? Skim [`COMPARISON.md`](./COMPARISON.md) first: before/after transcripts per protocol, so you can see what changes before installing anything.

The previously shipped protocols (Traffic-Light teams, Handoff, Question, Tier Routing) are retired and archived under [`archive/`](./archive/) — see [`CHANGELOG.md`](./CHANGELOG.md) for their history. The active protocols are [`agent_coms_protocol/`](./agent_coms_protocol/) (the oldesk-proven inter-agent coordination + planning system: `.agents/coms/` + `.agents/plans/`) and [`code_map_protocol/`](./code_map_protocol/) (durable codebase cartography + per-area progress ledger: `.agents/code-map/`).

---

## ⚡ Quick Start

```bash
# 1. Place the collection inside your workspace (clone, Download ZIP, or copy the folder in)
git clone https://github.com/milkboyinchina/agents-boilerplate.git

# 2. Keep it out of your project's commits (add to .gitignore if it exists —
#    create it if it doesn't; the init CLI below also ensures this line)
agents-boilerplate/
```

```markdown
# 3. Ask your agent to implement it
"Read `agents-boilerplate/agent_coms_protocol/README.md` and implement it in this workspace."
```

```bash
# 4. Agent runs the init — you verify with --check
python3 agents-boilerplate/agent_coms_protocol/init_coms.py
python3 agents-boilerplate/agent_coms_protocol/init_coms.py --check --json
python3 agents-boilerplate/agent_coms_protocol/init_coms.py --validate .agents/coms

# 5. Optional: code map (durable map + progress ledger)
python3 agents-boilerplate/code_map_protocol/init_code_map.py
python3 agents-boilerplate/code_map_protocol/init_code_map.py --check --json
python3 agents-boilerplate/code_map_protocol/init_code_map.py --validate .agents/code-map
```

Standalone fallback (project can't carry the collection): copy the protocol folder to root instead — `cp -r agents-boilerplate/agent_coms_protocol ./` — then run `python3 agent_coms_protocol/init_coms.py` with root-level paths.

### Reinstall / upgrade (already installed? read this)

Upgrades are boring on purpose — everything is idempotent:

```bash
# 0. Check whether you're stale
python3 agents-boilerplate/agent_coms_protocol/init_coms.py --check

# 1. Snapshot first (bundle records the version)
python3 agents-boilerplate/agent_coms_protocol/init_coms.py --backup

# 2. Refresh the collection (pull, re-copy, or re-download over the old one)
git -C agents-boilerplate pull   # or: cp -r /fresh/agents-boilerplate ./agents-boilerplate

# 3. Re-run the init with --force to refresh copied spec/templates
python3 agents-boilerplate/agent_coms_protocol/init_coms.py --force
```

What survives: plans, threads, locks, archived evidence, and `AGENTS.md` blocks (re-runs print `[SKIP]`/`[OK]`, never duplicate or overwrite existing runtime data). Stale directive blocks from older versions are auto-replaced in place. What changes: CLI behavior, copied spec/templates, and directive wording pick up the new version when `--force` refreshes them (existing threads/plans/locks are still preserved). Without `--force`, the init reports differing copied files with `[SKIP] ... use --force to refresh`. The same lifecycle flags exist for `code_map_protocol/init_code_map.py` (backups use `protocol-backup-code-map-<ts>.tar.gz`).

### Uninstall (leaving? read this)

Removal is archive-first — data is never silently destroyed:

```bash
python3 agents-boilerplate/agent_coms_protocol/init_coms.py --uninstall
# → backup bundle (protocol-backup-agent-coms-<ts>.tar.gz), runtime dropped,
#   directives extracted, gitignore lines pruned. Delete the bundle to finish.
# --skip-backup destroys without archiving (explicit only).
# --restore <bundle> brings it back (merge; --force overwrites).
```

Re-running `--uninstall` is a no-op.

---

## 📦 Available Boilerplates

| Folder | Purpose |
|---|---|
| [`agent_coms_protocol/`](./agent_coms_protocol/) | Inter-agent coordination + planning: `.agents/coms/` threads, immutable messages, locks, subagent streams, external-AI pack-only channel (`external-auditor`), `.agents/plans/` |
| [`code_map_protocol/`](./code_map_protocol/) | Durable codebase cartography: `.agents/code-map/` 14-section `CODEBASE_MAP.md` snapshot + `PROGRESS.md` ledger (`mapped → planned → implemented → verified`) |

What changes for you (your mileage may vary — heuristics, not invoices):

- `agent_coms_protocol/` — **Cross-session work stops being guesswork: plans live in one place, every handoff names one baton-holder, stale work blocks instead of silently running, and external web-AI audits travel as hash-verified pack-only packets with a verbatim reply in the thread.**
- `code_map_protocol/` — **Agents stop re-discovering the same repo every mission: one anchored map answers "what is this, where is it, where do I change it?" and one ledger says how far each area got.**

Retired protocols (kept for reference only, no longer installed): [`archive/handoff_protocol/`](./archive/handoff_protocol/), [`archive/question_protocol/`](./archive/question_protocol/), [`archive/tier_routing_protocol/`](./archive/tier_routing_protocol/), [`archive/traffic_light_protocol/`](./archive/traffic_light_protocol/). See [`COMPARISON.md`](./COMPARISON.md) for before/after transcripts.

### Token cost: with vs without

Methodology: ~4 chars/token heuristic for a "typical mission" baseline; actuals vary by model, tokenizer, question length, and session habits — **your mileage may vary**, treat percentages as directional. Single trivial questions are net-negative for every protocol (just ask bare yes/no); fixed directive blocks (~8 lines each) amortize to noise over a real session.

| Protocol | Without (est.) | With (est.) | Saving | Pros / cons |
|:---|:---|:---|:---|:---|
| Agent Coms | ~400–600 per cross-session handoff (re-brief, repeated dead ends, duplicate work) | ~200–350 (thread header + immutable message + structured report) | ~30–50% on handoff | + kills ambiguity and stale work; − thread overhead on tiny tasks |
| Code Map | ~350–550 per re-orientation (re-scan repo, re-find entry points, repeat audit findings) | ~150–250 (read 14-section map + ledger row) | ~30–50% on re-orientation | + durable anchors and change map; − map must be refreshed when code changes |

---

## 🤝 Agent Coms Protocol

A workspace-scoped coordination and planning system for multi-session, multi-harness agent work:

- **Coordination stays in `.agents/coms/`** — one folder per thread (`YYYYMMDD-NNN-slug`), immutable UTC messages, fixed roles, single baton-holder, `valid_for` staleness gate, `to_session: new` for independent review/audit, resource locks with TTL, heartbeat/reclaim.
- **Plans live in `.agents/plans/`** — `<slug>-YYYY-MM-DD.md`, archive in `.agents/plans/archive/`, required sections including a mandatory **Task division / execution streams** section.
- **Subagents** — `stream_mode: single` by default; `multi` only when declared with disjoint write scope and no shared exclusive resource. Every stream declares an exact `provider/model`; missing, unsupported, or mismatched models fail closed and escalate to `human`.
- **Guardrails** — loop breaker (`round > 3` or 2 identical failures → escalate), no secrets in coms, no fabricated numbers, no inferred `git push` or destructive actions.
- **External AI channel** — pack-only `external-auditor` exchanges: immutable, secret-free thread-local `pack/` (`00_INSTRUCTIONS.md`, `01_PROMPT.md`, numbered sources, `PACK_ALL.md`, `MANIFEST.sha256`) with `pack_ref`/`pack_sha256` fields, `to_session: new`, human relay, and a verbatim reply stored as an immutable comms message in the same thread (`relayed_by: human`, `verbatim: true`; no duplicate in the evidence dir); findings stay advisory until checked against ground truth.
- **Zero-dependency CLI** — `init_coms.py` installs the layout and templates, injects directives, validates messages/threads/locks (`--validate`), and handles backup/restore/uninstall.

### Usage

See [Quick Start](#-quick-start): copy the folder, then `python3 agent_coms_protocol/init_coms.py`. Or tell your agent:

> *"Read `agent_coms_protocol/AGENT_COMS_PROTOCOL.md` and set up the Agent Coms Protocol."*

---

## 🧭 Code Map Protocol

A durable, read-only description of the codebase as it exists today, plus a per-area progress ledger:

- **Map stays in `.agents/code-map/CODEBASE_MAP.md`** — provenance header (`Generated`, `Repository`, `Baseline commit`, `Toolchain used for measurements`, `Verification at time of writing`) and 14 required sections: what the project is, size at a glance, top-level folder map, file-by-file map, dependency graph, runtime data flow, concurrency & lock ownership, resource & memory bounds, build & platform matrix, test map, deployment & operations map, where to change what, code health snapshot, keeping this document current.
- **Progress ledger in `.agents/code-map/PROGRESS.md`** — table `Area | State | Evidence | Notes`, states fixed to `mapped → planned → implemented → verified`; the planner/main session owns promotions and evidence is mandatory.
- **Anchors + measured numbers only** — cite `path:line`; counts come from recorded commands; never fabricate numbers or write secrets.
- **Zero-dependency CLI** — `init_code_map.py` installs the layout and templates, injects directives, validates the map and ledger (`--validate`), and handles backup/restore/uninstall.

### Usage

See [Quick Start](#-quick-start): copy the folder, then `python3 code_map_protocol/init_code_map.py`. Or tell your agent:

> *"Read `code_map_protocol/CODE_MAP_PROTOCOL.md` and map this codebase."*

---

## 🗺️ Future roadmap

Structural change landed: runtime state now lives under `.agents/` (`.agents/coms/`, `.agents/plans/`, `.agents/code-map/`).

`code_map_protocol/` shipped on 2026-12-31 (renamed from the planned `architect_protocol/`).

Six protocols on the drawing board (tracked in [`TODO.md`](./TODO.md), tackle order + proposals linked there — design questions open, nothing built yet):

- **`agent_builder_protocol/`** — agent scaffolding installer: populate empty workspaces (or upgrade existing ones) with the right `AGENTS.md`, rules, and skills for the stack.
- **`prompt_cache_protocol/`** — prefix-stability for LLM prompt caching: stable-first file layouts + an auditor, so cached input tokens hit and misses drop.
- **`memory_protocol/`** — long-term memory across sessions: handoff saves one session, this one remembers everything learned across missions.
- **`decision_protocol/`** — decision records: plans capture *what*, this captures *why* (numbered, statused, annotated onto the code map).
- **`release_protocol/`** — release gates: version, changelog, migration notes, rollout/rollback.
- **`onboarding_protocol/`** — guided codebase tours for newcomers, generated from the code map.

---

## 📝 Changelog

See [`CHANGELOG.md`](./CHANGELOG.md) for the agent execution log and version history.

---

## 📄 License

Provided as-is for internal agent tooling and workspace bootstrapping.
