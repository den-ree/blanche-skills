# Roles, triggers, and handoffs

Portable contract for who runs which Bindify command. The protocol is filesystem + git; hosts (desktop Claude, cloud agents, CI) supply the runner.

---

## Roles

| Role | Who | Commands | Must not |
|---|---|---|---|
| **Orchestrator** | Human + desktop Claude (default) | Plan (`draft-brief` → `generate-proposal` → `save-agent-plan` → `publish-plan`), package (`publish-bindify-pr`), optional `review-plan` | Implement after `publish-plan` unless the human explicitly asks for local execute |
| **Executor** | Optional remote agent, or the same desktop session when the human asks | `iterate-planning-mode` (+ `summarize-work-for-updates`, finish → `generate-verify` + `gh pr ready`) | Create branches; edit existing plan steps; run `review-plan` |
| **Reviewer** | Orchestrator in a separate task, or another agent | `review-plan` only | Implement fixes; start a second automatic `plan-fixes/` round |
| **Packager** | Usually the orchestrator after human sign-off | `publish-bindify-pr` (includes `log-pr` + history), `generate-history-summary` when refreshing alone | Run during apply |
| **Human** | Always | Approve proposal, checkpoint go-ahead, sign `verify.md`, merge plan → feature, feature → main | — |

Command names stay planner/executor/reviewer/packager in procedure text. **Orchestrator** is the host that wears planner (+ packager) and may wear reviewer or local executor when asked.

Record defaults in tracking `project/profile.md` under **Agents** (see `configure-project`).

| Setting | Values | Meaning |
|---|---|---|
| `Executor` | `remote` \| `local` \| `off` | Who implements after publish. `local` = human may ask the orchestrator to run `iterate-planning-mode`. `off` = stop at handoff until a human starts an agent. |
| `Reviewer` | `orchestrator` \| `agent` \| `human_only` | Who runs `review-plan` after the plan PR is ready. |
| `GitHub App slug` | e.g. `my-bot` | Bot login is `<slug>[bot]`. Optional commit author override lives here too. |

---

## Handoff payload

Every handoff (chat reply, PR comment, or automation input) should name:

| Field | Example |
|---|---|
| `command` | `iterate-planning-mode` or `review-plan` |
| `repository` | `owner/repo` |
| `pr` | number or URL |
| `expected_head` | `plan/<leaf>`, `plan-iteration-N/<leaf>`, or `plan-fixes/…` |
| `plan_path` | `wip-docs/<feature>/<plan>/plan.md` |
| `checkpoint` (resume only) | `Step-00N` + approval quote |

One runner per handoff. Before acting, re-read PR state (`isDraft`, `state`, `headRefName`) and stop if it no longer matches.

---

## Trigger examples (documentation only)

Bindify does not ship workflows. Wire these signals in your host:

| Signal | Expected command | Notes |
|---|---|---|
| Draft PR opened / reopened | `iterate-planning-mode` | Head must be `plan/*`, `plan-iteration-*`, or `plan-fixes/*` |
| PR marked ready for review | `review-plan` | Only for `plan/<leaf>` or `plan-iteration-N/<leaf>`. Ready `plan-fixes/*` → **human only** |
| Authorized PR comment (e.g. `/bindify execute`, `/bindify review`, checkpoint approval) | Matching command | Comment author must be allowed by your project convention |
| Manual chat | Same commands | Human pastes PR URL / head; desktop Claude runs the role they asked for |

Checkpoint resume: executor stops after a human checkpoint; resume only when `CHECKPOINT_RESUME` or an explicit go-ahead names that checkpoint.

---

## Desktop orchestrator path

1. Plan and `publish-plan` → report draft PR URL and handoff; **do not poll** and **do not implement**.
2. If `Executor: local` (or human overrides): human asks to execute → same session runs `iterate-planning-mode` with the draft PR lock.
3. If remote executor: automation or human starts that agent with the handoff payload.
4. When the plan PR is ready: orchestrator runs `review-plan`, or a separate reviewer agent does.
5. Human signs `verify.md` → orchestrator runs `publish-bindify-pr`: tracking PR (migrate + logs + history) first, then the same product PR drops that plan's `wip-docs/` and bumps the gitlink. Do not wait for tracking merge.

---

## Related

- `[[workflow.md]]` — branch stack visuals
- `[[github-app.md]]` — agent PR authorship
- `[[../commands/publish-plan.md]]`
- `[[../commands/iterate-planning-mode.md]]`
- `[[../commands/review-plan.md]]`
