---
type: history
status: in-progress
date: 2026-03-01
tags:
  - history
  - overview
pr: "https://github.com/example/demo/pull/42"
merge: ""
plan: "[[development/features/demo/plans/modern-plan/brief.md]]"
updates: "[[development/features/demo/plans/modern-plan/updates.md]]"
touches:
  - "[[architecture/modules/auth-service]] — explicit history note wins over plan steps"
modified:
  - "[[architecture/modules/app-shell]]"
created: []
---

# Shell focus connections

Matched dots and recorded relationship notes under the architecture grid.

## Diagram

```mermaid
flowchart LR
  demo_modern_plan["Shell focus connections"]
  app_shell["app-shell"]
  auth_service["auth-service"]
  demo_modern_plan -->|modified| app_shell
  demo_modern_plan -->|touches| auth_service
```
