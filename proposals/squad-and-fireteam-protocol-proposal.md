# RFC: Squad Protocol & Pluggable Tactical Engines (Rev 2.0.2)

> **Status**: `CONSENSUS APPROVED / RFC v2.0.2`  
> **Target**: `agents-boilerplate`  
> **Architecture**: Tactical Military Doctrine (Squad Leader `Sarge` orchestrating Pluggable Sector Teams)  
> **Target Packages**: `squad_protocol/` (Independent Layer 2 Orchestration Layer) & `traffic_light_protocol/` (Pluggable Layer 1 Tactical Engine)  
> **Runtime Root**: `.agent/protocol/` (Unified runtime workspace for plans, queues, and agent state)  
> **Tracked Contracts**: `shared_contracts/` (Tracked at repository root for OpenAPI, DTOs, and schemas)  
> **Author**: Antigravity AI Engineering Architecture Team  
> **Consensus Reviewers**: Claude Sonnet 5.5 (Anthropic), DeepSeek V3 (DeepSeek)  
> **Date**: 2026-10-21  

> ⚠️ **Status: ALPHA — active development and testing.** `squad_protocol/` (Phase 1) is **not yet implemented**; this document is an RFC/design spec under active revision. Interfaces, paths, and schemas may change without migration guarantees. **Not recommended for production use.** The Traffic-Light Protocol (`traffic_light_protocol/`) that it plugs into is stable at v2.1.0.

---

## 1. Executive Summary & Problem Context

The `traffic_light_protocol` (Traffic-Light v2.0.0) established a rigorous, audit-first planning and execution loop (`Green ➔ Amber ➔ Red`). However, its centralized design (`plan.md`, `defects.md`, and single working tree) creates a **single-threaded waterfall bottleneck** when applied to enterprise monorepos (e.g. MilkTechERP) with multiple decoupled microservices:

1. **Serialized Contention**: Only one task can be planned, executed, and audited at a time.
2. **Multi-Agent Collision**: Parallel subagents collide on `.git/index.lock`, `plan.md`, `.plan_hash`, and the root `CHANGELOG.md`.
3. **Context Window Saturation**: Loading an entire monorepo plan into one agent burns excessive tokens and degrades prompt attention across irrelevant sectors.
4. **Interactive Freeze**: If an orchestrator agent personally writes code in a sector, the human interface freezes for the duration of compilation and test runs.

**RFC Rev 2.0.2** establishes a decoupled, 2-tier architectural hierarchy where **`squad_protocol` is completely independent of `traffic_light_protocol`**:
- **Squad Protocol (`squad_protocol/`)**: An independent Layer 2 multi-agent orchestrator managing sector boundaries, sector concurrency leases, question triage (`questions.jsonl`), and commit serialization (`sarge-commitd`).
- **Pluggable Sector Engines**: A team deployed to a sector can run any execution engine: a direct subagent, a pair-programming subagent, or a Traffic-Light team (`traffic_light_protocol/`), without Squad imposing a hard-coded internal team structure.

---

## 2. Doctrinal 2-Tier Architecture

```mermaid
flowchart TD
    User["👤 Developer / Commander"] <--> Sarge["🎖️ SARGE at Command Post (Primary Session)\n• Sole human-facing interface (/sarge)\n• Real-time SitRep & Cartography\n• Question & Conflict Mediation\n• sarge-commitd Sole Committer"]

    subgraph TrackedRoot["Tracked in Git (Permanent Project Assets)"]
        Contracts["📄 shared_contracts/\n(OpenAPI YAMLs, DTOs, Event Schemas)"]
        RootLog["📝 CHANGELOG.md\n(Maintained solely by Sarge with Horizon block)"]
    end

    subgraph SquadEchelon["🎖️ The Squad (Independent Layer 2 Orchestrator)"]
        S_REG[".agent/protocol/squad_workspace/squad_registry.json\n(Teams, Sector Bounds, Lease State)"]
        CommitD["⚙️ sarge-commitd\n(Deterministic Git Commit Daemon)"]
        Q_Queue["❓ questions.jsonl\n(Durable Question Queue)"]
    end

    subgraph PluggableTeams["⚡ Concurrent Field Subagents (Pluggable Sector Engines)"]
        FT_A["Team Alpha (TA) — backend/services/inventory/\n[Engine: traffic_light_protocol (TA-Green ➔ TA-Amber ➔ TA-Red)]"]
        FT_B["Team Bravo (TB) — backend/services/sales_crm/\n[Engine: direct-subagent (Autonomous Single Worker)]"]
        FT_C["Team Charlie (TC) — backend/services/finance/\n[Engine: custom / pair-subagents]"]
    end

    Sarge --> S_REG & CommitD & Q_Queue
    Sarge --> RootLog
    S_REG --> FT_A & FT_B & FT_C
    FT_A & FT_B & FT_C -.->|"Read Only"| Contracts
    CommitD -.->|"Serialized Commit & Land"| TrackedRoot
```

