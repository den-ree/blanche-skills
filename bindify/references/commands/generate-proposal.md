# Command: generate-proposal

Generate `proposal.md` from a ready `brief.md`, then hand off to human review.

---

## When to use

- `wip-docs/<feature-slug>/<plan-slug>/brief.md` exists and is marked `ready for proposal`
- The team needs a primer-based implementation proposal
- Human review should happen before creating `plan.md`

---

## Inputs

| Input | Required | Description |
|---|---|---|
| `CATEGORY` | yes | `features` \| `fixes` \| `refactor` \| `chore` — must match brief metadata |
| `FEATURE_NAME` | yes | Feature name in kebab-case — must match brief metadata |
| `PLAN_NAME` | yes | Plan name in kebab-case — must match brief metadata |
| `PATH_TO_BRIEF_MD` | no | Defaults to `wip-docs/<feature-slug>/<plan-slug>/brief.md` |

---

## Output path

Write to:

```
wip-docs/<feature-slug>/<plan-slug>/proposal.md
```

---

## Procedure

Read `references/docs/working-style.md` first. Chat is caveman. `proposal.md` stays normal prose.

1. Validate inputs and path
   - Confirm `PATH_TO_BRIEF_MD` (default `wip-docs/<feature-slug>/<plan-slug>/brief.md`) exists
   - Confirm brief header `Category` / `Feature` / `Plan` match the inputs (or infer inputs from the brief)

2. Validate brief readiness
   - Read `brief.md` fully
   - Confirm `Status` is `ready for proposal`
   - If not ready, stop and ask for brief updates

3. Research before writing
   - Read sibling plan folders under `wip-docs/<feature-slug>/` (`brief.md`, `proposal.md`, `plan.md`, `updates.md`, `verify.md` when present) and `wip-docs/<feature-slug>/coordinator.md`. Those docs say what nearby work intends to change.
   - Climb the ponytail ladder: need, existing code, stdlib, native platform, installed dependency, one line, then the minimum that works. Read the code the change would touch first.
   - Identify the **primer subject**: the main technology, platform API, algorithm, or domain concept the change introduces or depends on. For a fix, the mechanism that failed. At most two primers. If nothing needs teaching, plan `Primer: none — <one line>`.
   - Read installed SDK / library docs and existing repo usage for that subject. Run `research-codebase` when the area is unfamiliar. Record paths actually read under **Sources**.

4. Generate proposal content
   - Use the **skill** template `references/templates/proposal.md` (not the project tracking folder)
   - Copy `Category`, `Feature`, `Plan` from the brief into the proposal header
   - **Primer** teaches the subject in general terms. No project names, no "why we chose this", no recommendations. Fill What it is, How it works, parameter table (max 8 rows), Fits when, Breaks down when, Neighbours, Sources.
   - **In this project** holds concrete values and paths for this change. Lighter rungs the ladder rejected appear only as Neighbours (facts that separate them). The picked rung appears as rows here.
   - If the brief locked a heavier solution and the user has not been shown an earlier rung that meets the same goals, stop and ask once. If they already picked after seeing it, follow that pick. Do not re-argue an explicit request.
   - **Proposed steps**: fill Description, Target outputs, and **Done when** (one line per step, prefixed `test:`, `build:`, or `manual:`). Commands for `test:` / `build:` come from tracking `project/environment.md` when present.
   - **Prototype-First:** for a new UI feature or interactive flow, `Step-001` is a `UI Prototype` (mock state, full interactive navigation, zero backend/persistence)
   - Fill `Risks and unknowns` (≤ 3 bullets)
   - Budgets: Primer ≤ 300 words (+ parameter table); Risks ≤ 3 bullets
   - Set `Status` to `proposed`
   - Leave `Human review` empty for the human (or for a later chat-recorded decision)

5. Save markdown
   - Save plain markdown only to `wip-docs/<feature-slug>/<plan-slug>/proposal.md`

6. Link maintenance
   - Templates already carry `## Related`. Do not run `update-links` here; that runs at `generate-verify` and at migration.

---

## Guardrails

- Primer explains the technology; project choices are facts in `In this project` — never recommendation prose
- Budgets: Primer ≤ 300 words (+ table); Risks ≤ 3 bullets
- Prototype-first: user-facing features must introduce a mock UI prototype in Step-001 before backend wiring
- Every proposed step has a typed `Done when` (`test:` / `build:` / `manual:`)
- Do not create or modify `plan.md`
- Do not mark proposal as `approved` here — approval is a human decision (hand-edit or explicit chat recorded later by `save-agent-plan`)
- Use repo-relative paths in outputs
- Do not write into the Bindify tracking submodule for active WIP
- If brief context is insufficient, or necessity was never picked, stop and ask
- Do not add a dependency, abstraction, or step the ladder rejects unless the brief explicitly requires it

---

## Acceptance criteria

- `wip-docs/<feature-slug>/<plan-slug>/proposal.md` exists with matching Category/Feature/Plan metadata
- Proposal has Primer (or `Primer: none`), In this project, Proposed steps with typed Done when, and Risks ≤ 3 bullets
- If user-facing, Step-001 specifies a Prototype step
- `Status` is `proposed`
- Primer has Sources when a primer was written; no project-specific or recommendation text in Primer
