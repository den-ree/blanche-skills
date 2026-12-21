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

## Nested diagrams

Diagrams live in markdown as one `## Diagram` mermaid fence per file. Markdown stays the source of truth. Shared node ids: architecture object ids (`app-shell`) and plan/step ids (`modern-plan`, `Step-001`). Wiki-links stay outside the fence. Obsidian mermaid does not follow `[[wiki-links]]`.

| Home | File | What it shows | Refresh when |
|---|---|---|---|
| Bigger picture | tracking `architecture/_map.md` | Object edges, with history-card `created` / `modified` / `touches` overlaid on labels | `scan-architecture` bootstrap/fill, and `generate-history-summary` |
| Feature slice | `wip-docs/<feature>/coordinator.md` (later the migrated coordinator) | This feature's plans and the architecture objects those plans name | `save-agent-plan` (and `coordinate-updates` when the Plans table changes) |
| Plan + steps | `plan.md` | One subgraph for the plan, a node per step, edges from each step to the architecture objects that step will change | `save-agent-plan`. `review-plan` rewrites the fence after appending fix steps. Executors do not rewrite it during apply |
| History outcome | `history/entries/<date>-<slug>.md` | That card's YAML `touches` / `modified` / `created` lists | `generate-history-summary` |

`save-agent-plan` does **not** write tracking `architecture/_map.md`. Active work stays in `wip-docs/` until packaging. History cards may start at draft PR, so the map overlay can move before migration.

Do not rewrite diagrams after each `updates.md` step. Step evidence stays in the log until the history card synthesizes it.

### Mermaid rules

- Flowchart only. No `click` handlers. No `style` / `classDef` directives.
- Mermaid node ids use underscores: `app-shell` → `app_shell`, `Step-001` → `Step_001`. Labels keep the real ids: `app_shell["app-shell"]`.
- Quote labels that contain spaces, colons, or other special characters.
- Draw map edges from object files. Draw the overlay from history-card YAML, not from a second hand-drawn graph.
- If architecture is missing, still draw the step sequence and flag `missing`. Do not invent objects.
- `update-links` leaves mermaid fences unchanged and still normalizes wiki-links outside them.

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