### The Clean Decoupling Principle
> *"Squad Protocol manages sectors, concurrency, question routing, and commits. It does not dictate how code is written inside a sector. A sector may run Traffic-Light Protocol, a single autonomous subagent, or any other engine. Conversely, Traffic-Light Protocol functions 100% standalone with zero Squad dependencies."*

---

## 3. Organizational Echelons & Pluggable Engines

### Echelon 1: Tactical Execution Engines (Pluggable)
- **Standalone `traffic_light_protocol/`**: 3-role verification cycle (`Green ➔ Amber ➔ Red`) for rigorous auditing. Operates standalone in `.agent/protocol/traffic_light_workspace/` for single tasks with zero Squad overhead, or mounts into a squad sector via `--workspace <path> --prefix <callsign>`.
- **Standalone Subagent**: A single focused agent operating autonomously inside its leased sector directory.
- **Custom / Pair Engines**: Multi-agent pairs, test-driven loops, or specialized review workflows.

### Echelon 2: The Squad (Domain & Multi-Team Orchestrator)
- Coordinates multiple concurrent teams across decoupled directory sectors on a single git branch.
- **Squad Leader (`Sarge`) Split**:
  1. **`Sarge (LLM)`**: Stationary Command Post (HQ). Manages human dialogue, Question Protocol mediation, executive SitRep narrative, and subagent dispatch. Never touches git directly.
  2. **`sarge-commitd` (Deterministic Python Daemon/CLI)**: Sole git commit authority, atomic queue claims, sector boundary validation, and changelog consolidation.

### Standardized Short Call-Signs:
To prevent prompt token bloat and enable deterministic routing:
- **Team Alpha**: `TA-Green`, `TA-Amber`, `TA-Red` (bound to `backend/services/inventory/`)
- **Team Bravo**: `TB-Green`, `TB-Amber`, `TB-Red` (bound to `backend/services/sales_crm/`)
- **Team Charlie**: `TC-Green`, `TC-Amber`, `TC-Red` (bound to `backend/services/finance/`)
- **Team Delta**: `TD-Green`, `TD-Amber`, `TD-Red` (bound to `backend/services/logistics/`)
*(Supported aliases: `Team Alpha Green`, `TA-Green`, `A-Green`).*

---

## 4. Operational Mechanisms & Guardrails

### Mechanism 1: Human-Agent Interaction Doctrine (Sarge as Default Interface)
- **The Principle**: The user interacts **exclusively with Sarge by default** via the main chat or `/sarge <objective>`.
- The user is shielded from managing 6+ individual agents. Sarge decomposes objectives, allocates sectors, briefs fireteams, and aggregates progress.
- **Directed Delegation**: Users can explicitly direct Sarge (`/sarge order --team alpha use PostgreSQL 16`) or invoke a team's loop directly (`/team alpha`).

### Mechanism 2: Subagent Concurrency Doctrine (Command Post vs Field Operatives)
- **The Doctrine**: Sarge acts as the stationary **Command Post (HQ)** and remains in the primary conversation session.
- **Subagent Dispatch**: Where supported by the agent harness (`invoke_subagent`), Sarge delegates tactical fireteam execution to background subagents:
  - Each active Fireteam runs in its own subagent with an **isolated, clean context window** bounded strictly to its sector.
  - Sarge never freezes while teams are coding or running test suites.
  - Massive token savings: Low-level compiler errors and test outputs do not flood the primary session.
- **Graceful Fallback**: If subagents are unavailable, Sarge falls back to serialized single-session execution.

