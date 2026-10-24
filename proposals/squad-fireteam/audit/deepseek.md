## 📝 Consensus Review: Squad & Fireteam Protocol (Traffic-Light v2.0.0)
- **Reviewer**: DeepSeek — Principal AI Systems Architect / Multi-Agent Orchestration Review
- **Model**: DeepSeek (DeepSeek chat model family)
- **Date**: 2026-10-21
- **Scope**: Full RFC as supplied, plus all amendments agreed during the review cycle.
- **Verdict**: **APPROVE-WITH-AMENDMENTS** — architecture is sound; the amended design is internally consistent and implementable; seven P1 items must be written into a v2.0.1 RFC before Green planning begins.

> **Revision note**: This document supersedes R1–R3 in full. The three material changes since R1 are: (a) commit authority moved from "Amber commits locally" to a **single Sarge-owned commit daemon** because the deployment is a single working tree on a single branch; (b) the queue is **not** a database and **not** a separate status file — it is the squad's **changelog fragments**, claimed by **rename**; (c) the rendered `CHANGELOG.md` is a **derived artifact**, which retires the brittle-markdown-parsing concern (old P2 #8) entirely.

---

### 1. Architectural Merits & Strengths

The 2-tier separation is directionally correct and addresses the real bottleneck: a single global `plan.md` / `defects.md` loop does not scale across independent monorepo domains.

- **Clear tactical vs. operational separation.** Fireteam = Green/Amber/Red execution loop. Squad = domain orchestration, sector ownership, contracts, and user-facing reporting.
- **Sector-scoped context.** Restricting each squad to a sector is the right primary defense against token bloat and cross-domain collisions.
- **Reusable Fireteam engine.** `--workspace` and `--prefix` are the correct shape for zero-duplication mounting, provided standalone mode does not import Squad-only state.
- **Explicit callsign binding.** Deterministic NATO callsigns are better than auto-increment names for concurrent dispatch — conditional on atomic registry updates.
- **Contract-first integration.** Frozen shared contracts are the right architectural instinct for decoupled squads.
- **CLI as control plane.** `squad-ctl` / `manage_squad.py` is the correct place to enforce invariants rather than relying on agent goodwill.
- **Changelog-as-queue (new in R4).** The squad changelog fragment is simultaneously the commit request, the Red attestation record, the queue entry, and the consolidation source for Sarge. One artifact, one state machine, no database, and the atomic claim is a filesystem `rename`. This is the cleanest part of the resulting design and it emerged from the squad-changelog question — it should be credited in the RFC.

The concept is worth proceeding with. The remaining P1 items are specification gaps, not architectural objections.

---

### 2. Critical Flaws & Edge Cases (Ranked P1 / P2 / P3)

#### P1 — Blocking before implementation

1. **Durable vs. ephemeral state is not distinguished in the topology.**
   - The topology places `shared_contracts/`, `squad_registry.json`, and squad changelogs under `.agent/protocol/`, which the RFC's `.gitignore` covers. `shared_contracts/` is a durable source of truth, not runtime state — it must be tracked, reviewed, and diffable.
   - **Partially resolved by R4**: squad changelog fragments become the durable queue source, so they must live in a **tracked** path (e.g. `squad_<name>/changelog/`), not under an ignored runtime tree. Under the default single-tree model, ignored runtime files (`plan.md`, `defects.md`, locks) remain visible to all squads, so this is now a *durability and audit* problem rather than a visibility problem.
   - **Requirement**: split `.agent/protocol/runtime/**` (ignored: active plans, defects, gaps, locks, daemon audit) from tracked artifacts (`shared_contracts/`, changelog fragments, protocol rules/skills, version config).

2. **Squad/Fireteam cardinality is ambiguous.**
   - The RFC says a Squad orchestrates *multiple* Fireteams, but the topology shows exactly one `fireteam_workspace/` per squad, and callsigns are `A-Green` rather than `A1-Green`.
   - **Requirement**: either define Squad = one active Fireteam per domain (simplest, and consistent with the "one pending changelog fragment per squad" commit rule), or introduce `fireteam_id` with `squad_alpha/fireteams/alpha-1/` and callsigns `A1-Green`. The commit queue's one-in-flight rule depends on this choice.

