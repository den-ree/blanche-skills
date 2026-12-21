---
type: history
status: in-progress  # in-progress | pr-open | merged | abandoned
date: YYYY-MM-DD
tags:
  - history
  - <topic>
pr: ""
merge: ""
plan: "[[plan]]"
updates: "[[updates]]"
touches: []
modified: []
created: []
---

# Short Outcome Title

Two or three sentences. While `in-progress`, state the intended outcome from the brief. At `pr-open` or `merged`, state the synthesized result (`merged` = plan PR into its base). At `abandoned`, state the reason. Step evidence stays in `updates.md`.

Touches [[object-id|Object Name]].

## Diagram

Outcome slice. Draw from the same `touches` / `modified` / `created` lists as the YAML properties. Empty lists still get the outcome node. Shared object ids with `architecture/_map.md`. See `references/docs/layout.md`.

```mermaid
flowchart LR
  feature_plan["Short Outcome Title"]
  object_id["object-id"]
  feature_plan -->|touches| object_id
```