### Mechanism 3: Changelog-as-Queue & Atomic Rename-Claim
- **Zero-Database Design**: The squad changelog fragment is simultaneously the **commit request**, the **Red QA attestation**, the **queue entry**, and the source for `CHANGELOG.md`.
- **Directory Layout**:
  ```text
  .agent/protocol/squad_workspace/teams/team_alpha/changelog/
  ├── pending/
  │   ├── 01J8XYZ.json           # Ready for commit (submitted by TA-Amber, certified by TA-Red)
  │   └── 01J8XYZ.claim.json     # Atomically claimed by sarge-commitd
  ├── history/
  │   ├── 01J8ABC.json           # Landed and committed
  │   └── 01J8DEF.stale.json     # Content hash drifted; rejected
  └── CHANGELOG.md               # Generated preview for Team Alpha
  ```
- **Atomic Claim Protocol**:
  1. `TA-Amber` calls `./squad-ctl commit submit`, writing `pending/<id>.json`.
  2. `sarge-commitd` claims the fragment via atomic filesystem rename:
     `os.replace("pending/<id>.json", "pending/<id>.claim.json")`.
  3. **Instant Crash Recovery**: On boot, any orphan `*.claim.json` is inspected against git log. If already committed, it is finalized; if uncommitted, it is safely re-queued.

### Mechanism 4: Single-Branch Commit Authority (`sarge-commitd`)
- In a single workspace on a single git branch, concurrent `git commit` commands cause `.git/index.lock` collisions.
- **Commit Authority Matrix**:
  | Actor | May Run `git add` / `git commit`? | Action Allowed |
  | :--- | :---: | :--- |
  | **Green Agents** | ❌ **Never** | Read-only; drafts `plan.md` |
  | **Amber Agents** | ❌ **Never** | Edits sector files; calls `./squad-ctl commit submit` |
  | **Red Agents** | ❌ **Never** | Read-only audit; signs Red attestation |
  | **Sarge (LLM)** | ❌ **Never** | User dialogue, SitRep, contract proposals |
  | **`sarge-commitd`** | ✅ **SOLE COMMITTER** | Validates sector paths, runs `git commit --only -- <paths>`, updates root `CHANGELOG.md` |

### Mechanism 5: TOCTOU Defense & Sector Sealing
- To prevent Amber from modifying code after Red passes:
  1. Red calculates a cryptographic `content_hash` over all changed sector files and signs the attestation.
  2. Upon submit, the sector is **sealed** (read-only in tool layer).
  3. At landing time, `sarge-commitd` independently recomputes `content_hash`. If any byte changed, the landing is aborted and the fragment moves to `history/<id>.stale.json`.
  4. Constraint: At most **one pending fragment per team** at any time.

### Mechanism 6: Sector Boundary Enforcement & Anchor Gate
- In `squad_registry.json`, each team declares its sector directory (e.g. `backend/services/inventory/**`).
- **Enforcement (`squad-ctl sarge check-sectors`)**:
  1. Canonical path normalization (`realpath`, symlink resolution) guarantees no parent/child overlap.
  2. Validates that every Surgical Anchor in a team's `plan.md` falls strictly within its assigned sector.
  3. Edit-layer containment: Edit tools block any write outside the active team's sector.

### Mechanism 7: Durable vs. Ephemeral State Split
- **Tracked in Git (Permanent Project Assets)**:
  - `shared_contracts/`: OpenAPI YAMLs, JSONSchemas, DTOs, and event payloads that production code and CI compile against.
  - `CHANGELOG.md`: The project-root consolidated changelog, maintained solely by Sarge.
  - `.agent/rules/` and `.agent/skills/`.
- **Ignored Runtime State (`.agent/protocol/**`)**:
  - `squad_workspace/` (`plan.md`, `defects.md`, `gaps.md`, staging changelog queues, `questions.jsonl`, locks).

### Mechanism 8: Command & Control Protocol (Sarge Orders & Dispatch Board)
- **No Rogue Plans**: When operating under a Squad, Fireteams cannot execute uncoordinated work. Every `plan.md` in Squad Mode **must bind to an authorized `Order-ID`** issued by Sarge.
- **The Ephemeral Dispatch Board (`teams/team_<callsign>/orders/`)**:
  ```text
  .agent/protocol/squad_workspace/teams/team_alpha/orders/
  ├── active_order.md            # The current task order written by Sarge
  ├── report.md                  # Team status, progress notes, and amendment proposals
  └── archive/                   # Completed orders history
  ```
