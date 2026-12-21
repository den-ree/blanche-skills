# Bindify — Agent Entry Point

Quick entry for bindify-managed repos. Full protocol: this skill's `SKILL.md`. Roles: `references/docs/roles-triggers-and-handoffs.md`.

## Three path layers

| Layer | Path | Use for |
|---|---|---|
| Skill | Installed bindify skill | Commands + templates |
| Active WIP | `wip-docs/<feature>/<plan>/` at host root | brief / proposal / plan / updates / verify. Coordinator at `wip-docs/<feature>/coordinator.md` |
| Tracking | `.bindify/` or `bindify/` | `project/`, `architecture/`, `history/`; migrate `development/` at packaging |

Never open the tracking folder looking for skill command specs or templates.

## Roles (pick one hat per turn)

| Role | Do | Stop if |
|---|---|---|
| **Orchestrator** | Plan, publish, package; optionally review or locally execute when the human asks | You start implementing after `publish-plan` without an explicit execute ask |
| **Executor** | `iterate-planning-mode` on the draft PR head only | You create branches or edit existing plan steps |
| **Reviewer** | `review-plan` on a ready `plan/` or `plan-iteration-N/` PR | Head is `plan-fixes/*` or the PR is still draft |

Defaults live in tracking `project/profile.md` → **Agents**.

## Read order

1. Skill `SKILL.md` + the relevant `references/commands/<name>.md`
2. Feature/fix question before a brief → `investigate`
3. `wip-docs/<feature>/<plan>/` for the branch you are on, plus sibling plan folders under that feature
4. Tracking `project/profile.md` + `project/environment.md`
5. Tracking `architecture/_map.md` when reasoning about impact (read the `## Diagram` fence plus object edges)
6. Skill `references/docs/workflow.md` when branch or link graph is unclear
7. Plan `## Diagram` and feature coordinator `## Diagram` when a step needs the change slice

## Cloud & Linux agents (macOS/iOS codebases)

- Do not run `xcodebuild`, `xcrun`, or Simulator
- If `test-failure.log` exists at repo root, fix those errors first, delete the log, commit
- Record `not run here` for build/test Done Criteria that need macOS
- Focus on typed source changes + `wip-docs/<feature>/<plan>/updates.md` evidence
