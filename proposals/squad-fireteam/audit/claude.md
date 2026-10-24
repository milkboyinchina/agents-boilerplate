## 📝 Consensus Review: Squad & Fireteam Protocol (Traffic-Light v2.0.0)
- **Reviewer**: Claude Sonnet 5.5 (`claude-sonnet-5-5`), a large language model by Anthropic
- **Date**: Wednesday, October 21, 2026
- **Revision**: 3 (adds single-workspace isolation, Sarge as sole commit agent, and the changelog entry as the ready signal)
- **Verdict**: **APPROVE-WITH-AMENDMENTS** (the P1 items below must be resolved in the RFC before Green Team planning)

### 1. Architectural Merits & Strengths

- **One-way layering.** Fireteam knows nothing about Squad, and Squad only parameterizes it through `--workspace` and `--prefix`. That is the right dependency direction, and it is what makes the "zero overhead standalone" claim plausible.
- **Per-squad `plan.md`, `.plan_hash`, `defects.md`.** This removes the central contention point. Each squad's context is also bounded to its own sector, which addresses the token bloat problem.
- **Sarge as the sole human-facing agent** is the right call. Concurrent agents prompting a human is a real UX failure, and a single mediation point makes Q-numbering coherent.
- **Explicit binding (`dispatch --squad alpha --sector ...`)** is better than auto-increment. It makes assignment a deliberate, auditable act rather than a race outcome.
- **Disjoint sectors as the isolation primitive.** In a single workspace, non-overlapping sectors do the job per-squad branches would otherwise do.
- **Anchor-in-sector verification** is a deterministic, cheap check that catches the most likely cross-domain mistake at plan time.
- **Contract-first integration** is the correct pattern for parallel microservice work.
- **Mandatory Horizon section** helps session handoffs.

### 2. Critical Flaws & Edge Cases (Ranked)

**P1: Blocking**

1. **Runtime state is gitignored, yet the design needs it to be shared and durable.**
   - `.agent/protocol/` is in `.gitignore`, but `shared_contracts/` and squad changelogs live there. Contracts that code actually depends on cannot exist only in an untracked directory. They will drift from the real OpenAPI/DTO files, or the "frozen contract" is a copy nobody builds against.
   - Changelog entries that must reach the root `CHANGELOG.md` cannot rely on untracked state with no history or crash recovery.
   - *Fix:* keep one state root (set by `SQUAD_STATE_DIR` if needed). Commit contracts and the root changelog to real tracked paths. Treat plans and defects as ephemeral but archived on `retire`.

