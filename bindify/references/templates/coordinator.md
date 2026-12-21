# Coordinator — [Feature / Fix / Refactor / Chore Name]

**Category:** `features` | `fixes` | `refactor` | `chore`  
**Feature:** [feature-name in kebab-case]  
**Plan:** [plan-name in kebab-case] _(optional until a plan exists)_  
**WIP path:** `wip-docs/<feature-slug>/coordinator.md`  
**Status:** `active` | `paused` | `done`  
**Started:** YYYY-MM-DD  
**Last updated:** YYYY-MM-DD  

---

## Intent

_One paragraph. What is this work about and why does it exist?
Written from the human's perspective — not a spec, just the honest reason._

---

## Plans

| Plan | Status | Notes |
|---|---|---|
| `<plan-name>` | `proposed` \| `in progress` \| `done` | One line on scope |

---

## Diagram

Feature slice: this feature's plans and the architecture objects those plans name. Rewrite from sibling `plan.md` Architecture bullets. Shared object ids with each plan diagram and tracking `architecture/_map.md`. See `references/docs/layout.md`.

```mermaid
flowchart TB
  subgraph feature_slug ["<feature-name>"]
    plan_slug["<plan-name>"]
    other_plan["<other-plan-name>"]
  end
  object_id["<object-id>"]
  plan_slug -->|modified| object_id
```

---

## Session log

Each entry below is a summary of one human–AI dialogue session.
Add a new entry at the top (newest first) after each meaningful conversation.

---

### YYYY-MM-DD — [short title of what was discussed]

**Discussed:**
_What was talked about. Key questions raised. Context given to the AI._

**Decided:**
_What was settled. Which approach was chosen. What was ruled out._

**Pivots:**
_Anything that changed from a previous decision, and why._

**Next:**
_What the human intends to do next — start a plan, review a proposal, run a step._

---

<!-- Add older entries below as new sessions happen -->

---

## Related

- `[[brief.md]]`
- `[[proposal.md]]`
- `[[plan.md]]`
- `[[updates.md]]`
- `[[verify.md]]`
