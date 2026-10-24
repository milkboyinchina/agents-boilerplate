"""Tests for init_teams.py validators (v2.2.0 guards)."""
import importlib.util
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULE_PATH = os.path.join(ROOT, "init_teams.py")


def _load():
    spec = importlib.util.spec_from_file_location("init_teams", MODULE_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M = _load()


def _plan(body):
    return body


VALID_PLAN = """# Goal
> **Lifecycle Status**: `📋 PLANNED`
> **Protocol Standard**: Traffic-Light Protocol v2.2.0
> **Planner (Green Team)**: x (t)
> **Reviewer A (Green Team)**: y (t)
> **Verdict**: —
> **Plan-ID**: `g-20260101-0000`

## 2. Execution Sequence

| # | Task | Status | Who | Affected / Edited Files | Effort | Notes / Reason |
|:--|:---|:---:|:---:|:---|:---:|:---|
| 1 | T1 | `[PLANNED]` | Amber | • `src/a.py` | ~10m | |
| 2 | T2 | `[PLANNED]` | Amber | • `src/b.py` | ~10m | |

### 📐 Surgical Anchors
**Task 1: T1**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `src/a.py` | `foo()` | L10–L20 | REPLACE | r |

**Task 2: T2**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `src/b.py` | `bar()` | L1–L5 | INSERT | r |
"""


def test_validate_anchors_clean():
    assert M.validate_anchors(VALID_PLAN) == []


def test_glob_path_fails():
    bad = VALID_PLAN.replace("`src/a.py` | `foo()`", "`src/*.py` | `foo()`")
    vs = M.validate_anchors(bad)
    assert any("glob path" in v for v in vs)


def test_placeholder_symbol_fails():
    bad = VALID_PLAN.replace("`foo()` | L10", "`[keep]` | L10")
    vs = M.validate_anchors(bad)
    assert any("placeholder symbol" in v for v in vs)


def test_changelog_symbol_allowed():
    plan = VALID_PLAN.replace("`src/a.py` | `foo()`", "`CHANGELOG.md` | `[2.2.0]`")
    # make file col CHANGELOG.md too
    plan = plan.replace("| `src/a.py` | `foo()`", "| `CHANGELOG.md` | `[2.2.0]`")
    vs = M.validate_anchors(plan)
    assert not any("placeholder symbol" in v for v in vs)


def test_unindexed_files_warning():
    # src/c.py listed in section 2 but not anchored
    plan = VALID_PLAN.replace("• `src/b.py`", "• `src/b.py`\n| 3 | T3 | `[PLANNED]` | Amber | • `src/c.py` | ~10m | |")
    # add task 3 anchor? no -> warning
    warns = M.check_unindexed_files(plan)
    assert any("src/c.py" in w for w in warns)


def test_unindexed_skips_when_no_parseable():
    plan = VALID_PLAN.replace("• `src/a.py`", "some prose without backticks")
    warns = M.check_unindexed_files(plan)
    assert warns == []


def test_task_status_consistency_fail():
    plan = VALID_PLAN.replace("> **Lifecycle Status**: `📋 PLANNED`",
                             "> **Lifecycle Status**: `✅ COMPLETED`")
    vs = M.check_task_status_consistency(plan)
    assert vs and all("PLANNED" in v or "not allowed" in v for v in vs)


def test_task_status_consistency_ok():
    plan = VALID_PLAN.replace("> **Lifecycle Status**: `📋 PLANNED`",
                             "> **Lifecycle Status**: `✅ COMPLETED`")
    plan = plan.replace("`[PLANNED]`", "`[COMPLETED]`")
    vs = M.check_task_status_consistency(plan)
    assert vs == []


def test_premature_completion():
    plan = VALID_PLAN.replace("> **Lifecycle Status**: `📋 PLANNED`",
                             "> **Lifecycle Status**: `✅ COMPLETED`")
    assert M.check_premature_completion(plan) is True
    plan2 = plan.replace("> **Verdict**: —", "> **Verdict**: PASS")
    assert M.check_premature_completion(plan2) is False


def test_premature_not_for_planned():
    assert M.check_premature_completion(VALID_PLAN) is False