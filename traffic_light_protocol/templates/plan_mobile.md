# [Mobile Feature / Fix]
> **Lifecycle Status**: `📋 PLANNED`
> **Protocol Standard**: Traffic-Light Protocol v2.2.0
> **Planner (Green Team)**: <model id> (<app>) (Timestamp)
> **Reviewer A (Green Team)**: <model id> (<app>)
> **Verdict**: —
> **Executor (Amber Team)**: Pending
> **Active Task**: None
> **Plan-ID**: `<slug>-YYYYMMDD-HHMM` (stamped at creation; filename-derived, never reused — cited in packets, defect rows, and stash listings so agents and users track the same plan)

## 1. Problem Context & Architectural Scope
[Flutter/Dart changes, offline sync, native integration]

## 2. Execution Sequence

| # | Task | Status | Who | Affected / Edited Files | Effort | Verify | Notes |
|:--|:---|:---:|:---:|:---|:---:|:---:|:---|
| 1 | Model / Repository Layer | `[PLANNED]` | Amber Team | • `lib/models/...`<br>• `lib/repositories/...` | ~20m | `flutter test test/user_repo_test.dart` | |
| 2 | UI / Screen Implementation | `[PLANNED]` | Amber Team | • `lib/screens/...`<br>• `lib/widgets/...` | ~25m | `flutter analyze` | |
| 3 | Service / Native Integration | `[PLANNED]` | Amber Team | • `lib/services/...` | ~20m | `flutter test` | |
| 4 | Tests, Lint & Build | `[PLANNED]` | Amber Team | • `test/...` | ~15m | `flutter build apk --release` | |

### 📐 Surgical Anchors
<!-- Mandatory per task. File = repo-relative path. Symbol = function/class/method; use (new symbol) for new symbols and (new file) for new files. Lines = approximate range. Change = INSERT | REPLACE | DELETE | ADD FIELD -->
**Task 1: Model / Repository Layer**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `lib/models/user.dart` | `UserModel` | L15–L40 | ADD FIELD | Add tenant foreign key |
| `lib/repositories/user_repo.dart` | `getUserById()` | L60–L85 | REPLACE | Scope query by companyId |

**Task 2: UI / Screen Implementation**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `lib/screens/user_screen.dart` | `_buildProfileCard()` | L120–L165 | REPLACE | Display tenant details |

**Task 3: Service / Native Integration**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `lib/services/sync_service.dart` | `pushPending()` | L40–L80 | REPLACE | Include companyId in sync payload |

**Task 4: Tests, Lint & Build**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `test/user_repo_test.dart` | `testCompanyIdScoping() (new symbol)` | L1–L40 | INSERT | Cover model + UI + service edits |

## 3. Verification Plan
```bash
flutter analyze
flutter test
flutter build apk --release
```
