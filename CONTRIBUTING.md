# Contributing & Forking Guide

This collection is built to be forked. Each folder is self-contained: copy what you need, adapt it, keep it verifiable. This guide shows how to do that without silently diverging from upstream.

Normative rules live in [`AGENTS.md`](./AGENTS.md) (workspace directives) and [`NEW_PROTOCOL_CHECKLIST.md`](./NEW_PROTOCOL_CHECKLIST.md) (new-protocol requirements). This file doesn't duplicate them — it links them.

---

## 1. Fork and adapt

```bash
# 1. Fork on GitHub (or clone directly for private use)
git clone https://github.com/milkboyinchina/agents-boilerplate.git
cd agents-boilerplate

# 2. Copy only what you need into your project
cp -r agent_coms_protocol code_map_protocol /path/to/your-project/
```

**What's safe to change in your fork:**

* Boilerplate folder names — but follow the naming rule: spaces become `_`, always append `_protocol`.
* Runtime resource names in locks (e.g. `gpu-runtime`) — that's your workspace data.
* CLI defaults (TTL, cadence) to match your team.

**What must stay structurally intact:**

* The **source vs runtime split**: source is the tracked `agent_coms_protocol/` and `code_map_protocol/` folders; runtime is `.agents/coms/` + `.agents/plans/` (gitignore lines ensured by `init_coms.py`) and `.agents/code-map/` (stamp ensured by `init_code_map.py`). Renaming one side without the other breaks installs.
* Message filename/frontmatter schema and exit-code contracts — the validator parses them.
* External-AI channel contract — thread-local `pack/` layout, `channel`/`access` enums, `pack_ref`/`pack_sha256`/`pack_manifest` hashes, `external-auditor` reply invariants (`relayed_by: human`, `verbatim: true`, UTC timestamps) — the validator enforces them.

---

## 2. Verify locally (copy-paste battery)

```bash
# Compile the CLI
python3 -m py_compile agent_coms_protocol/init_coms.py

# Validator fixtures (good passes, every bad fixture must fail with line numbers)
python3 agent_coms_protocol/init_coms.py --version   # current CLI version
python3 agent_coms_protocol/init_coms.py --validate agent_coms_protocol/examples/good
for d in agent_coms_protocol/examples/bad/*/; do
  python3 agent_coms_protocol/init_coms.py --validate "$d" && echo "EXPECTED FAIL: $d" || true
done

# Code Map CLI
python3 -m py_compile code_map_protocol/init_code_map.py
python3 code_map_protocol/init_code_map.py --validate code_map_protocol/examples/good
for d in code_map_protocol/examples/bad/*/; do
  python3 code_map_protocol/init_code_map.py --validate "$d" && echo "EXPECTED FAIL: $d" || true
done

# Bootstrap idempotency (second run must print [SKIP]/[OK], never duplicate)
# -- run init twice in a /tmp scratch dir, as in §3 below.
```

```bash
# 3. Temp-lifecycle pattern (never test bootstraps in this repo)
rm -rf /tmp/opencode/scratch && mkdir -p /tmp/opencode/scratch
cd /tmp/opencode/scratch && printf '# Test\n' > AGENTS.md
python3 /path/to/agents-boilerplate/agent_coms_protocol/init_coms.py --yes
python3 /path/to/agents-boilerplate/agent_coms_protocol/init_coms.py --yes   # idempotent
python3 /path/to/agents-boilerplate/agent_coms_protocol/init_coms.py --check --json
python3 /path/to/agents-boilerplate/agent_coms_protocol/init_coms.py --backup
python3 /path/to/agents-boilerplate/agent_coms_protocol/init_coms.py --uninstall
rm -rf /tmp/opencode/scratch
```

---

## 3. Stay in sync with upstream

```bash
# Once, in your fork:
git remote add upstream https://github.com/milkboyinchina/agents-boilerplate.git

# Regularly:
git fetch upstream
git merge upstream/main   # or: git rebase upstream/main
```

Keep local adaptations in clearly separated commits (rename vs behavior vs data) so upstream fixes merge cleanly. If you change a shared schema, propose it back upstream instead of forking the format.

---

## 4. Conventions (normative sources)

* Folder naming, README benefit sections, runtime gitignore, changelog discipline → [`AGENTS.md`](./AGENTS.md).
* New-protocol requirements (files, CLI parity, verification) → [`NEW_PROTOCOL_CHECKLIST.md`](./NEW_PROTOCOL_CHECKLIST.md).
* User-facing install flow → [`README.md`](./README.md) Quick Start.

---

## 5. What NOT to commit

Runtime state is per-machine and gitignored by `init_coms.py`:

* `.agents/coms/active/` — open threads
* `.agents/coms/archive/` — closed/superseded threads
* `.agents/coms/locks/` — resource leases
* `.agents/coms/broadcasts/` — workspace-wide notices
* `.agents/coms/versions.json` — installed version stamp
* `.agents/code-map/versions.json` — installed version stamp (authored `CODEBASE_MAP.md` and `PROGRESS.md` are committable per workspace policy)
* `__pycache__/`, `*.pyc`

Reviewable history (plans in `.agents/plans/`, archived workflows in docs, evidence under `results/`) **is** committed when the workspace wants an audit trail — check the project's `.gitignore` policy.
