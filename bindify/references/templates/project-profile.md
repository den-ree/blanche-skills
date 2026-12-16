# Project profile — [Project Name]

**Category:** `web` | `mobile` | `cli` | `library` | `other`  
**Stack:** _e.g. Next.js 15, TypeScript, SwiftUI, Rails_  
**Package manager / toolchain:** _e.g. pnpm, cargo, xcodebuild_  
**Last updated:** YYYY-MM-DD

---

## Overview

_One short paragraph: what this project is and how Bindify agents should think about it._

---

## Agents

Defaults for who runs which role. Full contract: skill `references/docs/roles-triggers-and-handoffs.md`.

| Setting | Value | Notes |
|---|---|---|
| Orchestrator | `_e.g. desktop Claude_` | Plans, publishes, packages |
| Executor | `remote` \| `local` \| `off` | `local` = human may ask orchestrator to run `iterate-planning-mode` |
| Reviewer | `orchestrator` \| `agent` \| `human_only` | Who runs `review-plan` after ready |
| Trigger notes | `_e.g. draft PR → executor; ready → review; /bindify execute comment_` | Host-specific; Bindify does not ship workflows |
| GitHub App slug | `_e.g. my-bot_` | PR author must be `<slug>[bot]` |
| Commit author override | `_optional: Name <email@example.com>_` | Leave blank to keep the existing git identity |

---

## Conventions

_Repo-specific norms agents must follow (folder layout, naming, PR style, monorepo package boundaries)._

- ...

---

## Constraints

_Hard limits: platforms, versions, "do not touch" areas, compliance._

- ...

---

## Related

- `[[environment.md]]`
- `[[../architecture/_map.md]]`
