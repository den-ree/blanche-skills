# Bindify path layout

## Three path layers

| Layer | Where | What | Agent rule |
|---|---|---|---|
| **Skill** | Installed skill (e.g. `~/.agents/skills/bindify/`) | `SKILL.md`, `references/commands/`, `references/templates/` | How to run bindify. Always read commands/templates from here. |
| **Active WIP** | `<project-root>/wip-docs/<feature>/<plan>/` | `brief.md`, `proposal.md`, `plan.md`, `updates.md`, `verify.md`. Coordinator at `wip-docs/<feature>/coordinator.md` | Write the active plan here. Several plans of one feature can sit side by side. |
| **Tracking** | `<project-root>/.bindify/` or `bindify/` | `development/`, `architecture/`, `history/`, `project/` | Durable memory. Exception: `history/` may start at draft PR. |

Resolve tracking root as: explicit path → `.bindify/` → `bindify/` → ask if neither.

## Why `wip-docs/`

The tracking repo is often a nested git repo / submodule. Many agents cannot reliably write inside submodule or hidden-dot boundaries during apply. `wip-docs/` stays in the host project root.

## Active WIP tree

```
<project-root>/
├── wip-docs/
│   └── <feature-slug>/
│       ├── coordinator.md
│       ├── <plan-slug>/
│       │   ├── brief.md
│       │   ├── proposal.md
│       │   ├── plan.md
│       │   ├── updates.md
│       │   └── verify.md
│       └── <other-plan-slug>/
│           └── …
├── .bindify/  or  bindify/   ← tracking
└── ... product source ...
```

`<feature-slug>` matches `feature/<feature-slug>` and the `Feature` header. `<plan-slug>` matches the leaf of `plan/<plan-slug>` and the `Plan` header. `plan-iteration-N/<plan-slug>` and `plan-fixes` for that plan use the same folder. `plan-v2.md` and later stay inside the plan folder.

The coordinator is once per feature, shared by that feature's plans.

Resolve a folder:

- Drafting uses `FEATURE_NAME` and `PLAN_NAME`.
- On `plan/<leaf>` or `plan-iteration-N/<leaf>`, the plan folder is `<leaf>`.
- On `plan-fixes/…`, the plan folder is the leaf of that pull request's base (`plan/<leaf>` or `plan-iteration-N/<leaf>`).
- The feature folder is the `Feature` header in that plan folder.
- If that does not resolve to one folder, stop and ask.
- If markdown files sit directly in `wip-docs/` (`wip-docs/brief.md` and the other flat names), stop and ask. Do not write a nested tree beside them.

A later plan reads the other plan folders under the same feature. Those docs are the map of what the earlier work intends to change. `plan.md` records them under `## Nearby work`. Implementation reads them again and stops if a step would change an area a sibling doc says it owns.

Packaging (`publish-bindify-pr`) copies one plan folder to `development/<category>/<feature>/plans/<plan>/`, merges the feature coordinator, opens the tracking PR with logs/history, then deletes that plan folder on the **existing** product PR (and bumps the submodule gitlink when applicable). The feature folder, including `coordinator.md`, goes away only when no plan folders remain. Sibling plan folders stay.

## Tracking tree

```
.bindify/   (or bindify/)
├── project/
│   ├── profile.md
│   ├── environment.md
│   ├── local.md              ← gitignored
│   └── commands/             ← optional project overrides
├── history/
│   ├── index.md
│   └── entries/
├── architecture/
│   ├── _map.md
│   ├── system|modules|data|standards/
└── development/
    ├── features|fixes|refactor|chore/
    │   └── <feature>/
    │       ├── coordinator.md
    │       └── plans/<plan>/…
    └── fixes/<feature>/hotfixes.md
```

Canonical command specs and templates always come from the **skill**, not from tracking.

## Project adaptation

Host projects adapt via tracking `project/` (`configure-project`):

- Committed: `profile.md` (includes **Agents** defaults), `environment.md`, optional `project/commands/`
- Machine-local: `local.md` (gitignored); never secrets in committed docs
- Resolution for run/test: `project/environment.md` is source of truth — agents must not guess
- Role/trigger contract: skill `references/docs/roles-triggers-and-handoffs.md`
