# agent_coms_protocol

Inter-agent coordination and implementation planning for one workspace: threads, immutable messages, locks, subagent streams, and canonical plans.

## 💡 Why use this?

Cross-session work without a shared protocol turns into improvised chat handoffs: two sessions claim the same task, a fresh session acts on a stale commit, a reviewer reviews their own change, and plans live wherever the last agent put them. This protocol gives every agent one transport (`ideas` stay in coms, artifacts stay in their canonical homes) and one plan location.

| Without this protocol | With this protocol |
|---|---|
| Two sessions both act on (or both ignore) the same handoff | One immutable message names one **single baton-holder** role; `THREAD.md` records `next_actor` and `claimed_by` |
| A fresh session executes a stale handoff | Every message carries `valid_for` (branch / commit / plan version); mismatch produces a `blocker`, not silent execution |
| The author reviews their own change; a subagent runs on the wrong model | `to_session: new` forces an independent session; every subagent stream declares its exact `provider/model` and fails closed if missing |
| Two sessions collide on one GPU, service, or working tree | `.agents/coms/locks/` leases serialize shared resources with owner + TTL |
| A web AI needs to audit a bounded artifact set but has no workspace access | `external-auditor` receives only a thread-local, secret-free `pack/` with hashes; the human relays and the reply is stored verbatim in the same thread |
| Plans and context are scattered / lost on compaction | Plans live in `.agents/plans/<slug>-YYYY-MM-DD.md`; same-role rollover carries a 4-bullet checkpoint |

**Core idea:** coordination is a **transport layer**, not a second project record. `.agents/coms/` stores only intent, deltas, verdicts, blockers, and locks — plans, code, and evidence stay in their canonical homes (`.agents/plans/`, git, the workspace evidence directory, e.g. `.agents/report/` or `results/`).

---

## Quick Start

```bash
# 1. Install into the target workspace (from the workspace root)
python3 agents-boilerplate/agent_coms_protocol/init_coms.py

# 2. Verify
python3 agents-boilerplate/agent_coms_protocol/init_coms.py --check --json
python3 agents-boilerplate/agent_coms_protocol/init_coms.py --validate .agents/coms
```

Or tell your agent:

> *"Read `agent_coms_protocol/README.md` and set up the Agent Coms Protocol."*

Install is idempotent: a second run prints `[SKIP]`/`[OK]` and never overwrites existing threads, plans, locks, or templates (use `--force` to refresh copied templates/spec, or `--dry-run` to preview).

Upgrading an existing runtime (e.g. from v1.2 to v1.3): run `--backup` first, then `init_coms.py --force` to refresh the copied `PROTOCOL.md` and templates; existing threads, plans, and locks are untouched. A stale directive block (`agent-coms v1.0.0` → `v1.1.0`) is upgraded automatically in place.

---

## Folder layout

```text
agent_coms_protocol/            # boilerplate source (committed)
├── README.md
├── AGENT_COMS_PROTOCOL.md      # full numbered spec
├── SKILL.md                    # agent trigger/step card
├── init_coms.py                # zero-dep Python 3 bootstrap + validator
├── templates/
│   ├── THREAD.md
│   ├── message.md
│   ├── lock.md
│   └── subagent-brief.md
└── examples/
    ├── good/                   # valid workspace + external-AI threads, message, lock, pack
    └── bad/                    # one invalid fixture per rule
```

Runtime, created in the adopting workspace:

```text
.agents/
├── coms/
│   ├── PROTOCOL.md             # copied from AGENT_COMS_PROTOCOL.md
│   ├── templates/
│   ├── active/                 # one folder per open thread: YYYYMMDD-NNN-slug/
│   │   └── <thread>/pack/      # optional immutable external-AI packet + MANIFEST.sha256 (§11)
│   ├── locks/                  # exclusive resource leases: <resource>.lock.md
│   ├── broadcasts/             # rare workspace-wide notices
│   └── archive/                # closed/superseded threads (whole folder)
└── plans/
    ├── <slug>-YYYY-MM-DD.md    # active plans
    └── archive/                # finished/rejected plans
```

Gitignore keys added by the init: `.agents/coms/active/`, `.agents/coms/archive/`, `.agents/coms/locks/`, `.agents/coms/broadcasts/`, `.agents/coms/versions.json`.

Workspace-defined artifacts stay where the workspace's `AGENTS.md` puts them — e.g. `.agents/report/` (or `results/`) for evidence, `.agents/handoff/` for single-session handoff files, `.agents/code-map/` for a codebase map. The protocol only fixes `.agents/coms/` and `.agents/plans/`; messages point to other artifacts by path instead of duplicating them.

---

## How it works (short)

