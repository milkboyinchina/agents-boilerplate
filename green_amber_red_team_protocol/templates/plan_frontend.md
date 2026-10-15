# [Frontend Feature / Fix]
> **Lifecycle Status**: `📋 PLANNED`
> **Protocol Standard**: Traffic-Light Protocol v1.6.1
> **Planner (Green Team)**: <model id> (<app>) (Timestamp)
> **Reviewer A (Green Team)**: <model id> (<app>)
> **Verdict**: —
> **Executor (Amber Team)**: Pending
> **Active Task**: None
> **Plan-ID**: `<slug>-YYYYMMDD-HHMM` (stamped at creation; filename-derived, never reused — cited in packets, defect rows, and stash listings so agents and users track the same plan)

## 1. Problem Context & Architectural Scope
[UI/UX changes, component architecture, state management]

## 2. Execution Sequence

| # | Task | Status | Who | Affected / Edited Files | Effort | Verify | Notes |
|:--|:---|:---:|:---:|:---|:---:|:---:|:---|
| 1 | Component / View Implementation | `[PLANNED]` | Amber Team | • `src/components/...`<br>• `src/views/...` | ~25m | `npm run build` | |
| 2 | State / API Integration | `[PLANNED]` | Amber Team | • `src/stores/...`<br>• `src/api/...` | ~20m | `npm run test:unit` | |
| 3 | Styling & Responsiveness | `[PLANNED]` | Amber Team | • `src/styles/...` | ~15m | `npm run build` | |
| 4 | Tests & Lint | `[PLANNED]` | Amber Team | • `src/**/*.test.*` | ~15m | `npm run lint` | |

### 📐 Surgical Anchors
<!-- Mandatory per task. File = repo-relative path. Symbol = function/class/method; use (new symbol) for new symbols and (new file) for new files. Lines = approximate range. Change = INSERT | REPLACE | DELETE | ADD FIELD -->
**Task 1: Component / View Implementation**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `src/views/ProfileView.vue` | `TenantSwitch (new symbol)` | L40–L80 | INSERT | Render tenant switch widget |

**Task 2: State / API Integration**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `src/stores/auth.ts` | `useAuthStore` | L20–L45 | ADD FIELD | Add active company ID state |

**Task 3: Styling & Responsiveness**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `src/styles/profile.css` | `.tenant-switch` | L10–L40 | REPLACE | Responsive layout for switch widget |

**Task 4: Tests & Lint**
| File | Symbol | Lines | Change | Notes |
|:---|:---|:---|:---|:---|
| `src/views/ProfileView.test.ts` | `renders tenant switch` | L1–L30 | INSERT | Cover view + store edits |

## 3. Verification Plan
```bash
npm run lint
npm run test:unit
npm run build
```
