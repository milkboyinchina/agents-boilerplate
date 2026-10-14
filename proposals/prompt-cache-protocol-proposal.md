# Proposal: `prompt_cache_protocol/` — Prefix-Stability Protocol for LLM Prompt Caching (Q4-d/Q5-b/Q6-a)

> **Scope.** New boilerplate `prompt_cache_protocol/` in `agents-boilerplate/`, provider-agnostic (Anthropic + OpenAI + Gemini + Grok), CLI-audited conventions (auditor, no live usage import), existing 4 protocols untouched (migration guide only). Planning only — no source changes in this step.

## Problem

All providers cache on **exact prefix match** (minima: 1024 tokens Anthropic/OpenAI, 4096 Gemini; OpenAI 128-token increments; discounts up to 90%). Any volatile byte at position N invalidates everything after N. Our workspaces put the most-volatile bytes first: `plan.md` timestamps/status on lines 1–6, whole-file `state.json`/`heartbeat.json` rewrites, mid-file task-table/anchor/defect edits, timestamped packet/handoff filenames. Result: chronic cache misses on the most-read files every turn.

## What this proposes

- **Stability-ordering rules**: stable-first / volatile-last in every agent-read file; append-only logs over in-place edits; deterministic serialization (`sort_keys`); volatile stamps in footers, never headers; stable filenames + `latest` pointers instead of timestamped paths for active files.
- **Per-provider breakpoint table**: Anthropic explicit `cache_control` / auto mode; OpenAI automatic + `prompt_cache_key` routing discipline; Gemini 4096-token floor; Grok stable conv-ID. Plus silent-invalidator grep list (`datetime.now` in prompts, early UUIDs, nondeterministic dumps, per-turn full re-lists).
- **`audit_cache.py` (zero-dep)**: `--check` / `--json` / `--quiet` / `--validate <file>` scoring prefix stability (volatile-prefix bytes, mid-file edit detection, filename volatility, marker churn) with violations + stable-prefix token estimate. Good/bad fixtures in `examples/`.
- **`templates/plan_cached.md`**: opt-in cache-friendly plan shape (stamps footer, append-only status/anchor log) + stable `AGENTS.md` block convention (version outside hashed span, never reorder blocks).
- **Honest boundary**: the protocol cannot set API breakpoints (harness owns the call) — it maximizes *cacheable* prefix bytes and documents harness config; no live hit-rate measurement (deferred).

## Files (per NEW_PROTOCOL_CHECKLIST.md)

`prompt_cache_protocol/{README.md, PROMPT_CACHE.md, SKILL.md, audit_cache.py, templates/plan_cached.md, examples/{good_plan.md, bad_plan.md}}` + root README row + CHANGELOG entry + AGENTS.md directive block.

## Verification

`py_compile`; fixtures (good passes, bad fails with line numbers); sandbox lifecycle (init → audit → `--validate` → idempotent re-run); repo-wide stale-name grep.

## Deferred

- Q5-c: live usage import measuring real hit/miss rates.
- Q6-b: retrofitting the 4 existing protocols (migration guide ships instead).
- Harness-level breakpoint/session-key config for OpenCode/Antigravity.