3. **Explicit NATO binding does not by itself eliminate dispatch races.**
   - `dispatch --squad alpha --sector …` avoids auto-increment naming races only if `squad_registry.json` is updated atomically. Concurrent dispatches can still race on read-modify-write, overlap checks, and callsign release.
   - Overlap checks must canonicalize paths (`realpath`, symlinks, case sensitivity, trailing separators) and reject parent/child overlaps (`backend/services/**` vs `backend/services/inventory/**`).
   - **Requirement**: registry lock (or `tmp + os.replace` compare-and-swap) around dispatch; canonical path normalization; explicit parent/child overlap rejection; callsign release only via `retire`.

4. **Sector "locks" are plan-time checks, not enforcement.**
   - `check-sectors` validates anchors in `plan.md`, but Amber can still edit outside its sector through a direct tool call unless the edit wrapper rejects out-of-sector paths.
   - Line-number Surgical Anchors are unstable under concurrent edits.
   - **Requirement**: enforce sector containment in the **edit/patch tool layer**, verify the actual diff before apply, and upgrade anchors to symbol + content hash + AST selector + optional line hint. Fail closed on drift.

5. **Git model and commit authority are undefined — now resolved in design, must be written into the RFC.**
   - The deployment is a **single working tree on a single branch**. Branch-per-squad is not possible in one workspace, and `sarge merge` is meaningless in that model. The RFC's concurrency language ("Fireteams operating concurrently") must be narrowed: Green and Red phases run concurrently; Amber **edits** may target disjoint sectors concurrently, but **commits are serialized** — by git's index lock whether or not the protocol plans for it.
   - **Resolved design (R4)**: a single deterministic daemon, `sarge-commitd`, is the **sole committer**. Amber edits and calls `squad-ctl commit submit`, which writes a **changelog fragment**. The daemon claims it by **renaming** the file, commits with `git commit --only -- <paths>`, then renames it into `history/`. No database, no `STATUS` file, no heartbeat lockfile.
   - **Requirement**: adopt the commit-authority matrix and fragment schema in Amendment 4. Amber must **never** run `git add` or `git commit`. `git add -A` and `git commit -a` are prohibited repo-wide.

6. **Sarge is an LLM in the commit path — split the roles.**
   - The RFC makes Sarge the sole human-facing agent and (implicitly) the commit owner. Using the LLM for commit execution is a correctness hazard and a single point of failure: a crash mid-turn loses state, a hallucination commits the wrong thing.
   - **Requirement**: `Sarge (LLM)` handles mediation, SitRep summarization, and contract-change narrative only. `sarge-commitd` (deterministic Python) owns the queue and runs git. If the LLM Sarge crashes, commits still flow. If the daemon crashes, orphan `.claim.json` files are recovered on restart.

7. **Red attestations are not pinned to content — TOCTOU hole.**
   - If Red passes at T1 and Amber edits at T2, an unstipulated commit at T3 lands untested code.
   - **Requirement**: Red's pass certificate records a `content_hash` over the changed sector paths. `commit submit` requires an attestation whose hash matches the working tree, and the daemon **recomputes** at commit time, moving the fragment to `history/<id>.stale.json` on mismatch. At most **one pending fragment per squad**, enforced at submit.

#### P2 — Serious operational risks

8. ~~**Markdown changelog parsing is brittle.**~~ **Resolved by design (R4).** The `CHANGELOG.md` is now **generated** from `history/*.json` fragments via `squad-ctl changelog render`. Structured fragments are the source of truth; the Horizon block is a structured field, not parsed prose. CI verifies the rendered file matches the fragments. Sarge's root consolidation reads the same fragments.

9. **Shared contract freeze is too absolute.**
   - "Frozen during Fireteam execution" blocks urgent breaking changes and has no break-glass path; additive changes should not require a full architectural turn.
   - **Requirement**: semver contracts; freeze only breaking changes; additive changes allowed with notification; `sarge contract-change --breaking --squads …` pauses affected squads, runs consumer-driven contract tests, and records impact.

10. **Migration from `.protocol/` to `.agent/protocol/` is underspecified.**
    - **Requirement**: `squad-ctl migrate`, dual-read fallback for one version, backup, deprecation warnings, and `AGENT_PROTOCOL_ROOT` override. Careful `.gitignore` split so tracked artifacts stay tracked.

11. **NATO 26-slot ceiling and callsign canonicalization.**
    - **Requirement**: define `A ≡ Alpha`; allow retired-slot reuse after `retire`; document >26 concurrent squads as out of scope (or add `Alpha-2` namespacing).

12. **CLI automation contract is weak.**
    - Exit code `1` is overloaded across sector overlap, invalid callsign, lock conflict, contract error, parse error, and git failure. `retire --force` can discard pending audit state.
    - **Requirement**: distinct exit codes (`0` ok, `2` usage, `3` sector overlap, `4` lock/index conflict, `5` contract error, `6` parse error, `7` git/merge error), plus `--dry-run`, `--json`, and idempotent commands.

