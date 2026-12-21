# Plan: <human-readable plan title>

**Category:** `features` | `fixes` | `refactor` | `chore`
**Feature:** `<feature-name>`
**Plan:** `<plan-name>`
**WIP path:** `wip-docs/<feature-slug>/<plan-slug>/`
**Migration destination:** `development/<category>/<feature-name>/plans/<plan-name>/`
**Generated From:** approved `proposal.md` (+ optional `brief.md`)
**Date:** <YYYY-MM-DD>

## Context

- Primer subject: <technology or `none`>
- In this project (from proposal):
  - <primer item> → <value> @ `<path>`
- Human review changes: <none | list>

## Scope

- In scope: <items>
- Out of scope: <items>

## Risks and Assumptions

- Risks: <items>
- Assumptions: <items>

## Nearby work

- `wip-docs/<feature-slug>/<other-plan>/plan.md` — <areas that plan says it will change>
- Omit this section when no sibling plan folders exist

## Execution Steps

### Step-001: <title>
**Goal:** <outcome>
**Checkpoint:** human
**Inputs/Dependencies:** <files, modules, approvals>
**Implementation Tasks:**
- <task 1 — cite primer parameter names/values when relevant>
**Expected Outputs:**
- `<repo-relative-path>`
**Done Criteria:**
- `manual: <copied from proposal Done when>`
- `test: <copied from proposal Done when>`
**Architecture:**
- `modified` [[architecture/modules/<object-id>]] — <what this step will change>
- `touches` [[architecture/modules/<object-id>]] — <why>
- Fill when the proposal or brief names modules. If architecture is missing, write `missing` and still keep the step sequence. Do not invent objects.

### Step-002: <title>
**Goal:** <outcome>
**Inputs/Dependencies:** <files, modules, approvals>
**Implementation Tasks:**
- <task 1>
**Expected Outputs:**
- `<repo-relative-path>`
**Done Criteria:**
- `build: <copied from proposal Done when>`
**Architecture:**
- `created` [[architecture/modules/<object-id>]] — <what this step will add>

## Diagram

One mermaid fence for this plan. Step nodes plus edges to architecture object ids. Shared ids with the coordinator, history card, and `architecture/_map.md`. See `references/docs/layout.md`.

```mermaid
flowchart TB
  subgraph plan_slug ["<plan-name>"]
    Step_001["Step-001: <title>"]
    Step_002["Step-002: <title>"]
    Step_001 --> Step_002
  end
  object_id["<object-id>"]
  Step_001 -->|modified| object_id
  Step_002 -->|created| object_id
```

## Related

- `[[brief.md]]`
- `[[proposal.md]]`
- `[[updates.md]]`
