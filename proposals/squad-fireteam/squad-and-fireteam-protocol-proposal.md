# RFC Proposal: Decoupled Squad Protocol & Fireteam Protocol (Traffic-Light)

> **Status**: `PROPOSAL / REVISED`  
> **Target**: `agents-boilerplate`  
> **Target Package**: `squad_protocol/` (Layer 2) & `green_amber_red_team_protocol/` (Layer 1 Fireteam Engine)  
> **Runtime Root**: `.agent/protocol/` (Consolidated agent workspace for rules, skills, and protocol runtime)  
> **Source Session**: MilkTechERP Architectural Scaling (`71e26103-67b9-48e0-94ce-8490e9808227`)  
> **Target Brainstorm Session**: `40b1e23a-7888-40f3-adbb-c6f4649b30fe` (agents-boilerplate workspace)  
> **Author**: Antigravity AI Engineering Architecture Team  
> **Date**: 2026-10-21  

---

## 1. Problem Statement: The "Single-Threaded Waterfall" Bottleneck

Currently, the `green_amber_red_team_protocol` (Traffic-Light v1.6.1) operates around a single centralized plan (`plan.md`) and a single defect ledger (`defects.md`).

When an enterprise project scales to a modular, multi-domain architecture (e.g. MilkTechERP Phase 3 with Inventory, CRM, Logistics, Finance, and AI Email Gateway):
1. **Single-Threaded Contention**: Only one task can be planned, executed, and audited at a time.
2. **Waterfall Progression**: Running Green ➔ Amber ➔ Red sequentially across 5+ independent modules forces the team into a serialized Waterfall progression rather than true Agile velocity.
3. **Multi-Agent / Subagent Collisions**: If multiple agents or subagents attempt to work in parallel on different services, they collide on `plan.md` state, `.plan_hash`, `defects.md`, and git working trees.
4. **Context & Token Bloat**: Loading an entire monorepo plan into one agent burns excessive tokens and degrades prompt attention across irrelevant domains.

---

## 2. Proposed Architecture: Decoupled 2-Tier Taxonomy

We propose a clean 2-tier architectural hierarchy modeled after military doctrine and agile feature teams:

```mermaid
flowchart TD
    Sarge["🎖️ SARGE (Squad Orchestrator Agent)"]

    subgraph SquadTier["Tier 2: Squad Protocol (Agile Domain & Multi-Team Orchestrator)"]
        S_REG[".agent/protocol/squad_workspace/squad_registry.json\n(Domain Boundaries & Shared Contracts)"]
        SQ_INV["Squad Alpha: Inventory\n(backend/services/inventory/)"]
        SQ_CRM["Squad Bravo: Commercial CRM\n(backend/services/sales_crm/)"]
        SQ_FIN["Squad Charlie: Finance & Tax\n(backend/services/finance/)"]
    end

    subgraph FireteamTier["Tier 1: Fireteam Protocol (Active Tactical Execution)"]
        FT_INV["Fireteam Alpha\n🟢 A-Green ➔ 🟡 A-Amber ➔ 🔴 A-Red"]
        FT_CRM["Fireteam Bravo\n🟢 B-Green ➔ 🟡 B-Amber ➔ 🔴 B-Red"]
        FT_FIN["Fireteam Charlie\n🟢 C-Green ➔ 🟡 C-Amber ➔ 🔴 C-Red"]
    end

    Sarge --> S_REG
    S_REG --> SQ_INV & SQ_CRM & SQ_FIN
    SQ_INV --> FT_INV
    SQ_CRM --> FT_CRM
    SQ_FIN --> FT_FIN

    Sarge -.->|"Targeted Directive (e.g. Test Overlap)"| FT_CRM
```

### The Clean Composition Principle
> *"If you only need a Fireteam, you use it 100% standalone with zero overhead. If you need a Squad, the Squad orchestrates multiple Fireteams."*

---

## 3. Layer Breakdown

### Layer 1: Fireteam Protocol (Traffic-Light Tactical Engine)
- **Role**: Smallest tactical execution unit composed of 3 specialized **Agents** (not "teams"):
  - **🟢 Green Agent (`<Squad>-Green`, e.g. `A-Green`)**: Planner / Architect (researches specs, sets surgical anchors, verifies drift).
  - **🟡 Amber Agent (`<Squad>-Amber`, e.g. `A-Amber`)**: Implementer / Coder (executes surgical edits, runs tests).
  - **🔴 Red Agent (`<Squad>-Red`, e.g. `A-Red`)**: Adversarial QA Auditor (attacks code in isolated sandbox, reports defect logs).
