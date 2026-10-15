# [Feature / Fix Goal]
> **Lifecycle Status**: `📋 PLANNED`
> **Protocol Standard**: Traffic-Light Protocol v1.6.1
> **Planner (Green Team)**: <model id> (<app>) (Timestamp)
> **Reviewer A (Green Team)**: <model id> (<app>)
> **Verdict**: —
> **Executor (Amber Team)**: Pending
> **Active Task**: None
> **Plan-ID**: `<slug>-YYYYMMDD-HHMM` (stamped at creation; filename-derived, never reused — cited in packets, defect rows, and stash listings so agents and users track the same plan)

## 1. Problem Context & Architectural Scope
[Brief explanation of the objective, constraints, and architecture]

## 2. Execution Sequence

| # | Task | Status | Who | Affected / Edited Files | Effort | Verify | Notes / Reason |
|:--|:---|:---:|:---:|:---|:---:|:---:|:---|
| 1 | [Task 1] | `[PLANNED]` | Amber Team | • `path/to/file` | ~10m | `python3 -m py_compile path/to/file` | |
| 2 | [Task 2] | `[PLANNED]` | Amber Team | • `path/to/file` | ~10m | `python3 -m py_compile path/to/file` | |
| 3 | Verification & Tests | `[PLANNED]` | Amber Team | • `path/to/tests` | ~10m | `pytest path/to/tests` | |

### 📐 Surgical Anchors
<!-- Mandatory per task. File = repo-relative path. Symbol = function/class/method; use (new symbol) for new symbols and (new file) for new files. Lines = approximate range. Change = INSERT | REPLACE | DELETE | ADD FIELD -->
**Task 1: [Task 1]**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `path/to/file` | `symbolName()` | L10–L25 | REPLACE | [Surgical edit reason] |

**Task 2: [Task 2]**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `path/to/file` | `AnotherSymbol() (new symbol)` | L50–L75 | INSERT | [Surgical edit reason] |

**Task 3: Verification & Tests**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `path/to/tests` | `test_symbolName()` | L1–L30 | REPLACE | [Assert the Task 1–2 edits] |

## 3. Verification Plan
```bash
# Example verification commands
python3 -m py_compile scripts/example.py
pytest
```