13. **Red sandbox and audit trail are underspecified.**
    - **Requirement**: Red runs against a read-only copy/overlay, no network by default, resource limits, secrets redaction; audit output is durable (fragment `history/` plus `_daemon/audit.jsonl`).

#### P3 — Important, non-blocking

14. No JSON Schema for `squad_registry.json`, changelog fragments, or contract manifests.
15. No observability model: correlation IDs across Green→Amber→Red→commit; daemon loop metrics; queue age in `sarge sitrep`.
16. No cross-sector integration-test gate: sector isolation can pass unit tests while breaking cross-domain flows. Add integration contract tests to the merge/commit gate.
17. Shared root files (lockfiles, CI config, migrations, package manifests) cannot be sector-bound. Define explicit shared-resource ownership under Sarge and a lock for them.
18. Path canonicalization edge cases: Windows paths, case-insensitive filesystems, symlinks, submodules, glob semantics.
19. No documented constraint set: **one commit daemon, one branch, one pending fragment per squad**. These must be explicit, because relaxing any of them requires revisiting the rename-claim protocol.

---

### 3. Concrete Recommended Amendments

Fold the following into a v2.0.1 RFC before Green planning.

1. **Split durable from ephemeral state.**
   - Tracked: `shared_contracts/`, squad `changelog/` fragments, protocol rules/skills, version config.
   - Ignored runtime: `.agent/protocol/runtime/**` — active `plan.md`, `defects.md`, `gaps.md`, locks, `_daemon/audit.jsonl`.

2. **Disambiguate cardinality.** State explicitly whether a Squad hosts one or many Fireteams. Default recommendation: **one active Fireteam per squad**, which aligns with the one-pending-fragment commit rule. If many are required, add `fireteam_id` to the fragment schema and to workspace paths.

3. **Harden dispatch.** Registry lock or atomic compare-and-swap; canonical path normalization; parent/child overlap rejection; enforce sector containment in the edit tool, not only `check-sectors`; upgrade Surgical Anchors to symbol + content hash + AST selector + optional line hint.

4. **Commit Authority Policy (replaces all earlier versions).**

   | Actor | May commit? | What |
   |:---|:---|:---|
   | **Amber** | **No** `git add`/`git commit` | Edits working tree; calls `squad-ctl commit submit` |
   | **Green** | No code commits | Durable plan artifacts only if tracked |
   | **Red** | Never implementation code | Audit artifacts and attestations only |
   | **Sarge (LLM)** | Never runs git | Mediation, SitRep, contract narrative |
   | **`sarge-commitd`** | **Sole committer** | Implementation commits, shared-contract commits, root changelog consolidation, release tags |
   | **Standalone Fireteam** | Same wrapper, no daemon required | Local single-sector commits via `squad-ctl commit submit --local` |

   **Queue = changelog fragments, claimed by rename.**

   ```text
   squad_alpha/changelog/
   ├── pending/
   │   ├── 01J8XYZ.json           # ready_to_commit
   │   └── 01J8XYZ.claim.json     # daemon claimed (orphan ⇒ crash recovery)
   ├── history/
   │   ├── 01J8ABC.json           # committed
   │   ├── 01J8DEF.stale.json     # content hash drifted
   │   └── 01J8GHI.aborted.json   # manually cancelled
   └── CHANGELOG.md               # GENERATED — never hand-edited
   ```

   ```json
   {
     "id": "01J8XYZ…",
     "squad": "alpha",
     "callsign": "A-Amber",
     "type": "implementation",
     "anchor_ids": ["inv-042"],
     "sector_paths": ["backend/services/inventory/src/stock.py"],
     "content_hash": "sha256:ab12…",
     "red_attestation": { "id": "01J8ABC…", "content_hash": "sha256:ab12…", "passed": true, "defects_open": 0 },
     "author": { "name": "A-Amber", "email": "a-amber@agents.local" },
     "message": "Implement inv-042: add stock reservation",
     "horizon": { "next_step": "…", "unfinished": ["…"], "open_defects": [] },
     "status": "pending",
     "submitted_at": "2026-10-21T12:30:00Z"
   }
   ```

   **Daemon loop (500 ms poll; inotify optional):**
   ```
   scan squad_*/changelog/pending/*.json → sort by ULID (global FIFO)
   rename pending/<id>.json → pending/<id>.claim.json        # atomic claim
   validate: sector containment · content_hash recompute · attestation match · type rules · fast smoke
   if mismatch → rename → history/<id>.stale.json
   git log --grep="Correlation-ID: <id>" -1  → if landed, finalize (idempotent)
   git commit --only -- <sector paths>       # author=A-Amber, committer=Sarge
   success → rename → history/<id>.json ; append audit.jsonl ; regenerate CHANGELOG.md
   git error → rename back to pending/<id>.json ; attempts++ ; backoff
   ```

   **Rules:**
   - All writes via `tmp + os.replace`. Claim and transition via `rename` — no lockfile, no heartbeat, no stale-PID logic.
   - Crash recovery: on start, every `pending/*.claim.json` is an orphan → idempotency grep → finalize or retry.
   - One pending fragment per squad, enforced at `submit` (`E_INFLIGHT`).
   - Sector sealed while a claim is in flight (edit tool rejects writes to sealed sectors); `abort` unseals.
   - Commit trailers: `Squad`, `Fireteam`, `Callsign`, `Anchor`, `Red-Attestation`, `Correlation-ID`.
   - `.git/index.lock` contention → jittered backoff → exit `4` if persistent.
   - Prohibited: `git add -A`, `git commit -a`, tree-wide mutating pre-commit hooks. Daemon runs its own explicit fast checks (not the full suite — Red already certified content).
   - **Documented constraints: one daemon, one branch, one pending fragment per squad.**

