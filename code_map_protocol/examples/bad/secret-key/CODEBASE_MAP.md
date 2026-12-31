# sample-service — Codebase Map & Information Guide

**Generated:** 2026-12-31
**Repository:** `example-org/sample-service`
**Baseline commit:** `abc1234` (`main`, working tree clean)
**Toolchain used for measurements:** Python 3.12 linux/amd64
**Verification at time of writing:** `python3 -m unittest discover -s tests` passes (12 tests).

> This document describes the code **as it exists today**. It is a navigation aid, not a
> specification. The intended design lives in `docs/DESIGN.md`; active plans live in
> `.agents/plans/`.

---

## 1. What the project is

`sample-service` is a stateless HTTP API that stores jobs in a local SQLite database and
exposes a health endpoint. Hard constraints: no external cache, config validated at
startup, bounded request body (1 MB).

## 2. Size at a glance

Measured with `find src tests -name '*.py' -not -path '*/__pycache__/*' | xargs wc -l`.

| Area | Files | Lines |
|---|---:|---:|
| Production (`src/`) | 4 | 412 |
| Tests (`tests/`) | 3 | 188 |
| Total | 7 | 600 |

## 3. Top-level folder map

```
sample-service/
├── src/sample_service/   # API handlers, service, storage
├── tests/                # unit tests for handlers/storage
├── docs/                 # design notes
├── .github/workflows/    # CI
└── pyproject.toml        # packaging and test config
```

## 4. File-by-file map

| File | Lines | Role |
|---|---:|---|
| `src/sample_service/api.py` | 141 | HTTP routing and request validation (`handle_create` at `api.py:42`). |
| `src/sample_service/service.py` | 96 | Job orchestration and state transitions. |
| `src/sample_service/storage.py` | 122 | SQLite connection and queries. |
| `src/sample_service/__main__.py` | 53 | CLI/config bootstrap and server start. |

## 5. Dependency graph

`api.py → service.py → storage.py`; no cycles.

## 6. Runtime data flow

1. `src/sample_service/__main__.py:18` loads config and opens storage.
2. `src/sample_service/api.py:42` validates requests and calls `service.py:31`.
3. `src/sample_service/service.py:31` persists via `storage.py:57`.
4. Shutdown closes the database in `__main__.py:46`.

## 7. Concurrency & lock ownership

| Owner | Guards | Notes |
|---|---|---|
| `src/sample_service/storage.py:14` `Database.lock` | write transactions | Single writer; reads use pooled connections. |

## 8. Resource & memory bounds

| Structure | Bound | Notes |
|---|---:|---|
| Request body | 1 MB | enforced in `src/sample_service/api.py:47` |
| SQLite rows | unbounded | retention job not implemented |

## 9. Build & platform matrix

Pure Python 3.12; CI runs Linux and Windows. No build tags or compiled assets.

## 10. Test map

12 unit tests (`tests/test_api.py`, `tests/test_storage.py`); no coverage for config reload.

## 11. Deployment & operations map

| Concern | Source of truth | Related files |
|---|---|---|
| Runtime config | environment variables | `src/sample_service/__main__.py` |
| CI | `.github/workflows/ci.yml` | test + lint job |

## 12. Where to change what

| Goal | Touch |
|---|---|
| Add an endpoint | `src/sample_service/api.py` + `tests/test_api.py` |
| Change persistence | `src/sample_service/storage.py` |
| Change config | `src/sample_service/__main__.py` + `docs/` |

## 13. Code health snapshot

Strengths: small module count, clear one-way dependency flow, tests pass.
api_key = sk-abcdefghijklmnopqrst
Top risks: unbounded SQLite rows and no test for config validation.

## 14. Keeping this document current

Update on file/package/cap/test changes. Refresh counts with:

```bash
find src tests -name '*.py' -not -path '*/__pycache__/*' | xargs wc -l
python3 -m unittest discover -s tests
```
