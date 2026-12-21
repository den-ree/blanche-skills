# Command: iterate-planning-mode

Execute plan steps from `plan.md` and produce only each step's declared outputs.

Without `STEP_ID`, **loop**: take the next unfinished step, commit it, then continue until `DONE` or a human **checkpoint**. With `STEP_ID`, run that one step only.

When the last unfinished step completes, finish the apply loop: write `verify.md`, push the **same** draft-PR head, and mark **that** draft PR ready for review.

This command is for the **executor** role. Usual starts: draft-PR trigger, authorized PR comment, or manual handoff. The orchestrator that ran `publish-plan` must not run this unless the human **explicitly** asks for local execute (or `project/profile.md` **Agents → Executor** is `local` and the human asks to implement). The reviewer that runs `review-plan` must not run this either.

Before acting: confirm you are the single runner for this handoff, re-read PR state, and stop if `isDraft` / `headRefName` no longer match.

Draft heads this command may lock:

| Head | After `gh pr ready` |
|---|---|
| `plan/<leaf>` | Stop. Reviewer runs `review-plan` (orchestrator or separate agent). Do not commit again on this branch (except `test-failure.log` from `verify-worktree`). |
| `plan-iteration-N/<leaf>` | Same as `plan/<leaf>`. |
| `plan-fixes/…` | Stop. A human reviews this PR. Do not run `review-plan` again. |

---

## Branch lock (non-negotiable)

Same lock for remote and local executors.

1. Resolve the draft PR head. Prefer the PR from the handoff / the PR that triggered this agent. Otherwise:
   ```bash
   gh pr list --state open --json number,isDraft,headRefName,url \
     --jq '.[] | select(.isDraft==true and ((.headRefName|startswith("plan/")) or (.headRefName|startswith("plan-iteration-")) or (.headRefName|startswith("plan-fixes/"))))'
   ```
   If more than one draft matches, stop and ask. Preferred head = that PR's `headRefName`.
2. Checkout **exactly** that branch. Do not create anything new.
3. **Forbidden:** `git checkout -b` / `git switch -c`; creating any new branch; opening a second PR; editing existing steps in `plan.md` (`review-plan` alone appends fix steps).
4. If not on the triggering draft's `plan/<leaf>`, `plan-iteration-N/<leaf>`, or `plan-fixes/…` head, stop and ask.
5. Every commit and push goes to **that same branch only**.
6. On `plan-fixes/<leaf>`, refuse a `STEP_ID` that already has an `updates.md` entry. Run only appended steps that still lack an entry.

Branch naming for create belongs to `publish-plan` / `review-plan`. See `publish-plan.md` branch stack.

---

## Inputs

| Input | Required | Description |
|---|---|---|
| `FEATURE` | yes | Human-readable feature reference |
| `PATH_TO_PLAN_MD` | no | Defaults to `wip-docs/<feature-slug>/<plan-slug>/plan.md` |
| `STEP_ID` | no | Exact `Step-###`. When omitted, loop via `next_step.py` |
| `LIST_OF_EXISTING_MD_FILES` | no | Additional repo-relative context docs |
| `SUMMARISE_FILE` | no | Optional summary file for quick context |
| `MARK_PR_READY` | no | Defaults to `true`. When the plan is complete, mark the **existing draft** PR ready |
| `DRAFT_PR` | no | PR number/URL if known |
| `CHECKPOINT_RESUME` | no | Explicit human go-ahead text for a pending checkpoint |

---

## Required plan step schema

Each target step must include: `Goal`, `Inputs/Dependencies`, `Implementation Tasks`, `Expected Outputs`, `Done Criteria`.

If any required section is missing, stop and report the missing names.

---

## Procedure

Read `references/docs/working-style.md` first. Chat is caveman. Code comments and `updates.md` stay normal prose.

0. **Lock branch** — confirm `git branch --show-current` equals the draft PR `headRefName` and is `plan/<leaf>`, `plan-iteration-N/<leaf>`, or `plan-fixes/…`. Re-check `gh pr view` so the PR is still open and draft (except when finishing → ready).