5. **Split Sarge roles.** LLM Sarge = mediation/SitRep/narrative. `sarge-commitd` = queue + git. Durable question queue (`questions.jsonl`) with ULIDs, options, defaults, deadlines, two-phase asked/answered, emergency `--direct` fallback. Sarge must never answer technical questions on the user's behalf.

6. **Contract governance.** Semver; breaking vs additive; `sarge contract-change --breaking` break-glass that pauses affected squads, runs consumer contract tests, and records impact; `verify-contracts` includes schema diff and consumer tests, not just syntax.

7. **Derived changelog.** Structured fragments are the source of truth; `CHANGELOG.md` is generated by `squad-ctl changelog render`; CI verifies consistency; malformed fragments are quarantined, never silently dropped.

8. **Migration tooling.** `squad-ctl migrate --from .protocol --to .agent/protocol`; dual-read fallback; backup; `AGENT_PROTOCOL_ROOT`; `.gitignore` split so durable artifacts remain tracked.

9. **CLI contract.** Distinct exit codes, `--dry-run`, `--json`, idempotency. `retire` refuses with pending fragments unless `--force`, which archives them as `aborted`.

10. **Observability, security, integration gates.** Correlation IDs end to end; queue depth and oldest-fragment age in `sarge sitrep`; Red sandbox isolation; cross-sector integration contract tests; context budgets for Sarge SitReps.

---

### 4. Implementation Readiness Verdict

**Not ready for Amber implementation.** The architecture is approved with amendments; the P1 specification gaps below must be closed in a v2.0.1 RFC before Green planning starts. Do not begin coding until the RFC specifies:

1. **Durable vs. ignored state**, with `shared_contracts/` and changelog fragments in tracked paths.
2. **Squad/Fireteam cardinality** (recommended: one active Fireteam per squad) and its effect on workspace layout and fragment schema.
3. **Atomic dispatch**: registry lock, canonical path normalization, parent/child overlap rejection; sector enforcement in the edit tool; upgraded Surgical Anchors.
4. **Git model**: single tree, single branch; `sarge-commitd` as sole committer; changelog-fragment queue with rename-claim; Amber prohibited from `git add`/`git commit`; prohibited whole-tree staging and hooks.
5. **Red attestations pinned to `content_hash`**, one pending fragment per squad, sector sealing, and full recovery semantics for orphan `.claim.json` files.
6. **Sarge role split** (LLM vs. daemon) and the durable question-queue protocol with crash recovery.
7. **Contract break-glass and versioning policy**, and the generated-`CHANGELOG.md` rule with CI verification.

With those amendments, Traffic-Light v2.0.0 becomes a credible foundation for concurrent multi-domain agent orchestration on a single workspace: file-based, inspectable, crash-recoverable, and free of both merge hell and database dependencies. The remaining risk is concentrated in dispatch atomicity and sector enforcement at edit time — both are well-understood problems with concrete fixes above.

— **DeepSeek**, Principal AI Systems Architect · 2026-10-21 (session date; wall-clock time not exposed)
