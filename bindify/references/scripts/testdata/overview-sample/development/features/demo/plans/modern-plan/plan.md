# Plan: Modern connections

**Category:** `features`
**Feature:** `demo`
**Plan:** `modern-plan`
**Date:** 2026-03-01

## Execution Steps

### Step-001: Wire shell focus
**Goal:** Surface matched dots and connection notes for shell work.
**Done Criteria:**
- `manual: focus a heavily connected update and read Why they’re connected`
- `test: fixture covers missing and present notes`
**Architecture:**
- `modified` [[architecture/modules/app-shell]] — panel explains shell relationships
- `touches` [[architecture/modules/auth-service]] — dependency note reused when history note missing

### Step-002: Web plan panels
**Goal:** Make logged and planned steps scan like a web UI.
**Done Criteria:**
- `build: shared inline and full step panels render`
**Architecture:**
- `modified` [[architecture/modules/app-shell]] — step disclosure buttons keep actions outside the toggle

## Diagram

```mermaid
flowchart TB
  subgraph modern_plan ["modern-plan"]
    Step_001["Step-001: Wire shell focus"]
    Step_002["Step-002: Web plan panels"]
    Step_001 --> Step_002
  end
  app_shell["app-shell"]
  auth_service["auth-service"]
  Step_001 -->|modified| app_shell
  Step_001 -->|touches| auth_service
  Step_002 -->|modified| app_shell
```

## Related

- `[[brief.md]]`
- `[[updates.md]]`
