# [Backend Feature / Fix]
> **Lifecycle Status**: `📋 PLANNED`
> **Protocol Standard**: Traffic-Light Protocol v1.6.1
> **Planner (Green Team)**: <model id> (<app>) (Timestamp)
> **Reviewer A (Green Team)**: <model id> (<app>)
> **Verdict**: —
> **Executor (Amber Team)**: Pending
> **Active Task**: None
> **Plan-ID**: `<slug>-YYYYMMDD-HHMM` (stamped at creation; filename-derived, never reused — cited in packets, defect rows, and stash listings so agents and users track the same plan)

## 1. Problem Context & Architectural Scope
[API contract, schema changes, business logic]

## 2. Execution Sequence

| # | Task | Status | Who | Affected / Edited Files | Effort | Verify | Notes |
|:--|:---|:---:|:---:|:---|:---:|:---:|:---|
| 1 | Database / Schema Migration | `[PLANNED]` | Amber Team | • `apps/<app>/models.py`<br>• `apps/<app>/migrations/` | ~15m | `python manage.py migrate --check` | |
| 2 | Backend API Implementation | `[PLANNED]` | Amber Team | • `apps/<app>/views.py`<br>• `apps/<app>/serializers.py`<br>• `urls.py` | ~30m | `pytest tests/test_views.py` | |
| 3 | Service / Business Logic | `[PLANNED]` | Amber Team | • `apps/<app>/services.py` | ~20m | `pytest tests/test_services.py` | |
| 4 | Tests & Verification | `[PLANNED]` | Amber Team | • `tests/test_*.py` | ~15m | `pytest tests/` | |

### 📐 Surgical Anchors
<!-- Mandatory per task. File = repo-relative path. Symbol = function/class/method; use (new symbol) for new symbols and (new file) for new files. Lines = approximate range. Change = INSERT | REPLACE | DELETE | ADD FIELD -->
**Task 1: Database / Schema Migration**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `apps/<app>/models.py` | `<Model>Table` | L25–L45 | ADD FIELD | Add tenant UUID7 column |

**Task 2: Backend API Implementation**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `apps/<app>/views.py` | `<View>ViewSet` | L50–L90 | REPLACE | Filter queryset by company_id |
| `apps/<app>/serializers.py` | `<Model>Serializer` | L15–L35 | ADD FIELD | Expose tenant metadata |

**Task 3: Service / Business Logic**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `apps/<app>/services.py` | `<Domain>Service` | L20–L60 | REPLACE | Enforce tenant scope in business rules |

**Task 4: Tests & Verification**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `tests/test_<app>.py` | `test_tenant_scoping()` | L1–L40 | INSERT | Cover migration + API + service edits |

## 3. Verification Plan
```bash
python3 -m py_compile src/**/*.py
pytest
python manage.py migrate --check
```
