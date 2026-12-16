# Command: abandon-plan

Close an active plan the human no longer wants. Leaves git branches in place. Writes nothing to tracking `development/`.

Run **only** when the human explicitly asks to abandon, cancel, or drop this plan.

---

## When to use

- Human says abandon / cancel / drop this plan
- Work will not continue; history should leave In progress

Do **not** use for a normal merge or for packaging a finished plan.

---

## Inputs

| Input | Required | Description |
|---|---|---|
| `REASON` | yes | One-line reason from the human |
| `FEATURE_NAME` | no | Infer from `wip-docs/` headers when omitted |
| `PLAN_NAME` | no | Infer from `wip-docs/` headers when omitted |
| `KEEP_WIP` | no | Defaults to `true`. When `false`, delete `wip-docs/<feature-slug>/<plan-slug>/` after the history card is updated (only with explicit human approval). Delete the feature folder only when no plan folders remain |

---

## Procedure

1. Confirm the human asked to abandon this plan. If unclear, stop and ask.
2. Resolve Feature / Plan from inputs or `wip-docs/` headers.
3. Find open PRs whose head matches this plan leaf (`plan/<leaf>`, `plan-iteration-N/<leaf>`, `plan-fixes/…` for that leaf):
   ```bash
   gh pr list --state open --json number,url,headRefName,isDraft
   ```
4. Close each matching PR as `<slug>[bot]` with a comment naming `REASON`. Mint token via `github_app_token.py` (legacy `blanche_gh_token.py`). Do **not** delete remote or local branches.
5. Refresh the history card with `generate-history-summary` in `MODE=abandoned`, same slug, body = one-line reason. Status `abandoned`.
6. Rebuild `history/index.md` (Abandoned section) and overview via the history-summary path.
7. If `KEEP_WIP=false` and the human confirmed: delete `wip-docs/<feature-slug>/<plan-slug>/`. Delete `wip-docs/<feature-slug>/` only when no plan folders remain. Default: leave the plan folder for the human to inspect.
8. Report closed PR URLs, history card path, and that branches remain.

---

## Guardrails

- Human instruction required — never abandon on inference
- Do not delete branches
- Do not write tracking `development/`
- Do not implement or revert product code
- Use the configured App token for PR close comments when creating API-authored actions that must be the bot; `gh pr close` may use human auth if needed for permissions, but prefer App token when available

---

## Acceptance criteria

- Matching open plan PRs are closed with the reason
- History card status is `abandoned` and index lists it under Abandoned
- Branches still exist
- Tracking `development/` unchanged
