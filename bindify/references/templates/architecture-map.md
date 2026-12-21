# Architecture Map — [Product]

**id:** `architecture-map`
**type:** `system`
**status:** `evolving`
**repo:** `primary-product-repo`

---

## Overview

_2–4 sentences. The shape of the system at the highest level: the main repos, the major layers, and how
they talk to each other. This is the reliable skeleton — keep it small and correct. Detail lives in the
individual object files, not here._

---

## Layers

_The handful of top-level groupings the system divides into. Link the anchor object of each._

- **UI** — [[architecture/modules/<ui-shell>]]
- **Domain** — [[architecture/modules/<domain-core>]]
- **Data** — [[architecture/data/<store>]]
- **Integrations** — [[architecture/modules/<integration>]]

---

## Top-level objects

_Every architecture object, grouped by type. `scan-architecture` keeps this index in sync._

### Systems
- [[architecture/system/<name>]]

### Modules & services
- [[architecture/modules/<name>]]

### Data models
- [[architecture/data/<name>]]

### Standards & patterns
- [[architecture/standards/<name>]]

---

## Diagram

Bigger picture. Generate from object **Depends on** / **Used by** / **Standards & patterns** edges.
Overlay `created` / `modified` / `touches` from history cards onto object labels. Rewrite this fence
after `scan-architecture` and after `generate-history-summary`. See `references/docs/layout.md`.

```mermaid
flowchart TB
  subgraph ui ["ui"]
    ui_shell["<ui-shell>"]
  end
  subgraph domain ["domain"]
    domain_core["<domain-core>"]
  end
  ui_shell --> domain_core
```

---

## Conventions

- One object = one file. Filenames are the object `id`.
- Edges are derived from `[[wiki-links]]` in **Depends on**, **Used by**, and **Standards & patterns**.
- Object **Responsibility** is stable; `scan-architecture fill` only appends to **Change log** and adds edges.
- The `## Diagram` fence is generated from those edges plus history-card link lists. Do not hand-draw a second graph.

---

## Related

- [[SKILL.md]]
