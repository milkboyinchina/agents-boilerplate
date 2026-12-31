# Before / After: what the protocol changes

Skeptical? Good. Below: the same work, with and without the protocol. All files shown are plain markdown — human-readable and followable without running anything.

---

## 🤝 Agent Coms

**Without:** a plan lives in chat, a handoff is a paragraph pasted into a new session, and two sessions can both think they own the next step. Fresh sessions act on stale commits; shared hardware gets hit twice.

```markdown
# Without — chat transcript (abridged)
You: continue the auth work from yesterday, ask the other agent for context
Agent A: *guesses files, starts editing on an old branch*
Agent B: *also started the same task and restarted the shared service*
You: why did both of you run it?
Agent A: *scrolls up, guesses* sorry, I thought I had the latest notes
```

**With:** one plan in `.agents/plans/`, one thread in `.agents/coms/`, immutable messages, and a single baton-holder. Stale or mismatched work halts with a blocker instead of running.

```markdown
# With — .agents/coms/active/20261231-001-auth/THREAD.md (excerpt)
thread_id: 20261231-001-auth
stream_mode: single
model: provider/model
status: open
next_actor: coder
claimed_by: none
plan_ref: .agents/plans/auth-2026-12-31.md#T1
round: 0

# next message file:
# 20261231-090000-001Z-planner-to-coder-handoff.md
# valid_for: repo=..., branch=..., commit=abc1234, plan_version="v1.0"
# to_role: coder  (single baton-holder)   |  a different stream requires
# model: provider/model     |  its own exact declared model
```

For an external web AI with no workspace access, the same protocol adds a **pack-only channel**: immutable thread-local `pack/` + SHA-256 manifest, `external-auditor` baton, human relay, and a verbatim inbound message stored in the same thread instead of scattered chat pastes.

```markdown
# Without — excerpts pasted into a web chat
You: *pastes half the study, gets advice, saves it in a scratch note*
Next session: *has no idea which version was reviewed or what the model said*

# With — .agents/coms/active/20261231-002-external-audit/ (excerpt)
pack/PACK_ALL.md + pack/MANIFEST.sha256   # immutable, hash-verified, secret-free
# request: planner -> external-auditor, to_session: new, access: pack-only
# reply:   external-auditor -> planner, relayed_by: human, verbatim: true
```

---

## 🗺️ Code Map

**Without:** every new session re-opens the tree from scratch — grepping for entry points, guessing where a change belongs, and repeating risks an earlier audit already found. Nobody can say whether an area was merely mapped or actually verified.

```markdown
# Without — session start (abridged)
Agent: *lists 60 files, greps for "main", reads 4 files*
Agent: "I think the handler is in api.py — not sure what calls it or what the cap is."
```

**With:** one anchored map and one ledger under `.agents/code-map/` answer the navigation questions once; plans, audits, and fresh sessions cite the map instead of re-scanning.

```markdown
# With — .agents/code-map/CODEBASE_MAP.md (excerpt)
**Generated:** 2026-12-31
**Baseline commit:** `abc1234` (`main`, working tree clean)

## 12. Where to change what
| Goal | Touch |
|---|---|
| Add an endpoint | `src/sample_service/api.py` + `tests/test_api.py` |

# .agents/code-map/PROGRESS.md (excerpt)
| Area | State | Evidence | Notes |
|---|---|---|---|
| `src/sample_service/api.py` | implemented | `CODEBASE_MAP.md` section 4; commit `abc1234` | Handler tests pass |
```

---

## Retired protocols

Earlier versions of Handoff, Question, Tier Routing, and Traffic-Light are archived under [`archive/`](./archive/) — see their READMEs and [`CHANGELOG.md`](./CHANGELOG.md) for the history. They are no longer installed by this collection.
