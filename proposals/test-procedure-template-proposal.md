# Proposal: `test-procedure-template` for `green_amber_red_team_protocol` (Q60-a)

> **Scope (Q63-a lean + Q64-a O1+O2 in, O3–O5 deferred).** Place this file upstream at `agents-boilerplate/proposals/test-procedure-template-proposal.md` (reported via Q65-a), then Green promotes to `agents-boilerplate/green_amber_red_team_protocol/templates/test-procedure-template.md` on acceptance. Sandwich `debug-feature-request.md` stays sandbox-local — never upstream.

## What this proposes

- A **new packet artifact**: `test-procedure.md` riding inside every `packet_green_*` (inbox), alongside `redteam_brief.md` + `debug_token.json`. It is the **ordered, executable leg list** for that bridge build, versioned and cited by Plan-ID.
- **Verbatim `debug_token.json` schema** (O2) so malformed token packets fail fast.
- **Versioning + heartbeat** for procedures (O1) so Green/Red drift is detectable without a full bridge bump.
- Defer O3 (SSE event catalog), O4 (orientation annex §21), O5 (QR staff-ID annex) to post-bridge-v1.

## Template — `templates/test-procedure-template.md`

```markdown
# Test Procedure — packet `packet_green_YYYYMMDD_HHMM` (Plan: <plan-id>)

> Version: `PROCEDURE_VERSION` (semver; bumps on leg/assert changes).
> Supersedes: `packet_green_YYYYMMDD_HHMM` | `none`.
> Expires: `ISO8601` (stale-after-N-days, e.g. 14d past bridge commit).
> Heartbeat: `green_amber_red_workspace/plan.md` Plan-ID `<plan-id>` + `DEFECT_FIX_CHECKLIST.md` Bug IDs at ship time.

- **Brief version**: must match inbound `packet_green_*` stamp.
- **Build**: `{commit, bytes, flavor: lab, lab_debug: true}` from `debug_token.json`.
- **Token**: `debug_token.json` verified (schema below) before any `POST /debug/*`.

## Leg order (reference; enable per packet by checking)

| # | Leg | Target route / op | Assert | Artifact label |
|---|:---|:---|:---|:---|
| 1 | Build proof | `GET /debug/v1/build` | commit/bytes/flavor match token | `B0-build` |
| 2 | Reset+seed | `POST /debug/v1/reset {scope}` + `POST /debug/v1/seed {profile}` + `POST /debug/v1/demo {on}` | counts + `DEMO` badge state | `S*-seed` |
| 3 | Admin unlock | `ui/open admin_console` → `ui/pin` → `ui/act:ok` → `ui/snapshot` | console open, PIN not in URL | `A*-pinurl` |
| 4 | Enroll | `POST /debug/v1/biometrics/enroll-batch {canned_id}` → `ui/snapshot` | `5/5 NORMALIZED, 192-D` | `E*-enroll` |
| 5 | Punch | `POST /debug/v1/punch {action,method}` | row `{late_minutes, photo_proof, synced}` | `P*-punch` |
| 6 | QR mint→pull→scan | `POST /debug/v1/credentials/qr` → save `credential-test/qr-*.png` → `POST /debug/v1/scan {kind:qr}` | payload `employee_code` + image renders staff ID, shot proof | `Q*-qr` |
| 7 | Catalog/staff | `POST /debug/v1/catalogs/*` + `PATCH /debug/v1/staff/{code}` | `{before,after}` + `ui/shot` before/after | `C*-catalog` |
| 8 | Logs + tail | `GET /debug/v1/logs/tail?since=` | `ADMIN_ACCESS_GRANTED` / `LOCKOUT_ENGAGED` arrive <5s | `L*-logs` |
| 9 | Counters | `POST /debug/v1/counters/freeze` + `GET` | 90-day totals pinned | `N*-counters` |
| 10 | Exports | `POST /debug/v1/exports/{csv,json,zip}` | `{bytes, sha256}` | `X*-export` |
| 11 | Rate-limit | brute `POST /debug/v1/auth/verify-pin` ×3 → `GET /debug/v1/rate-limit` | no lockout bypass | `R*-rate` |
| 12 | Orientation (hybrid) | ADB `user_rotation` sweep + manual holds + `burst 5s@2fps` | cross table `K016-UI`/`K016-FEED` | `W16-*` |

Enable/disable rows per packet by leaving unchecked; disabled legs MUST NOT be polled ad-hoc.

## Assert table (per enabled leg)

| Leg | Expected | Observed (snapshot/shot/log) | Pass? | Bug ID |
|---|:---|:---|:---|---|

## Token + procedure versioning (O1)

- `procedure_version` semver in the header; bumps on any leg or assert change.
- `supersedes` links the previous procedure packet; absence means fresh baseline.
- `expires` = bridge-commit date + N days (default 14). Red rejects expired procedures with `STALE_PROCEDURE`.
- Heartbeat: Green includes the live Plan-ID + checklist Bug IDs at ship; Red compares on arrival and flags drift (`DRIFT: Plan <plan-id> not found`).

## DoD gate (per §15, Q46-a)

Full headless sweep of all enabled legs must PASS before acceptance; release `GET /debug/v1/build` → `404`.

```

## `debug_token.json` JSONSchema (O2)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "debug_token.json",
  "type": "object",
  "required": ["token_fp", "token", "expires_at", "scope", "build", "capabilities_url"],
  "properties": {
    "token_fp": {"type": "string", "pattern": "^[a-f0-9]{16,}$"},
    "token": {"type": "string", "minLength": 32},
    "expires_at": {"type": "string", "format": "date-time"},
    "scope": {"type": "array", "items": {"enum": ["read", "write"]}},
    "build": {"type": "object", "required": ["commit", "bytes", "flavor"], "properties": {
      "commit": {"type": "string"}, "bytes": {"type": "integer"}, "flavor": {"enum": ["lab","release"]}}
    },
    "capabilities_url": {"type": "string", "format": "uri"},
    "adb_repoint": {"type": "string", "description": "current adb transport string for redmipad2 rotation, if any"}
  }
}
```

- Red verifies before first `POST /debug/*`; rejects on missing `capabilities_url` or non-`lab` flavor (K021/K023 discipline).

## Packet artifact rule

- `packet_green_*` ships this `test-procedure.md` (filled from the template) + `debug_token.json` + `redteam_brief.md`. Verdict `packet_red_*` must cite the source Plan-ID (`Plan: defect-closure-…-…`) so agent and user track the same plan across Carry.
- Archive rule: procedure packets follow the same `ACK`-before-archive semantics as brief packets (only acked-done archive).

## Deferred (per Q63-a / Q64-a — not in this proposal)

- O3 SSE-tail event catalog (`ADMIN_ACCESS_GRANTED`, `LOCKOUT_ENGAGED`, …)
- O4 Orientation-sweep annex (sandbox `debug-feature-request.md §21`, hybrid ADB + manual, `W16-adb*`/`W16-man*`, `burst 5s@2fps`)
- O5 QR/staff-ID rendering annex + photo-proof PII rules

Upstream: review → merge to `templates/test-procedure-template.md` → bump `versions.json` and note in `CHANGELOG.md`. Sandbox: consumes the vendored copy on next sync; no out-of-band edits.
