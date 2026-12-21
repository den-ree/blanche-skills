# Command: save-agent-plan

Generate and save `plan.md` from an approved `proposal.md` into the active `wip-docs/` folder.

---

## When to use

- A proposal was reviewed by a human and approved
- The team is ready to transform proposal steps into executable plan steps
- A source-of-truth `plan.md` is needed for `iterate-planning-mode`

---

## Inputs

| Input | Required | Description |
|---|---|---|
| `CATEGORY` | yes | `features` \| `fixes` \| `refactor` \| `chore` — must match proposal/brief metadata |
| `FEATURE_NAME` | yes | Feature name in kebab-case |
| `PLAN_NAME` | yes | Plan name in kebab-case |
| `PATH_TO_PROPOSAL_MD` | no | Defaults to `wip-docs/<feature-slug>/<plan-slug>/proposal.md` |
| `PATH_TO_BRIEF_MD` | no | Defaults to `wip-docs/<feature-slug>/<plan-slug>/brief.md` |
| `ALLOW_OVERWRITE` | no | `true` only when human explicitly approves replacing an existing `plan.md` |
| `CHAT_DECISION` | no | Explicit user words from this chat approving/rejecting the proposal. When set, fill `Human review` before generating the plan |

---

## Output path

Write to:

```
wip-docs/<feature-slug>/<plan-slug>/plan.md
```

If `plan.md` already exists and `ALLOW_OVERWRITE` is not `true`, stop and ask. Do not write `plan-v2.md`. Revisions after publish use `plan-iteration-N/` branches via `publish-plan`.

---

## Procedure

Read `references/docs/working-style.md` first. Chat is caveman. `plan.md` stays normal prose.

1. Resolve the active WIP path
   - Validate `CATEGORY`, `FEATURE_NAME`, and `PLAN_NAME`
   - Ensure output lands in `wip-docs/` at the host project root
   - Confirm metadata matches existing `brief.md` / `proposal.md` when present
   - If path is ambiguous, stop and ask the human

2. Resolve approval
   - Read `PATH_TO_PROPOSAL_MD` fully
   - If `Human review → Decision` is already `approved` or `approved with changes`, use it
   - Else if the user made an **explicit** statement about this proposal in chat (`CHAT_DECISION` or clear words like "approved", "approved with changes: …", "rejected"):
     - Fill `Human review` on the proposal: Decision, `Recorded: YYYY-MM-DD — "<quoted words>"`, plus any Changes to approach/steps they named
     - Save the updated `proposal.md`
   - Anything short of an explicit statement about this proposal → stop and ask
   - If decision is `rejected` or ambiguous, stop

3. Gather plan context
   - Read proposal: `Primer`, `In this project`, `Proposed steps` (including Done when), `Risks and unknowns`, `Human review`
   - Read `brief.md` when available for goals, constraints, and success criteria
   - Read sibling plan folders under `wip-docs/<feature-slug>/` (`brief.md`, `proposal.md`, `plan.md`, `updates.md`, `verify.md` when present) and the feature `coordinator.md`

4. Generate the execution plan
   - Use the **skill** template `references/templates/plan.md`
   - Convert approved proposal into actionable, ordered steps
   - `Context` carries primer subject, In this project rows, and human review changes — not rationale essays
   - Each step is the minimum work that satisfies the approved proposal. Do not add steps for later, scaffolding, or speculative flexibility
   - **Done Criteria** = copy each step's proposal `Done when` lines verbatim (typed `test:` / `build:` / `manual:`). Do not invent extra criteria
   - Implementation tasks name the ponytail rung when relevant, and cite primer parameter names/values from In this project
   - If the approved proposal is heavier than an earlier rung and the human was not shown that rung, stop and ask once. If they approved after seeing it, follow the approval
   - Prototype-First: for interactive UI features, `Step-001` is a full-flow UI prototype using static/mock state; set `**Checkpoint:** human` on Prototype steps
   - Each step must include: `Step ID`, `Goal`, `Inputs/Dependencies`, `Implementation Tasks`, `Expected Outputs`, `Done Criteria` (and `Checkpoint` when set)
   - Each step includes `**Architecture:**` bullets (`created` / `modified` / `touches` plus a wiki-link) when the proposal or brief names modules. If architecture is missing, write `missing` and keep the step. Do not invent objects
   - Include explicit Scope / Out of scope and Risks/Assumptions
   - Add `## Nearby work`: one bullet per sibling plan, with its repo-relative path and the areas its docs say will change. Steps stay off those areas, or say how they account for them. Omit the section when there are no siblings
   - Add `## Diagram` with one mermaid fence: a subgraph for this plan, one node per step, and edges from each step to the architecture object ids that step names. Follow `references/docs/layout.md` mermaid rules. If a step has no Architecture targets, still draw the step sequence

5. Save as markdown
   - Create `wip-docs/` if needed
   - If `plan.md` exists and `ALLOW_OVERWRITE` is not `true`, stop and ask
   - Save to `wip-docs/<feature-slug>/<plan-slug>/plan.md`
   - Include header metadata: `Category`, `Feature`, `Plan`
   - Keep content plain markdown only
   - Refresh `wip-docs/<feature-slug>/coordinator.md` `## Diagram`: list every plan folder under that feature and the architecture objects those plans name. Create the coordinator from the template if it is missing. Do not rewrite session log entries
   - Do **not** write tracking `architecture/_map.md` from WIP

6. Link maintenance
   - Do not run `update-links` here; that runs at `generate-verify` and at migration

---

## Guardrails

- Use repo-relative paths only
- Do not invent decisions not present in approved proposal or brief
- Do not invent Done Criteria beyond the proposal's Done when lines
- Do not include source code in `plan.md`
- Do not execute implementation work in this command
- Do not modify `updates.md` or `verify.md`
- Do not write the plan into the Bindify tracking submodule yet
- Do not write tracking `architecture/_map.md` from this command
- Do not create `plan-v*.md` fallbacks
- If proposal approval state is missing or invalid, stop and ask

---

## Acceptance criteria

- Plan file is saved under `wip-docs/<feature-slug>/<plan-slug>/plan.md`
- Header includes Category / Feature / Plan metadata for migration
- Plan reflects approved proposal steps and review adjustments
- Done Criteria match proposal Done when lines (typed prefixes preserved)
- Prototype steps carry `Checkpoint: human`
- Contains `Context`, Scope, Out of scope, and Risks/Assumptions
- Steps that name modules carry `Architecture` bullets, or `missing` when architecture is absent
- `plan.md` has a `## Diagram` mermaid fence of its steps and architecture slice
- Feature `coordinator.md` `## Diagram` lists this plan on the feature slice
- Tracking `architecture/_map.md` was not written
