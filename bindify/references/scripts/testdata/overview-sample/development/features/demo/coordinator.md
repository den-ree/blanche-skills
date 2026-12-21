# Demo coordinator

## Intent

Exercise overview focus and plan details.

## Plans

| Plan | Status | Notes |
|---|---|---|
| modern-plan | in-progress | Uses Step headings and recorded evidence |
| legacy-plan | merged | Uses Task headings and sparse history |
| active-only | in-progress | Active work without history card |
| unrelated-docs | merged | No architecture links |

## Diagram

```mermaid
flowchart TB
  subgraph demo ["demo"]
    modern_plan["modern-plan"]
    legacy_plan["legacy-plan"]
    active_only["active-only"]
    unrelated_docs["unrelated-docs"]
  end
  app_shell["app-shell"]
  auth_service["auth-service"]
  content_api["content-api"]
  modern_plan -->|modified| app_shell
  modern_plan -->|touches| auth_service
  active_only -->|created| content_api
  active_only -->|modified| app_shell
  legacy_plan -->|modified| content_api
```