- **Order Lifecycle (`active_order.md`)**:
  `ISSUED` ➔ `ACKED` ➔ `PLANNING` ➔ `EXECUTING` ➔ `AUDITING` ➔ `COMPLETED`.

### Mechanism 9: Cross-Sector Operations & Shared Root Governance (`sarge_owned_paths`)
- **Cross-Sector Requests**: If Team Alpha needs an endpoint from Team Bravo, Alpha files a request in `orders/report.md`. Sarge mediates the contract update in `shared_contracts/` and issues an order to Team Bravo. Direct cross-edits are strictly blocked.
- **Shared Root Files (`sarge_owned_paths`)**: Root files (`package.json`, `go.mod`, `docker-compose.yml`, root DB migrations, CI configs) are owned solely by Sarge. Sarge edits them directly or issues temporary exclusive locks.

### Mechanism 10: Sarge Question Protocol Mediation (`questions.jsonl`)
- Fireteams never prompt the user directly while running under a Squad.
- Questions are appended to `.agent/protocol/squad_workspace/questions.jsonl` with IDs and default fallbacks.
- Fireteam tasks park as `blocked-on-Qn` and proceed to other work (non-blocking).
- Sarge aggregates open questions and presents consolidated turns:
  > *`Q1!. [Team Alpha: Inventory] Proceed with PostgreSQL schema migration? (a/proceed b/review)`*  
  > *`Q2. [Team Bravo: CRM] Preferred contact sync cadence? (a/webhook b/cron-5m c/manual)`*

### Mechanism 11: Mandatory Horizon & Next Actions in Changelogs
- Every changelog entry (both in squad staging and in root `CHANGELOG.md`) must conclude with the **MilkTechERP Horizon block**:
  ```markdown
  #### 📍 Horizon & Next Actionable Tasks
  1. **Immediate Next Step**: [Exact command or immediate action]
  2. **Unfinished Work & Staged Plans**: [Staged tasks, branches, or queued runs]
  3. **Open Defects & Backlog Gaps**: [Ledger defect status or process gaps]
  ```
- When `sarge-commitd` lands an entry, it synthesizes the Horizon block into the root `CHANGELOG.md`.

### Mechanism 12: Mono-Workspace Core with Optional Adversarial Red Isolation
- **Default (Mono-Workspace)**: The user, Sarge, Green Agents, Amber Agents, and Red Agents operate inside a single primary workspace (`<repo-root>/`).
- **Optional Air-Gap (`--red-isolated`)**: For strict security, fuzzing, or destructive testing, Red Agents can optionally run in an independent, isolated workspace (separate clone or container). Communication flows across workspace boundaries via `.agent/protocol/redteam/inbox|outbox` packets.

### Mechanism 13: Model Assignment Doctrine (Human-Governed & Local Tier Scoping)
- **Zero Brittle Registries**: Model providers and variants (especially in tools like OpenCode with 20+ DeepSeek variations) update within days. The protocol eliminates brittle global model catalogs and stale cron checking scripts.
- **Track 1: Local LLMs / Private Clusters (`tier_routing_protocol`)**:
  - The `tier_routing_protocol` is explicitly scoped for **Local / Self-Hosted LLMs** (e.g. Ollama, vLLM, private endpoints) where models are stable and curated **by hand by the developer**. Zero automated background decay scripts.
