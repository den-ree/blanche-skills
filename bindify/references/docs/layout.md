# Bindify path layout

## Three path layers

| Layer | Where | What | Agent rule |
|---|---|---|---|
| **Skill** | Installed skill (e.g. `~/.agents/skills/bindify/`) | `SKILL.md`, `references/commands/`, `references/templates/` | How to run bindify. Always read commands/templates from here. |
| **Active WIP** | `<project-root>/wip-docs/` | `brief.md`, `proposal.md`, `plan.md`, `updates.md`, `verify.md`, `coordinator.md` | Write active feature docs here. Flat; one feature at a time. |
| **Tracking** | `<project-root>/.bindify/` or `bindify/` | `development/`, `architecture/`, `history/`, `project/` | Durable memory. Exception: `history/` may start at draft PR. |

Resolve tracking root as: explicit path → `.bindify/` → `bindify/` → ask if neither.

## Why `wip-docs/`

The tracking repo is often a nested git repo / submodule. Many agents cannot reliably write inside submodule or hidden-dot boundaries during apply. `wip-docs/` stays in the host project root.

## Active WIP tree

```
<project-root>/
├── wip-docs/                 ← ACTIVE feature only
│   ├── coordinator.md
│   ├── brief.md
│   ├── proposal.md
│   ├── plan.md
│   ├── updates.md
│   └── verify.md
├── .bindify/  or  bindify/   ← tracking
└── ... product source ...
```

Rules: one active feature; every artifact carries Category / Feature / Plan; migrate via `publish-bindify-pr` / `log-pr`, then remove `wip-docs/`.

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

- Committed: `profile.md`, `environment.md`, optional `project/commands/`
- Machine-local: `local.md` (gitignored); never secrets in committed docs
- Resolution for run/test: `project/environment.md` is source of truth — agents must not guess