- **Scope**: Single objective / micro-feature / single defect fix within an assigned domain sector.
- **Independence & Reusability**:
  - Operates standalone in `.agent/protocol/green_amber_red_workspace/` (or mounted inside a squad folder).
  - Uses the battle-tested Traffic-Light v1.6.1 engine (`init_teams.py`) with zero code duplication.

### Layer 2: Squad Protocol (Domain & Multi-Team Orchestrator)
- **Role**: Provisions, isolates, and coordinates multiple independent Fireteams operating concurrently across decoupled subsystem boundaries.
- **The Orchestrator Agent**: Formally designated as **`Sarge`** (Squad Leader). `Sarge`:
  1. Provisions and retires squad sectors.
  2. Mediates all human communications (Question Protocol).
  3. Verifies sector boundary defense and inter-squad contract stability.
  4. Delivers consolidated executive **SitReps** (Situation Reports) to the user.
  5. Coordinates inter-squad integration and branch reconciliation.

---

## 4. Operational Mechanisms & Guardrails

### Mechanism 1: Sarge Question Protocol Mediation
- **The Problem**: If `A-Green`, `B-Amber`, and `C-Red` execute concurrently via subagents, each prompting the user directly would cause prompt collisions, user overwhelm, and broken `Q1, Q2...` monotonic counters.
- **The Governance**:
  - **Sarge is the sole human-facing agent**. Fireteam agents do not prompt the user directly while running under a Squad.
  - Fireteams log blocker inquiries to their local workspace (`fireteam_workspace/questions.json`) or yield them back to Sarge.
  - Sarge aggregates open questions into a single consolidated turn prefixed by callsign:
    > *`Q4!. [Alpha: Inventory] Proceed with database migration? (a/proceed b/review)`*  
    > *`Q5. [Bravo: CRM] Preferred contact sync cadence? (a/webhook b/cron-5m c/manual)`*
  - This strictly preserves the conversation-scoped monotonic numbering of the Concise Question Protocol.

### Mechanism 2: Strict NATO Callsign Binding
- **Strict NATO Phonetic Alphabet (`alpha` through `zulu`)**:
  - Zero arbitrary names (e.g. `squad_inventory` is prohibited).
  - Exactly 26 deterministic squad slots (`alpha`, `bravo`, `charlie`, `delta`, ..., `zulu`).
  - Standardized short call-sign prefixes (`A`, `B`, `C`, `D`...):
    - **Squad Alpha**: `A-Green`, `A-Amber`, `A-Red`
    - **Squad Bravo**: `B-Green`, `B-Amber`, `B-Red`
    - **Squad Charlie**: `C-Green`, `C-Amber`, `C-Red`
  - Saves prompt tokens and enables unambiguous agent routing across tools.
- **Explicit Command Binding (Concurrency-Safe)**:
  - Eliminates auto-increment race conditions when multiple agents launch simultaneously.
  - Binding requires explicit callsign and sector:
    ```bash
    ./squad-ctl dispatch --squad alpha --sector backend/services/inventory/
    ./squad-ctl dispatch --squad bravo --sector backend/services/sales_crm/
    ```

### Mechanism 3: Sector Boundary Locks & Surgical Anchor Verification
- **Domain Sectoring**: In `squad_registry.json`, each squad is bound to an exact directory sector:
  ```json
  {
    "squad": "alpha",
    "sector": "backend/services/inventory/",
    "allowed_paths": ["backend/services/inventory/**", "docs/inventory/**"]
  }
  ```
- **The Sector Gate (`squad-ctl sarge check-sectors`)**:
  1. **Overlap Audit**: Verifies that no two active squads claim overlapping paths or files.
  2. **Anchor Guard**: Verifies that every Surgical Anchor in a squad's `plan.md` falls strictly within that squad's `allowed_paths`.
  3. **Violation Policy**: If `A-Amber` attempts an edit on `backend/services/sales_crm/api.py`, anchor validation **fails immediately with exit code 1**.

### Mechanism 4: Shared Contract Governance (`shared_contracts/`)
- **Location**: `.agent/protocol/squad_workspace/shared_contracts/` (e.g. `openapi/`, `events/`, `dto/`).
- **Rules of Engagement**:
  - Shared contracts are **frozen** during Fireteam execution. Fireteam agents cannot modify shared contracts mid-flight.
  - Changes to contracts require a dedicated architectural turn mediated by Sarge.