1. **Discover** — read `locks/`, `broadcasts/`, and every `active/*/THREAD.md` with `next_actor: <your role>`.
2. **Validate** — claim free or stale (>60 min TTL), no newer reply/supersede, `valid_for` still matches ground truth, exact declared model matches your harness. Mismatch → `blocker`, not silent execution.
3. **Claim** — set `claimed_by`, `claimed_at`, `heartbeat_at`; acquire any needed resource lock.
4. **Act & hand off** — work in canonical artifacts, write a new immutable UTC message, update `THREAD.md` (`next_actor`, clear claim, increment `round` except same-role rollovers), release locks.
5. **Close & archive** — write a `close` message, set `status: closed`, move the thread folder to `archive/`.

Roles: `planner`, `coder`, `executor`, `tester`, `reviewer`, `auditor`, `researcher`, `external-auditor`, `human`.
Full rules — including fresh-session policy, same-role rollovers, fan-out/fan-in, subagent streams, fail-closed model declaration, the external AI channel, and plan conventions — are in [`AGENT_COMS_PROTOCOL.md`](./AGENT_COMS_PROTOCOL.md).

### External AI channel (pack-only, human-relayed)

For an independent audit/review from a web AI that has no workspace access:

- Put the immutable, secret-free packet in the thread folder's `pack/` (`00_INSTRUCTIONS.md`, `01_PROMPT.md`, numbered sources, `PACK_ALL.md`, `MANIFEST.sha256`).
- Send an `audit-req`/`review-req` to `external-auditor` with `to_session: new`, `channel: external-web`, `external_service`, declared `model`, `access: pack-only`, `pack_ref`, `pack_sha256`, and `pack_manifest`.
- A human relays the pack; store the reply verbatim as a new immutable message in the same thread (`from_role: external-auditor`, `from_agent: external/<service>/<model-reported>`, `model_reported`, `relayed_by: human`, `relay_timestamp`, `external_timestamp`, `verbatim: true`, `in_reply_to`). Never duplicate the canonical reply in the workspace evidence directory; external findings are pack-scoped/advisory until verified against ground truth.

### Plans (`.agents/plans/`)

- Active plan: `<slug>-YYYY-MM-DD.md`; archive finished/rejected plans to `.agents/plans/archive/`.
- Required sections: header/status, changelog, task list, objective/findings, **Task division / execution streams**, design, decisions, verification, rollback, out of scope.
- Every plan must declare `stream_mode: single` (default) or `multi` (with independence proof), lane assignments, exact `provider/model` per subagent lane, write scope, locks, evidence paths and gates.
- Only the planner/main session updates plan status; subagents report structured results and never self-approve.

---

## CLI reference

`python3 agent_coms_protocol/init_coms.py`

| Flag | Behavior |
|:---|:---|
| *(no args)* | Create `.agents/coms/` + `.agents/plans/`, copy `PROTOCOL.md` + templates, add gitignore keys, inject the directive block into agent files, stamp version |
| `--dry-run` | Preview every write without touching disk |
| `--check [--json]` | Report install status (`runtime_ok`, `directives_ok`, `gitignore_ok`, `version_ok`, ...) |
| `--validate PATH` | Validate a coms root, thread folder, or single `.md` file (messages, `THREAD.md`, lock files, external-channel fields); verifies `pack_ref` exists and matches `pack_sha256`, checks `pack_manifest` presence, and scans thread-local `pack/` files for secrets; prints errors with `path:line` and exits 1 |
| `--force` | Refresh copied spec/templates and re-write directive block even if present |
| `--yes` | Assume yes to prompts (create `AGENTS.md` if no directive file exists) |
| `--quiet` | Suppress non-essential output |
| `--backup` / `--restore BUNDLE` | Snapshot/restore runtime dirs (`.agents/coms/` + `.agents/plans/`) as a `protocol-backup-agent-coms-<ts>.tar.gz` bundle |
| `--uninstall [--skip-backup]` | Archive-first removal: backup bundle, drop runtime dirs, extract directives, prune gitignore keys |

Example validation:

```bash
python3 agent_coms_protocol/init_coms.py --validate agent_coms_protocol/examples/good   # exit 0
python3 agent_coms_protocol/init_coms.py --validate agent_coms_protocol/examples/bad/missing-valid-for  # exit 1, line-numbered errors
```

---

## Verification before shipping changes

```bash
python3 -m py_compile agent_coms_protocol/init_coms.py
python3 agent_coms_protocol/init_coms.py --help
python3 agent_coms_protocol/init_coms.py --version   # 1.1.0
python3 agent_coms_protocol/init_coms.py --validate agent_coms_protocol/examples/good
for d in agent_coms_protocol/examples/bad/*/; do
  python3 agent_coms_protocol/init_coms.py --validate "$d" && echo "EXPECTED FAIL: $d" || true
done
```

---

## History

This protocol replaces the earlier boilerplates (Traffic-Light teams, Handoff, Question, Tier Routing), which are archived under [`../archive/`](../archive/) for reference. It is ported from the workspace-proven v1.3 protocol and generalizes it: no project names, paths, hosts, hardware, or model IDs.
