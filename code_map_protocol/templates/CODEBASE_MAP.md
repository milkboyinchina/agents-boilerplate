# <Project Name> — Codebase Map & Information Guide

**Generated:** YYYY-MM-DD
**Repository:** `<repo-url-or-workspace>`
**Baseline commit:** `<7-40 hex chars or uncommitted>` (`<branch>`, `<clean|dirty>`)
**Toolchain used for measurements:** `<language/runtime/OS>`
**Verification at time of writing:** `<commands run and result>`

> This document describes the code **as it exists today**. It is a navigation aid, not a
> specification. The intended design lives in `<spec path>`; active plans live in
> `.agents/plans/`.

---

## 1. What the project is

<!-- Purpose, main jobs, and the hard constraints that shape every file. -->

## 2. Size at a glance

<!-- Measured counts by area (files, lines, tests). State the measurement command and
     exclude binaries/generated assets. -->

## 3. Top-level folder map

<!-- Tree of top-level dirs/files with one-line roles; call out local/gitignored artifacts. -->

## 4. File-by-file map

<!-- Per-area tables (File | Lines | Role) or lists with anchors for entry points/symbols. -->

## 5. Dependency graph

<!-- Module/package edges and direction; state explicitly whether cycles exist. -->

## 6. Runtime data flow

<!-- Entry points, startup sequence, primary request/execution paths, shutdown. -->

## 7. Concurrency & lock ownership

<!-- Shared state, locks/owners, guards, ownership transfer, known races (anchored). -->

## 8. Resource & memory bounds

<!-- Bounded structures and their caps; unbounded dimensions/risks. -->

## 9. Build & platform matrix

<!-- Build tags, OS/arch targets, required build/test matrix. -->

## 10. Test map

<!-- Test/fuzz entry counts by area, focus, known gaps. -->

## 11. Deployment & operations map

<!-- Concern | source of truth | related files (config, service, CI, deploy). -->

## 12. Where to change what

<!-- Goal | exact files to touch (common change recipes, anchored). -->

## 13. Code health snapshot

<!-- Strengths and top risks/findings with IDs or anchors. -->

## 14. Keeping this document current

<!-- Update triggers + authoritative commands to refresh counts/checks. -->
