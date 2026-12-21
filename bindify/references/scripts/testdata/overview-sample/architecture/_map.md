# Architecture map

## Layers

- **ui** — [[architecture/modules/app-shell]]
- **domain** — [[architecture/modules/auth-service]] [[architecture/modules/content-api]]

## Top-level objects

### Modules & services
- [[architecture/modules/app-shell]]
- [[architecture/modules/auth-service]]
- [[architecture/modules/content-api]]

### Standards & patterns
- [[architecture/standards/logging]]

## Diagram

```mermaid
flowchart TB
  subgraph ui ["ui"]
    app_shell["app-shell · modified"]
  end
  subgraph domain ["domain"]
    auth_service["auth-service · touches"]
    content_api["content-api · modified"]
  end
  subgraph standards ["standards"]
    logging["logging"]
  end
  app_shell --> auth_service
  app_shell --> content_api
  auth_service --> content_api
  app_shell --> logging
```