- **Verification (`squad-ctl sarge verify-contracts`)**:
  - Validates OpenAPI / JSONSchema syntax.
  - Verifies that referenced DTOs and event payloads match declared consumers and producers in `squad_registry.json`.

### Mechanism 5: Zero-Duplication Engine Mount (`init_teams.py`)
- Standalone and Squad modes share the **identical Python core**.
- `init_teams.py` accepts:
  - `--workspace <path>`: Points to `.agent/protocol/squad_workspace/squad_<callsign>/fireteam_workspace/` instead of default `.agent/protocol/green_amber_red_workspace/`.
  - `--prefix <A|B|C...>`: Automatically brands agents as `A-Green`, `A-Amber`, `A-Red` in plan headers, anchors, and changelogs.
- Standalone usage remains completely untouched and lightweight.

### Mechanism 6: Distributed Changelog & Sarge Consolidation
- **The Problem**: If multiple squads working in parallel concurrently edit the root `CHANGELOG.md`, git merge conflicts and chronological interleaving races occur immediately.
- **The Governance**:
  - **Squad Scope**: Fireteams write changelog entries **strictly to their own squad directory**:
    `.agent/protocol/squad_workspace/squad_<callsign>/CHANGELOG.md`.
  - **Sarge Scope**: **Sarge is the sole author/maintainer of the root `CHANGELOG.md`**.
  - **Mandatory Horizon & Next Actions**: Every changelog entry (both within squads and in the consolidated root `CHANGELOG.md`) MUST conclude with a **`#### 📍 Horizon & Next Actionable Tasks`** subsection:
    1. **Immediate Next Step**: The exact next command or action to run.
    2. **Unfinished Work & Staged Plans**: Active, planned, or unmerged tasks.
    3. **Open Defects & Backlog Gaps**: Known defects or open process gaps.
  - **Consolidation**: During squad reconciliation (`squad-ctl sarge merge --squad <callsign>` or `squad-ctl sarge consolidate-changelogs`), Sarge extracts unmerged entries from each squad's `CHANGELOG.md`, prefixes them with `[Squad <Callsign>: <Sector>]`, validates author format `<model id> (<app name>)`, preserves the Horizon block, and consolidates them into the project-root `CHANGELOG.md`.

---

## 5. Runtime Workspace Layout (`.agent/protocol/`)

Per the unified workspace standard, all agent rules, skills, and protocol runtime state live under `.agent/protocol/`:

```
<project-root>/
├── .gitignore                                  # contains .agent/protocol/ (single line)
├── .agent/
│   ├── rules/                                  # agent rules
│   ├── skills/                                 # agent skills
│   └── protocol/                               # ALL runtime state lives here
│       ├── versions.json                       # protocol versions registry
│       ├── green_amber_red_workspace/          # (Standalone Fireteam mode)
│       │   ├── plan.md
│       │   ├── defects.md
│       │   └── gaps.md
│       └── squad_workspace/                    # (Squad Orchestration mode)
│           ├── squad_registry.json             # NATO registry & domain bindings
│           ├── shared_contracts/               # Frozen inter-squad schemas & DTOs
│           │   ├── openapi/
│           │   └── events/
│           ├── squad_alpha/
│           │   ├── CHANGELOG.md                # Squad Alpha internal execution log
│           │   └── fireteam_workspace/         # Dedicated loop for Squad Alpha
│           │       ├── plan.md
│           │       ├── defects.md
│           │       └── gaps.md
│           ├── squad_bravo/
│           │   ├── CHANGELOG.md                # Squad Bravo internal execution log
│           │   └── fireteam_workspace/         # Dedicated loop for Squad Bravo
│           │       ├── plan.md
│           │       ├── defects.md
│           │       └── gaps.md
│           └── squad_charlie/
│               ├── CHANGELOG.md                # Squad Charlie internal execution log
│               └── fireteam_workspace/         # Dedicated loop for Squad Charlie
│                   ├── plan.md
│                   ├── defects.md
│                   └── gaps.md
```

---

