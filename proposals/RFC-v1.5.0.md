# RFC — Traffic-Light Protocol v1.5.0

**Status**: Implemented  
**Target**: `green_amber_red_team_protocol`  
**Date**: 2026-09-23  
**Driver**: Real-world review incident in an downstream workspace (see that workspace's `protocol-request.md` for the originating defect report).

---

## Summary

v1.5.0 hardens plan integrity and accountability without adding any workspace-specific logic. The protocol remains agent-, model-, and project-agnostic.

## Changes

1. **Plan header & version stamping**  
   Every `plan.md` must declare `Protocol Standard: Traffic-Light Protocol vX.Y.Z`. `init_teams.py --validate-plan` and `--check` verify the declared version matches `.protocol/versions.json`.

2. **Model attribution**  
   Required headers: `Planner (Green Team):`, `Reviewer A (Green Team):`.  
   Required when the plan contains P1 defects or any T3 task: `Reviewer B (Green Team):` (second-opinion review).

3. **Surgical anchor markers**  
   `INSERT` anchors must use `(new symbol)` or `(new file)`.  
   `REPLACE` / `DELETE` / `ADD FIELD` anchors must NOT use `(new ...)` markers.

4. **Read-only plan mode**  
   `plan-greenteam` (drafting) and `review-greenteam` are read-only. No agent may edit `plan.md` or source files during these phases.

5. **Plan mutation authorization**  
   `plan.md` may only be changed by `plan-greenteam`, explicit `plan-greenteam --edit`, or human edits. Unauthorized mutations detected during read-only phases halt execution and prompt the user. All edits are logged to `.protocol/green_amber_red_workspace/plan_changelog.md`.

## Files changed

- `green_amber_red_team_protocol/init_teams.py`
- `green_amber_red_team_protocol/SKILL.md`
- `green_amber_red_team_protocol/INITIALIZE_GREEN_AMBER_RED_TEAMS.md`
- `green_amber_red_team_protocol/templates/plan_*.md`
- `AGENTS.md`
- `CHANGELOG.md`

## Migration

Run the following in every workspace using this protocol:

```bash
python3 agents-boilerplate/green_amber_red_team_protocol/init_teams.py
```

This re-injects the v1.5.0 directive block, refreshes the workspace README, and re-stamps `.protocol/versions.json`.
