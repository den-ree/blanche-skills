# Plan: Active only

**Category:** `features`
**Feature:** `demo`
**Plan:** `active-only`
**Date:** 2026-03-10

## Execution Steps

### Step-001: Draft panels
**Goal:** Keep an active plan visible without a history card.
**Done Criteria:**
- `manual: active card expands plan steps`
**Architecture:**
- `created` [[architecture/modules/content-api]] — active plan seeds a content endpoint stub
- `modified` [[architecture/modules/app-shell]] — shell points at the stub

## Diagram

```mermaid
flowchart TB
  subgraph active_only ["active-only"]
    Step_001["Step-001: Draft panels"]
  end
  content_api["content-api"]
  app_shell["app-shell"]
  Step_001 -->|created| content_api
  Step_001 -->|modified| app_shell
```