## 6. Registry Schema (`squad_registry.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "version": "1.0.0",
  "orchestrator": "Sarge",
  "squads": {
    "alpha": {
      "callsign": "Alpha",
      "prefix": "A",
      "sector": "backend/services/inventory/",
      "allowed_paths": [
        "backend/services/inventory/**",
        "tests/inventory/**"
      ],
      "agents": {
        "green": "A-Green",
        "amber": "A-Amber",
        "red": "A-Red"
      },
      "status": "active",
      "dispatched_at": "2026-10-21T12:00:00Z",
      "active_plan_id": "alpha-inv-20261021-1200"
    },
    "bravo": {
      "callsign": "Bravo",
      "prefix": "B",
      "sector": "backend/services/sales_crm/",
      "allowed_paths": [
        "backend/services/sales_crm/**",
        "tests/sales_crm/**"
      ],
      "agents": {
        "green": "B-Green",
        "amber": "B-Amber",
        "red": "B-Red"
      },
      "status": "active",
      "dispatched_at": "2026-10-21T12:05:00Z",
      "active_plan_id": "bravo-crm-20261021-1205"
    }
  }
}
```

---

## 7. CLI Command Reference (`squad-ctl` / `manage_squad.py`)

The entry point lives at `squad_protocol/manage_squad.py` with an executable wrapper `./squad-ctl`:

| Command | Action | Key Flags | Exit Codes |
|:---|:---|:---|:---|
| `dispatch` | Provision an isolated squad with bound sector and Fireteam workspace. | `--squad <callsign>` (req), `--sector <path>` (req), `--template <generic\|backend...>` | `0`: Created, `1`: Sector overlap / invalid callsign |
| `retire` | Archive completed squad workspace and release NATO callsign. | `--squad <callsign>`, `--archive`, `--force` | `0`: Retired, `1`: In-progress tasks uncommitted |
| `sarge sitrep` | Output consolidated situation report across all active squads. | `--json`, `--brief` | `0`: Success |
| `sarge check-sectors` | Audit active squads for path overlaps and verify plan anchor boundaries. | `--strict` | `0`: Clean, `1`: Overlap / boundary violation |
| `sarge verify-contracts` | Validate shared contracts in `shared_contracts/`. | `--strict`, `--json` | `0`: Valid, `1`: Syntax or binding error |
| `sarge consolidate-changelogs` | Ingest completed squad changelogs into the root `CHANGELOG.md`. | `--squad <callsign>`, `--all` | `0`: Consolidate OK, `1`: Parse error |
| `sarge merge` | Validate sector diffs and reconcile completed squad branch into main. | `--squad <callsign>` | `0`: Clean merge, `1`: Merge conflict |
| `--check` | Standard workspace health check per repo contract. | `--json`, `--quiet` | `0`: Healthy, `1`: Misconfigured |
| `--backup` | Snapshot `squad_workspace` into tar.gz bundle. | None | `0`: Backup written |
| `--restore` | Restore from backup bundle. | `BUNDLE`, `--force` | `0`: Restored |
| `--uninstall` | Archive and cleanly remove squad protocol runtime. | `--skip-backup` | `0`: Removed |

---

## 8. Implementation Phases

1. **Phase 0: Runtime Root Migration (`.protocol/` ➔ `.agent/protocol/`)**:
   - Update `RUNTIME_ROOT` across all existing protocol inits (`init_teams.py`, `handoff.py`, `init_questions.py`, `resolve_model.py`).
   - Update `.gitignore` line from `.protocol/` to `.agent/protocol/`.
   - Update authoring directives in `AGENTS.md` and `NEW_PROTOCOL_CHECKLIST.md`.
2. **Phase 1: Fireteam Parameterization (`init_teams.py`)**:
   - Add `--workspace <path>` and `--prefix <A|B...>` flags to `init_teams.py`.
   - Test standalone vs mounted fireteam execution.
3. **Phase 2: `squad_protocol/` Core Scaffolding**:
   - Create `squad_protocol/` structure (`manage_squad.py`, `README.md`, `SKILL.md`, `SQUAD_PROTOCOL.md`).
   - Implement `dispatch`, `retire`, `squad_registry.json` management, and standard CLI flags.
4. **Phase 3: Sarge Orchestration & Guards**:
   - Implement `sarge sitrep`, `sarge check-sectors`, and `sarge verify-contracts`.
   - Fixtures in `squad_protocol/examples/` (clean multi-squad vs overlapping sector collision).
5. **Phase 4: Multi-Agent Tooling & Verification**:
   - Verification suite: compilation, idempotency, sector violation rejection, full lifecycle test.
   - Changelog entry & root `README.md` registration.