2. **Isolation model for a single workspace is unspecified.** One working directory can only have one branch checked out, so per-squad branches cannot coexist. The RFC must choose a model.
   - **Default `shared-tree`:** one working tree, one integration branch (e.g. `integration/<task>`, merged to main by a human or by Sarge once the whole effort is done). Sector boundaries provide the isolation.
   - **Opt-in `worktree`:** nested worktrees under `.agent/protocol/worktrees/<callsign>/` with per-squad branches, for tooling that tolerates it. Exclude them from search, indexing and root test runners.
   - Costs of `shared-tree` to state in the RFC:
     - A squad's tests can see a neighbour's uncommitted half-edits. Sector-only test runs and contracts limit this.
     - Red must audit a frozen sector snapshot, not a moving tree.
     - Rollback is per-sector (revert the squad's commit by path), not a branch delete.
     - Stale-plan detection should bind `.plan_hash` to the sector's tree hash (`git rev-parse HEAD:<sector>`) rather than a base SHA, so only changes to the squad's own sector invalidate its plan.

3. **Commit authority is undefined. Make Sarge the sole commit agent.** In a shared tree, one committer removes `index.lock` contention and guarantees that only Red-audited code is ever committed.

   | Actor | Commits? | Notes |
   |:---|:---|:---|
   | Green | Never | Read-only; `plan.md` is its only output |
   | Amber | Never | Edits its sector, writes a changelog entry, may take checkpoints |
   | Red | Never | Records defects in the ledger |
   | Sarge | Yes, only via `squad-ctl sarge land` | Pathspec-scoped commits; also owns root `CHANGELOG.md`, `shared_contracts/` and registry |

   - **The ready signal is the squad's changelog entry**, not a separate text file. It carries a `status` field (`draft → ready → landed`) that only `squad-ctl` may change. Agents never edit `status`, `diff_hash` or `red_verdict`.
   - **Stale-ready (TOCTOU) risk.** If Amber keeps editing after Red passes, Sarge would commit unaudited changes. `squad-ctl ready` therefore stamps a hash of the sector's current changes (diff against HEAD plus untracked files). `land` recomputes it and rejects on mismatch. The sector is also read-only for that squad from `ready` until `landed`.
   - **Landing is idempotent.** Commits carry the entry `id` as a trailer. After a Sarge crash, a rerun finds the trailer, skips the commit and only updates the status.
   - **Loss of intermediate commits.** Amber loses small rollback points. Provide `squad-ctl checkpoint`, which snapshots the sector with `git stash create` onto a hidden ref (`refs/squad/<callsign>/wip`) without touching the branch, index or other squads.
   - **Provenance.** Block raw `git commit` with a hook that only the `land` script passes.

4. **The sector gate checks intent (anchors), not reality (diffs).** Amber can edit files outside its anchors.
   - Add a diff-level gate: at `ready` and again at `land`, verify that every changed path is inside the squad's sector.
   - **Out-of-sector shared files.** Lockfiles, root `package.json`/`go.mod`, CI config, docker-compose, DB migrations and shared libraries belong to no sector. Add a `sarge_owned_paths` class with an explicit amendment path and a lock.
   - **Overlap algorithm.** `backend/services/` versus `backend/services/inventory/**` is an overlap, and so are glob/symlink edge cases. Specify the algorithm (normalize, resolve symlinks, prefix-test).
   - **Cross-sector renames and moves** must count as edits in both sectors.

5. **Registry and counter state have no concurrency control.** `squad_registry.json` is a read-modify-write file, so two simultaneous `dispatch` calls can lose an update. The Q counter has the same problem.
   - Use an advisory lock (`flock` or `O_EXCL` lockfile), atomic write-via-rename, and a `schema_version` field.
   - The CLI, never the LLM, allocates the global Q number from a locked counter.

6. **Sarge crash and bottleneck in the Question Protocol.** The RFC says questions are logged locally and Sarge aggregates them, but it never says that state is durable or what blocks.
   - Use an append-only `questions.jsonl` with `{id, squad, severity, status: open|answered|expired, default_action, ts}`. Answers are written back by ID. Sarge is stateless, so a crashed Sarge is simply re-instantiated and re-reads the queue.
   - Fireteams must be non-blocking. A blocked task is parked as `blocked-on-Qn` and the fireteam moves to other work, or idles with a timeout and a declared safe default.
   - Make consolidation deterministic (`squad-ctl sarge digest`), with the LLM only phrasing and routing. That keeps latency bounded and avoids Sarge re-reading every squad's full context.
   - Landing has the same property: `land --all` is a script that drains every `ready` entry in one run, not one LLM turn per squad.

**P2: Significant**

7. **Contract freeze is policy, not enforcement.**
   - Record a content hash of each contract at `dispatch`. `verify-contracts` compares hashes and flags drift. Today it only validates syntax, and syntactic validity is not compatibility.
   - Add compatibility checking (for example oasdiff for OpenAPI, JSON Schema compatibility rules for events) with a semver classification per change.
   - Give each contract one `producer` squad and a declared `consumers` list. Additive, non-breaking changes can proceed without a full freeze, while breaking changes need Sarge's amendment turn.
   - For an **urgent breaking change**, use `amend --emergency`:
     1. Quiesce the producer and consumer squads at their next checkpoint.
     2. Publish `v2` beside `v1` (expand/contract), never an in-place edit.
     3. Require a Red audit on both sides.
     4. Release the freeze only after consumers confirm.

8. **Changelog parsing is brittle. Use structured entries, not regex over markdown.**
   - One entry file per task (`squad_alpha/changelog.d/<id>.md`) with front matter. The squad's `CHANGELOG.md` is rendered from the entries.
   - The same entry is the ready signal (item 3), so "ready" and "changelog complete" can no longer diverge. `squad-ctl ready` validates the schema, including the Horizon section, before flipping the status.
   - The root `CHANGELOG.md` updates at the moment of landing, so code and changelog cannot drift. `consolidate-changelogs` remains only as a repair and re-render command.
   - Entry IDs make consolidation idempotent.
   - Generate "Open Defects" in the Horizon section from the ledger rather than hand-writing it.
   - The root Horizon section should be synthesized across squads, not concatenated, or "Immediate Next Step" becomes N conflicting commands.

9. **Migration traps `.protocol/` → `.agent/protocol/`.**
   - The old and new paths can coexist after a partial migration. Refuse to run when both exist.
   - State is untracked, so `git mv` does not apply. Use a plain move with a backup.
   - In-flight `.plan_hash` files may embed paths or base assumptions.
   - Hard-coded `.protocol/` strings in rules, skills, scripts, CI, docs and the `.gitignore` will break. Also check that the new ignore rule does not accidentally cover `.agent/rules` and `.agent/skills`, which should be tracked.
   - Other tooling may treat `.agent/` specially, so check for collisions.
   - Agents mid-session have the old path cached in their context.
   - *Fix:* add `squad-ctl migrate --dry-run|--apply|--rollback`, a resolution order (env var, then new path, then old path with a deprecation warning), and a `protocol_schema` field in `versions.json`.

10. **Hidden coupling in the "zero overhead" claim.** The design mostly holds, but verify:
    - Every rule and skill must reference the workspace through a variable, not a literal `plan.md` path, or mounting under `fireteam_workspace/` breaks.
    - Standalone agents should not carry a callsign prefix.
    - A standalone Fireteam should be exactly the `shared-tree` case with one squad and no registry.
    - Add a CI test that runs the Fireteam engine with `squad_workspace/` absent, to prove the one-way dependency.
    - Add a promotion path, `squad-ctl adopt`, to convert a standalone workspace into `squad_alpha` without losing the plan and ledger.

11. **Cross-sector work and defects have no owner.**
    - Red should file a cross-squad defect ticket via Sarge rather than touching the other sector.
    - After each landing, Sarge runs a cross-squad integration check. A failure opens a defect, and because commits are sector-scoped, the offending commit can be reverted cleanly.
    - Features spanning two sectors need a decomposition owner: contract turn first, then parallel implementation.

12. **Parallel test environment collisions.** Concurrent Amber and Red runs fight over ports, databases and containers. `dispatch` should allocate a per-squad port range and a namespaced test DB. Also note that directory sectors say nothing about data ownership if services share a database or migration history.

**P3: Minor**

13. NATO callsigns:
    - Reuse after `retire` makes logs and history ambiguous. Use an instance suffix (`alpha#3`) or archive names containing a monotonic ID.
    - Define the callsign-to-prefix mapping table explicitly (`--squad alpha` ↔ `--prefix A`) so the two flags cannot disagree.
    - The practical concurrency limit is review and landing capacity, not 26 slots.
14. Exit codes are too coarse. Separate overlap, invalid callsign, lock contention, stale diff hash and parse error.
15. `retire --force` with uncommitted work should archive first, and `--archive` should be the default.
16. The `Q4!.` syntax in the Question Protocol example is ambiguous. Specify the grammar.
17. The `sarge ...` CLI subcommands are deterministic scripts, while "Sarge" the agent is an LLM. Say explicitly which responsibilities are code and which are judgment.

### 3. Concrete Recommended Amendments

**New Mechanism 7: Commit & Landing Authority**
1. Green, Amber and Red never commit. Only `squad-ctl sarge land` commits, and a hook rejects any other commit.
2. Amber finishes a task by writing a changelog entry with `status: draft`.
3. After Red passes, `squad-ctl ready --squad <callsign>` checks that there are no open P1/P2 defects and that the entry matches the schema, then stamps `diff_hash` and `red_verdict` and sets `status: ready`. The sector becomes read-only for that squad.
4. `squad-ctl sarge land [--next|--all]` takes `ready` entries in order and:
   1. Verifies `diff_hash`, `plan_hash` and that every changed path is inside the sector.
   2. Commits with `git add -A -- <sector>` then `git commit --only -- <sector>`, using the entry summary as the message, with trailers `Squad:`, `Plan-Hash:` and `Entry-Id:`.
   3. Appends the entry to the root `CHANGELOG.md` (prefixed `[Squad Alpha: Inventory]`).
   4. Sets `status: landed`, then runs the cross-squad integration check.
5. State machine: `planning → executing → auditing → ready → landed`.
6. Integration branch (`integration/<task>`) is merged to main by a human, or by Sarge after an explicit approval question. Optionally require that approval for the first landing until Red's audits have proven reliable.

**Changelog entry schema**
```markdown
---
id: alpha-0042
squad: alpha
status: draft          # draft -> ready -> landed (squad-ctl only)
plan_hash: …
diff_hash:             # stamped by `ready`
red_verdict:           # stamped by `ready`
---
Added reorder-point calculation to the inventory service.

#### 📍 Horizon & Next Actionable Tasks
1. **Immediate Next Step**: …
2. **Unfinished Work & Staged Plans**: …
3. **Open Defects & Backlog Gaps**: (generated from the ledger)
```

**Registry schema** (minimum fields)
```json
{
  "schema_version": 2,
  "isolation": "shared-tree",
  "integration_branch": "integration/<task>",
  "squads": {
    "alpha": {
      "instance": 3, "sector": ["backend/services/inventory/**"],
      "sector_tree_hash": "…", "status": "executing",
      "lease": {"holder": "…", "heartbeat": "ts", "ttl_s": 900},
      "produces": ["openapi/inventory.yaml"], "consumes": ["events/order_created.json"],
      "contract_hashes": {"…": "sha256:…"}
    }
  },
  "sarge_owned_paths": ["package.json", "go.mod", ".github/**", "db/migrations/**"]
}
```

**CLI changes**
- Replace `sarge merge` with `sarge land`. In `worktree` mode only, keep a merge step.
- Keep `consolidate-changelogs` as a repair command.
- Add `ready`, `checkpoint`, `heartbeat`/`reap` (stale squads), `halt`/`resume` (human kill-switch), `migrate`, `adopt`, `contracts amend [--emergency]`, `sarge digest` and a read-only `sarge check-diff`.

**New safeguards**
- Global concurrency and token-budget caps, plus an append-only event log for audit.
- A squad dependency DAG (Bravo depends on Alpha's endpoint) with contract-derived stubs, so dependent squads can start in parallel.
- Authority boundaries: treat squad-written files (defects, changelog entries, questions) as untrusted data when Sarge or another squad reads them, to limit cross-agent prompt injection. Sarge should hold elevated privileges over registry, contracts and landing only, never over sector code.
- Residual trust boundary: all agents share one filesystem, so an agent could in principle forge a `ready` status by writing the file directly. `ready` and `land` should re-verify the diff hash and defect ledger themselves rather than trusting the stored fields.

### 4. Implementation Readiness Verdict

The architecture is sound, and the single-workspace shared-tree model with Sarge as sole committer is simpler than the per-squad-branch design it replaces. The RFC is still not ready for Green Team planning. P1 items 1 to 6 change the design, not just the implementation: the state location and gitignore decision, the isolation model, commit and landing authority, diff-level sector enforcement, locking, and durable question handling. Resolve them in a v2.0.1 draft, then proceed. P2 items 7 to 12 can be planned as phased work, with `ready`/`land` and migration tooling (9) first, then contract enforcement (7). P3 items can be fixed during implementation.
