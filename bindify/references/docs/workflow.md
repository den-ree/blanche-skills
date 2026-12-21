# Bindify Workflow — Visual Reference

Load when setting up a product, publishing plan branches, or repairing markdown links. Do not load on every command — use `SKILL.md` for the command table. Role and trigger detail: `roles-triggers-and-handoffs.md`.

---

## Repo and branch model

Active WIP lives in the **product** repo under `wip-docs/<feature>/<plan>/`. Durable memory lives in the Bindify tracking repo (`.bindify/` or `bindify/`, often a submodule). Several plans of one feature keep their own folders.

```
main  or  release/*
└── feature/<feature-slug>              ← pushed by publish-plan; no PR in that command
    └── plan/<plan-slug>                ← draft PR into feature
        └── plan-iteration-N/<leaf>     ← next publish of same plan after a PR already exists
            └── plan-fixes/<…>          ← review-plan only; draft into the reviewed head
```

**Branch rules:**

- `publish-plan` creates the stack and opens the draft plan PR. Orchestrator returns the handoff; executor implements (remote or local when the human asks).
- A different plan, while on `plan/<other>`, `plan-iteration-N/<other>`, or `plan-fixes/…` of the same feature, is cut from that tip. The draft PR still targets `feature/<feature-slug>`. Do not check out the feature branch first.
- Merge a plan PR into the feature branch with a merge commit. After the earlier plan merges, the later pull request contains only the later plan.
- Executor commits only on the draft head. Never creates branches.
- `review-plan` may append fix steps on `plan-fixes/` once.
- Package **per plan** with `publish-bindify-pr` on the plan head after sign-off, **before** the plan PR merges into its base: tracking PR (migrate + `log-pr` + history) first, then product WIP cleanup + gitlink on the **same** product PR. Tracking merge is not required for cleanup.
- Feature → `main` / `release/*` is a **human** PR outside bindify.
- History `pr-open` at package; `merged` = plan PR merged into its base.

```mermaid
flowchart LR
    subgraph product [Product_repo]
        featureBr["feature/slug"]
        planBr["plan/slug draft PR"]
        fixesBr["plan-fixes optional"]
    end

    subgraph tracking [Bindify_tracking]
        hist["history/"]
        dev["development/"]
    end

    featureBr --> planBr
    planBr --> fixesBr
    planBr -->|"publish-plan"| hist
    planBr -->|"package before merge"| dev
```

---

## Pipeline roles

```mermaid
sequenceDiagram
    participant Human
    participant Orchestrator
    participant Executor
    participant Reviewer
    participant Tracking

    Human->>Orchestrator: dialogue, brief, proposal
    Human->>Orchestrator: approve proposal
    Orchestrator->>Orchestrator: save-agent-plan, publish-plan
    Orchestrator->>Tracking: in-progress history card
    Note over Orchestrator: return handoff, no poll
    loop until DONE or checkpoint
        Executor->>Executor: iterate-planning-mode
        Executor-->>Human: checkpoint stop when set
    end
    Executor->>Executor: generate-verify, gh pr ready
    Reviewer->>Reviewer: review-plan
    Reviewer-->>Executor: plan-fixes draft when needed
    Human->>Orchestrator: sign-off, package
    Orchestrator->>Tracking: publish-bindify-pr opens tracking PR
    Orchestrator->>Orchestrator: same product PR drops wip-docs
    Note over Orchestrator,Tracking: no wait for tracking merge
    Human->>Human: merge plan into feature
    Human->>Human: feature into main outside bindify
```

**Orchestrator (planner + packager):** draft-brief → generate-proposal → save-agent-plan → publish-plan → handoff → `publish-bindify-pr` after sign-off. May run `review-plan` or local `iterate-planning-mode` when the human asks / project profile says so.

**Executor:** iterate-planning-mode (loop or one step) → summarize-work-for-updates → finish path. Same draft-PR branch lock for remote and local runs.

**Reviewer:** review-plan (build/CI gate + scope) → optional plan-fixes draft. May be the orchestrator or a separate agent.

**Packager:** `publish-bindify-pr` on the plan head before merge (runs `log-pr` inside; tracking PR then product cleanup).

---

## Nested change diagrams

Each plan is its own change map and a slice of the architecture picture. History cards write that outcome back onto the bigger picture. Detail and refresh points: `layout.md`.

```mermaid
flowchart TB
  map["_map.md bigger picture"]
  coord["coordinator.md feature slice"]
  plan["plan.md plan + steps"]
  hist["history card outcome"]
  map --> coord
  coord --> plan
  hist --> map
  plan -->|"shared object ids"| map
```

- `save-agent-plan` writes the plan diagram and refreshes the feature coordinator diagram. It does not write tracking `_map.md`.
- `generate-history-summary` writes the card diagram and regenerates the `_map.md` overlay from architecture edges plus all history cards.
- `scan-architecture` rewrites the map diagram from object edges after bootstrap or fill.
- `updates.md` stays append-only evidence. Diagrams are not rewritten after each step.

---

## Markdown link graph

Use inline `[[wiki-links]]` and a `## Related` section on non-history files. Run `update-links` at `generate-verify` and at migration (not after every write).

```mermaid
flowchart TD
    coordinator["coordinator.md"]
    brief["brief.md"]
    proposal["proposal.md"]
    plan["plan.md"]
    updates["updates.md"]
    verify["verify.md"]
    historyIndex["history/index.md"]
    historyEntry["history/entries"]

    coordinator <--> brief
    brief <--> proposal
    proposal <--> plan
    plan <--> updates
    updates <--> verify
    updates <--> historyEntry
    verify <--> historyEntry
    historyIndex <--> historyEntry
```

---

## Orchestrator, executor, reviewer

Default topology: human + desktop Claude as **orchestrator**. Executors may be a separate harness (cloud, CI, another session) triggered by draft PR / comment / manual start, or the same desktop session when the human explicitly asks to execute. Reviewer may be the orchestrator in a later task or another agent on ready-for-review.

Shared filesystem is the channel: one `STEP_ID` (or a loop via `next_step.py`) against `wip-docs/<feature>/<plan>/plan.md`. Read sibling plan folders before the step. Full handoff fields and trigger examples: `roles-triggers-and-handoffs.md`.