- **Track 2: Cloud / Dynamic Tool Subagents (Interactive Human Governance)**:
  - If a user runs `/sarge dispatch --team alpha --model <exact_id>`, Sarge uses that model directly.
  - If no model is pre-specified, **Sarge never guesses** (preventing accidental credit consumption on expensive OpenRouter variants). Sarge asks the user in a 1-line turn:
    > *`Q1!. [Team Alpha] Which model should this subagent run on? (a/inherit-active b/flash c/pro d/custom: <id>)`*
  - The default is always **`inherit`** (inheriting whatever model is currently active in the user's IDE or session). Zero configuration needed.

### Mechanism 14: Cost & Model-Tier Guidance (advisory, sector-scoped)
- **Sector-scoped planning makes free-planner misses cheaper to catch** (the sector boundary narrows the file set), but the same cost asymmetry as the Traffic-Light Protocol applies: the sector planner + sector reviewer re-read ~90% of the same files, and `execute-amberteam` is 5–10× heavier than planning.
- **Role guidance (mirrors Traffic-Light `TRAFFIC_LIGHT_PROTOCOL.md`):**
  - `execute-amberteam` → lowest adequate model for the sector (strong anchors make free/low-cost models reliable).
  - Sector `plan-greenteam` + `review-greenteam` → frontier/paid model by default, **or** a free/low-cost model **only if** it records the pre-flight in task Notes: (a) load any applicable domain skill if present, else skip; (b) grep all consumers of any removed/renamed key within the sector; (c) `--validate-plan` exits 0. `review-greenteam` emits a soft warning when pre-flight is unrecorded.
  - T3 architectural / cross-consumer sector plans → strong model plans once, skip `review-greenteam`. Routine T2 sector work → free planner + 1-turn APPROVE review.
- **Anti-pattern (Workflow A):** free sector planner skips validation/grep → paid reviewer rewrites the whole sector plan. Avoid — costs *more* paid tokens than the strong model planning once.
- **No model IDs in this RFC** (Mechanism 13 governs assignment; availability/pricing churn too fast). Cost guidance stays role-based; concrete mapping lives in the harness/router the operator uses.

---

## 5. File System Topology

```
=== [PRIMARY MONO-WORKSPACE] (Sarge, User, Green & Amber Agents) ===
<project-root>/
├── .gitignore                                  # contains .agent/protocol/
├── CHANGELOG.md                                # TRACKED: Master changelog (Sarge-maintained)
├── shared_contracts/                           # TRACKED: OpenAPI, DTOs, Event schemas
│   ├── openapi/
│   │   ├── inventory_v1.yaml
│   │   └── crm_v1.yaml
│   └── events/
│       └── order_created_v1.json
├── .agent/
│   ├── rules/                                  # TRACKED: Agent directives
│   ├── skills/                                 # TRACKED: Agent skills
│   └── protocol/                               # IGNORED: ALL runtime state
│       ├── versions.json                       # Protocol versions registry
│       ├── redteam/                            # Packet exchange bridge to Red
│       │   ├── inbox/                          # Packets returned by Red (attestations)
│       │   └── outbox/                         # Packets dispatched to Red (requests)
│       ├── traffic_light_workspace/            # Standalone Traffic-Light mode
│       │   ├── plan.md
│       │   ├── defects.md
│       │   └── gaps.md
│       └── squad_workspace/                    # Squad Orchestration mode
│           ├── squad_registry.json             # NATO teams & sector bounds
│           ├── questions.jsonl                 # Durable question mediation queue
│           └── teams/
│               ├── team_alpha/
│               │   ├── orders/                 # Command & Control board
│               │   │   ├── active_order.md     # Current mission order from Sarge
│               │   │   ├── report.md           # Team status & amendment proposals
│               │   │   └── archive/
│               │   ├── changelog/              # In-flight queue & history
│               │   │   ├── pending/
│               │   │   └── history/
│               │   └── fireteam_workspace/     # Tactical loop for Team Alpha
│               │       ├── plan.md
│               │       ├── defects.md
│               │       └── gaps.md
│               └── team_bravo/
│                   ├── orders/                 # Command & Control board
│                   │   ├── active_order.md
│                   │   ├── report.md
│                   │   └── archive/
│                   ├── changelog/
│                   │   ├── pending/
│                   │   └── history/
│                   └── fireteam_workspace/     # Tactical loop for Team Bravo
│                       ├── plan.md
│                       ├── defects.md
│                       └── gaps.md

=== [ISOLATED RED WORKSPACE (OPTIONAL)] (Red Adversarial Agents — Separate Dir / Container) ===
<project-root>-red/
├── .agent/
│   └── protocol/
│       └── redteam/
│           ├── config.yml                      # side: red, peer_workspace: /path/to/mono
│           ├── inbox/                          # Incoming audit request packets from Amber
│           ├── outbox/                         # Outgoing signed red_attestation packets
│           └── defects.md                      # Red defect ledger
```

---

## 6. CLI Command Reference (`squad-ctl` / `manage_squad.py`)

| Command | Action | Key Flags | Exit Codes |
|:---|:---|:---|:---|
| `dispatch` | Provision an isolated NATO Fireteam with bound sector. | `--team <alpha...>` (req), `--sector <path>` (req), `--template <generic\|backend...>` | `0`: OK, `3`: Sector overlap |
| `retire` | Archive completed team workspace and release NATO callsign. | `--team <callsign>`, `--archive`, `--force` | `0`: Retired, `4`: Pending fragments |
| `sarge order` | Sarge issues formal task order to a team (`active_order.md`). | `--team <callsign>`, `--objective "..."`, `--contracts [...]` | `0`: Issued, `1`: Team not active |
| `team orders` | Team checks/acknowledges active order from Sarge. | `--team <callsign>`, `--ack` | `0`: Read / Acked |
| `team report` | Team submits progress, roadblocks, or amendment proposals to Sarge. | `--team <callsign>`, `--status <status>`, `--note "..."` | `0`: Recorded |
| `audit request` | Amber cuts audit packet to Red's inbox across workspace boundary. | `--team <callsign>`, `--task <id>` | `0`: Dispatched |
| `audit attest` | Red certifies sector in isolated workspace; signs `red_attestation`. | `--team <callsign>`, `--verdict <PASS\|FAIL>` | `0`: Signed, `1`: Defects open |
| `commit submit` | Amber submits certified changelog fragment to landing queue. | `--team <callsign>`, `--message <msg>` | `0`: Submitted, `5`: Attestation mismatch |
| `sarge sitrep` | Output consolidated situation report across all active teams. | `--json`, `--brief` | `0`: Success |
| `sarge check-sectors` | Audit active teams for path overlaps and verify plan anchor boundaries. | `--strict` | `0`: Clean, `3`: Overlap / boundary violation |
| `sarge verify-contracts` | Validate shared contracts in `shared_contracts/`. | `--strict`, `--json` | `0`: Valid, `6`: Syntax or binding error |
| `sarge land` | `sarge-commitd` drains queue, verifies hashes, executes git commit, updates root changelog. | `--next`, `--all` | `0`: Landed, `7`: Git/merge error |
| `--check` | Standard workspace health check per repo contract. | `--json`, `--quiet` | `0`: Healthy, `1`: Misconfigured |
| `--backup` | Snapshot `squad_workspace` into tar.gz bundle. | None | `0`: Backup written |
| `--restore` | Restore from backup bundle. | `BUNDLE`, `--force` | `0`: Restored |
| `--uninstall` | Archive and cleanly remove squad protocol runtime. | `--skip-backup` | `0`: Removed |

---

## 7. Implementation Roadmap

1. **Phase 0: Runtime Root Migration (`.protocol/` ➔ `.agent/protocol/`) & Engine Prep**:
   - Update `RUNTIME_ROOT = ".agent/protocol"` across all 4 existing inits (`init_teams.py`, `handoff.py`, `init_questions.py`, `resolve_model.py`).
   - Implement backward-compatible non-destructive migration (`.protocol/` ➔ `.agent/protocol/`).
   - Parameterize `init_teams.py` with `--workspace <path>` and `--prefix <TA|TB...>`.
   - Wire `archive_completed_plan()` auto-archive trigger into `generate_plan()`.
   - Update `AGENTS.md` and `NEW_PROTOCOL_CHECKLIST.md` with v2.0.0 rules and the MilkTechERP Horizon changelog standard.
2. **Phase 1: `squad_protocol/` Core Scaffolding**:
   - Implement `squad_protocol/manage_squad.py` and executable `./squad-ctl`.
   - Build `dispatch`, `retire`, atomic path normalization, and `squad_registry.json` management.
   - Set up root `shared_contracts/` template directory.
3. **Phase 2: Command & Control and Subagent Orchestration**:
   - Implement `sarge order`, `team orders`, and `team report` ephemeral dispatch board.
   - Implement durable `questions.jsonl` queue and Sarge question mediation.
   - Codify subagent invocation harness rules for Sarge.
4. **Phase 3: `sarge-commitd` & Landing Queue**:
   - Implement `changelog-as-queue` with atomic filesystem `os.replace` rename-claims.
   - Implement TOCTOU `content_hash` verification and sector sealing.
   - Implement `sarge land` git commit pipeline and root `CHANGELOG.md` consolidation.
5. **Phase 4: Full Verification Suite & Documentation**:
   - Unit and integration tests (concurrent dispatch, sector boundary violations, orphan claim crash recovery, contract validation).
   - Documentation (`README.md`, `SKILL.md`, `SQUAD_PROTOCOL.md`) and version registration.