1. Resolve next action:
   ```bash
   python3 <skill>/references/scripts/next_step.py \
     --plan "${PATH_TO_PLAN_MD:-wip-docs/<feature-slug>/<plan-slug>/plan.md}" \
     --updates wip-docs/<feature-slug>/<plan-slug>/updates.md
   ```
   - If `STEP_ID` was passed, use that step once (still validate it is unfinished).
   - Output `DONE` → run [Finish path](#finish-path-plan-complete) if every step is logged; else report.
   - Output `CHECKPOINT Step-00N` → go to [Checkpoint gate](#checkpoint-gate).
   - Output `Step-00N` → execute that step (below). When looping (no `STEP_ID`), after the commit re-run `next_step.py` and continue.

2. Read the plan step; validate schema.
   - Re-read sibling plan folders under `wip-docs/<feature-slug>/` and `## Nearby work`.
   - Read this plan's `## Diagram` and the feature coordinator `## Diagram` as the change slice. Do not rewrite those fences. Execution state goes to `updates.md`.
   - If this step would change an area a sibling doc says it owns, stop and ask. Do not widen the step.

3. If `test-failure.log` exists at repo root, read it first; compiler/test errors take priority.

4. Execute only the tasks listed under that step
   - Read the code the step touches; climb the ponytail ladder inside the step
   - Do not add files, abstractions, or dependencies the step does not need
   - Never cut trust-boundary validation, data-loss handling, security, accessibility, or anything the step requires

5. Produce only outputs listed in Expected Outputs.

6. Run typed Done Criteria:
   - `test:` / `build:` — run the command from tracking `project/environment.md` when present. Record result in Evidence.
   - Where the environment cannot run them (e.g. Linux cloud on Apple projects), record `not run here — <reason>`.
   - `manual:` — leave for `verify.md`; do not invent a pass.

7. Append evidence via `summarize-work-for-updates` → `wip-docs/<feature-slug>/<plan-slug>/updates.md` (include Evidence).

8. **One commit per step** on the locked draft head (use profile commit-author override when set; never change git config):
   ```bash
   # When Agents → Commit author override is set:
   git commit --author="<Name> <email>" -m "$(cat <<'EOF'
   feat(plan): <STEP_ID> — <short step title>

   EOF
   )"
   # When unset: omit --author
   ```
   Push the same branch. Never create a differently named branch.

9. If the step has `**Checkpoint:** human`, go to [Checkpoint gate](#checkpoint-gate) after the commit.

10. If looping and no checkpoint stop, return to step 1. If single-`STEP_ID` mode, stop after reporting the next action from `next_step.py`.

---

## Checkpoint gate

1. Comment on the draft PR: which step finished, how to view the result (command from `project/environment.md` or `verify-worktree`), and that the draft stays draft until the human says go.
2. Stop. Do not start the next step.
3. Resume only when `CHECKPOINT_RESUME` or an explicit human go-ahead (PR comment or chat) names this checkpoint.
4. On resume: append a Checkpoint approval entry to `updates.md` via the summarize format (`Checkpoint Step-00N — approved` + quote), commit (author override when set), push, then continue the loop.
5. Change requests **inside** this step's scope: rework the same step, new commit, new updates entry. Requests that change later steps → orchestrator opens `plan-iteration-N` via `publish-plan` (do not edit later steps here).

---

## Finish path (plan complete)

Run only when `next_step.py` prints `DONE`. Still on the **same** draft-PR head.

1. Run `generate-verify` → `wip-docs/<feature-slug>/<plan-slug>/verify.md` (includes `update-links`)
2. Commit `verify.md` as its **own** commit (author override when set)
3. Push the same branch
4. Resolve the draft PR for this head; if `MARK_PR_READY` is true, `gh pr ready <number>` and verify `isDraft: false`
5. If no PR exists for this head → stop and ask (do not create a new branch). Missing plan drafts belong to `publish-plan`; missing `plan-fixes/` drafts belong to `review-plan`
6. Report plan complete, verify path, PR URL, and a review handoff:
   - `command`: `review-plan`
   - `pr` / `expected_head` / `plan_path`
   - Head `plan/<leaf>` or `plan-iteration-N/<leaf>` → reviewer (per profile). Head `plan-fixes/…` → human only
7. Do **not** migrate into Bindify here

---

## Commit convention

| Rule | Detail |
|---|---|
| Branch | Only the draft PR head — never a new branch |
| Granularity | Exactly **one git commit per `STEP_ID`** (+ separate verify commit; + checkpoint approval commits) |
| Author | Profile **Commit author override** when set; otherwise existing git identity |
| Config | Never run `git config` to change user.name / user.email |
| Message | `feat(plan): Step-00N — <short title from plan.md>` |

PR create is separate: this command marks an existing draft ready (`gh pr ready`). Commands that call `gh pr create` mint a GitHub App token via `github_app_token.py` (legacy `blanche_gh_token.py`).

---

## Prototype Steps

When the step is a Prototype (commonly Step-001):
- Stub only: mock datasets / static state / stub repositories
- Out of scope: backend networking, DB migrations, persistence, complex edge handling
- Goal: complete clickable end-to-end journey
- Carry `Checkpoint: human` — stop after commit for human review

Also see `prototype-mode`.

---

## Cloud / Remote Execution Guardrails

On Linux cloud agents for macOS/Apple projects:
- Do not run `xcodebuild`, `xcrun simctl`, or Simulator
- Verify types/imports/syntax statically
- If `test-failure.log` exists, resolve reported errors and remove it before completing
- Record `not run here` for build/test criteria that need macOS

---

## Rules

- Execute only the current step's tasks (except finish path / loop advancement)
- Do not modify other steps in `plan.md`
- Do not introduce scope beyond the step
- Append evidence via `summarize-work-for-updates`
- If Done Criteria involve running the app, use tracking `project/environment.md`; do not guess
- Mid-plan: leave the draft as draft. Only mark ready on finish path
- Never create any new git branch
- After `gh pr ready` on `plan/<leaf>` or `plan-iteration-N/<leaf>`, do not commit on that branch again except `test-failure.log` from `verify-worktree`

---

## Acceptance criteria

- Current branch stayed the triggering draft head for the whole run
- No branch was created by this command
- Each completed step has its own commit and was pushed
- Loop mode continues until DONE or CHECKPOINT
- Checkpoint stops with a PR comment and resumes only on explicit go-ahead naming that checkpoint
- On plan completion: `verify.md` committed, draft marked ready, review handoff reported
- Ready `plan/<leaf>` or `plan-iteration-N/<leaf>` handed to `review-plan`; ready `plan-fixes/*` to a human

---

## Related

- `[[references/commands/publish-plan.md]]`
- `[[references/commands/review-plan.md]]`
- `[[references/commands/summarize-work-for-updates.md]]`
- `[[references/commands/generate-verify.md]]`
- `[[references/scripts/next_step.py]]`
- `[[references/docs/roles-triggers-and-handoffs.md]]`
