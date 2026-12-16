# Command: generate-verify

Read `updates.md` for a completed plan and generate a `verify.md` human review checklist focused on **manual** criteria.

This command prepares human review of step evidence. It does not produce the root user-facing summary; that happens later via `generate-history-summary`.

---

## When to use

- All steps in `plan.md` are complete (or the finish path of `iterate-planning-mode` is running)
- All steps have a corresponding entry in `updates.md`
- Ready to hand off: `review-plan` when the ready head is `plan/<leaf>` or `plan-iteration-N/<leaf>`, or a human when the ready head is `plan-fixes/*`

Usual order:
1. complete step work in `wip-docs/<feature-slug>/<plan-slug>/updates.md`
2. run `generate-verify` → `wip-docs/<feature-slug>/<plan-slug>/verify.md` (also from `iterate-planning-mode` finish path)
3. mark the product draft PR ready (`gh pr ready`) — finish path
4. on a `plan/<leaf>` or `plan-iteration-N/<leaf>` head, run `review-plan`
5. package per plan via `publish-bindify-pr` after sign-off, before the plan PR merges (tracking PR then product WIP cleanup)
6. run `generate-history-summary` (`pr-open`, then `merged` when the plan PR merges into its base)

---

## Inputs

| Input | Required | Description |
|---|---|---|
| `PATH_TO_PLAN_MD` | no | Defaults to `wip-docs/<feature-slug>/<plan-slug>/plan.md` |
| `PATH_TO_UPDATES_MD` | no | Defaults to `wip-docs/<feature-slug>/<plan-slug>/updates.md` |
| `PATH_TO_BRIEF_MD` | no | Defaults to `wip-docs/<feature-slug>/<plan-slug>/brief.md` — for success criteria |

---

## Procedure

1. Read `PATH_TO_PLAN_MD` — list steps and their Done Criteria
2. Read `PATH_TO_UPDATES_MD` — collect Evidence subsections (`not run here` lines)
3. Read `PATH_TO_BRIEF_MD` — extract success criteria
4. If tracking `project/environment.md` exists, pull Dev server and Verification commands into **How to run**
5. Write `wip-docs/<feature-slug>/<plan-slug>/verify.md` from the skill template `references/templates/verify.md`:
   - **Manual checks**: every `manual:` Done Criterion, grouped by step
   - **Not run here**: every automated criterion recorded as not run in Evidence
   - **Overall checklist**: brief success criteria + standard "no new scope" item
   - Do **not** list every changed file — the PR diff covers that
6. Include Category / Feature / Plan metadata from brief/plan headers
7. Run `update-links` for `wip-docs/`
8. If invoked standalone (not inside iterate finish path), remind the caller to mark the draft PR ready — or run that finish path. On a ready `plan/<leaf>` or `plan-iteration-N/<leaf>` head, next agent is `review-plan`.

---

## Output

Write to: `wip-docs/<feature-slug>/<plan-slug>/verify.md`

### Rules

- Manual criteria only in the main checklist
- One checkbox per criterion
- Do not invent criteria not in the plan or brief
- Add standard entry: "No new scope was introduced during apply"

---

## Relationship to root history

- `verify.md` is a review checklist (still in `wip-docs/` until migration)
- After migration, history cards synthesize the user/UI digest from the same evidence
- Both link to the same plan evidence; they serve different readers

---

## Acceptance criteria

- `wip-docs/<feature-slug>/<plan-slug>/verify.md` exists with Category / Feature / Plan
- Manual Done Criteria and brief success criteria are listed
- Automated criteria that were not run appear under Not run here
- `update-links` has run for `wip-docs/`
