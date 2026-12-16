# Command: publish-bindify-pr

**One packaging action** for a finished plan: open (or reuse) a Bindify **tracking** PR that carries migrated plan docs, architecture updates, and the final packaging history refresh — then update the **existing product plan PR** with WIP cleanup and the submodule pointer.

Do **not** wait for the tracking PR to merge. Do **not** open a second product PR. Package on the **plan head**, after human sign-off on `verify.md`, **before** the plan PR merges into its base.

Sibling plan folders stay. Standalone hotfix / history-only publishes still use this command when there is no WIP to migrate.

Distinct from `publish-plan`:
- `publish-plan` kickstarts the **product** branch with committed `wip-docs/` and may write tracking `history/` for an `in-progress` card. It never writes tracking `development/`.
- `publish-bindify-pr` is the packaging step: migrate → log → tracking PR → product cleanup.

---

## When to use

- Human signed off on `verify.md` for this plan
- Review round settled (clean review, or `plan-fixes` merged into the plan head)
- Ready to migrate that plan out of `wip-docs/` and record durable logs

User signals: "package", "publish bindify", "migrate wip-docs", "log this PR into bindify".

---

## Inputs

| Input | Required | Description |
|---|---|---|
| `BINDIFY_SUBMODULE_PATH` | no | Path to Bindify tracking repo; auto-detect `.bindify/` then `bindify/` if omitted |
| `SOURCE_PR` | yes | The **product** plan PR these logs describe (number or URL) |
| `CHANGED_PATHS` | no | Repo-relative bindify paths to include — default: migrated plan folder + architecture + history |
| `BASE` | no | Base branch in the bindify repo (default: `main`) |
| `BRANCH` | no | Tracking branch (default: `log/pr-<SOURCE_PR>`). Reuse if it already exists |
| `KEEP_WIP` | no | If `true`, leave the migrated plan folder in the product tree after packaging (default: remove that plan folder) |
| `SKIP_LOG_PR` | no | If `true`, skip invoking `log-pr` (only when logging already completed on this tracking branch) |

---

## Detect Bindify path

Resolve `BINDIFY_SUBMODULE_PATH` in order:

1. Explicit input if provided
2. `<host-root>/.bindify` if it is a git repo / submodule
3. `<host-root>/bindify` if it is a git repo / submodule
4. Stop and ask if neither exists or both exist with conflicting content

---

## Ordered procedure (do not reorder)

```mermaid
flowchart TD
  signOff[Human_sign_off]
  trackBranch[Create_or_reuse_tracking_branch]
  migrate[Copy_plan_into_development]
  logPr[Run_log_pr_on_tracking]
  trackPr[Open_or_reuse_tracking_PR]
  product[Update_existing_product_PR]
  signOff --> trackBranch --> migrate --> logPr --> trackPr --> product
```

### 0. Preconditions

- Confirm `SOURCE_PR` is the open product plan PR (`plan/<leaf>`, `plan-iteration-N/<leaf>`, or post-fixes tip of that leaf).
- Confirm human sign-off on `verify.md` (or explicit override).
- Resolve Category / Feature / Plan from that plan's WIP headers when present.
- If packaging already finished (no plan folder under `wip-docs/` for this leaf **and** tracking PR exists with migration + logs **and** product PR already dropped that folder + bumped gitlink), report URLs and stop — do not duplicate.

### 1. Create or reuse the tracking branch

1. In the Bindify tracking repo, fetch `BASE` (default `main`).
2. If `BRANCH` (`log/pr-<SOURCE_PR>`) exists locally or on `origin`, check it out and fast-forward when safe. Do **not** invent a second log branch for the same `SOURCE_PR` unless the human explicitly asks.
3. Otherwise create `BRANCH` from up-to-date `BASE`.
4. If the submodule has uncommitted unrelated changes, stop and ask before continuing.

### 2. Migrate `wip-docs/` into tracking (when present)

On the tracking branch only:

1. **Confirm WIP.** Resolve the plan folder for `SOURCE_PR`'s head. Read Category / Feature / Plan from `wip-docs/<feature-slug>/<plan-slug>/brief.md`, else `plan.md`, else `proposal.md`.
   - If the folder or metadata is missing or ambiguous, stop and ask.
   - If markdown files sit directly in `wip-docs/`, stop and ask.
2. **Create destination folders** inside the Bindify repo:
   - `development/<category>/<feature-name>/`
   - `development/<category>/<feature-name>/plans/<plan-name>/`
3. **Copy plan artifacts** from that plan folder:
   - `brief.md`, `proposal.md`, `plan.md` (and any `plan-v*.md`), `updates.md`, `verify.md`
4. **Merge coordinator:**
   - If Bindify already has `development/<category>/<feature-name>/coordinator.md`, prepend new session entries from `wip-docs/<feature-slug>/coordinator.md` (newest first); never delete older durable entries.
   - If missing, copy `wip-docs/<feature-slug>/coordinator.md` to that path and rewrite Related links for the nested layout.
5. **Rewrite path metadata** in migrated files so destinations reflect the Bindify layout (not `wip-docs/`).
6. **Rewrite history card links** for slug `<feature-slug>-<plan-slug>`: if `plan` / `updates` still point at `wip-docs/`, point them at the migrated `development/...` notes (`update-links` on tracking `history/`).
7. **Run `update-links`** on the destination plan folder (and feature folder for coordinator).

Do **not** delete product `wip-docs/` yet.

If `wip-docs/` is absent, skip migration and package whatever Bindify changes already exist (history, architecture, hotfixes).

### 3. Prepare logs and history (`log-pr`)

Unless `SKIP_LOG_PR=true` (retry after logging already landed on this branch):

- Run `log-pr` with `PR=<SOURCE_PR>`, reading evidence from the **migrated** plan folder when present (else remaining WIP).
- `log-pr` appends the alignment entry, runs `scan-architecture fill`, refreshes the **same** history card in `pr-open` mode, and runs `update-links`.
- `log-pr` must **not** open the tracking PR, bump the product gitlink, or delete `wip-docs/` — those steps stay here.

### 4. Publish the tracking PR (gate before product cleanup)

1. **Validate.** Confirm there are changes to publish (migrated plan, history, architecture, hotfixes). If nothing changed and a tracking PR already exists for `BRANCH`, reuse it and continue at step 5 when product cleanup is still pending.
2. **Commit** on `BRANCH` (author override from profile when set):
   `docs(bindify): log PR #<SOURCE_PR> — <feature/plan> + architecture updates`.
3. **Push** `BRANCH` to the tracking remote (`-u` on first push). The commit SHA must stay reachable for submodule checkouts (do not delete the branch while product still points at it).
4. **Open or reuse one tracking PR** as `<slug>[bot]` into `BASE`. Never use the human's `gh` login:
   ```bash
   # SCRIPT = bindify skill references/scripts/github_app_token.py
   AGENT_TOKEN="$(python3 "$SCRIPT")"
   GH_TOKEN="$AGENT_TOKEN" gh pr create --base <BASE> --head <BRANCH> \
     --title "Log: PR #<SOURCE_PR> — <feature/plan>" \
     --body "<summary + affected architecture + alignment; link to source PR; note WIP migration>"
   ```
   If a PR from `BRANCH` already exists, reuse its URL — do not open a second one.
   Verify author is `<slug>[bot]`. Secrets: `references/docs/github-app.md`.
5. Record **tracking PR URL** and **published commit SHA**.

**Hard gate:** If credentials/`gh` fail and you cannot open or confirm the tracking PR, **stop**. Leave product `wip-docs/` and the submodule pointer untouched. Report the compare URL for a manual `<slug>[bot]` PR; resume later from step 4 without re-migrating when the branch already has the artifacts.

### 5. Update the existing product plan PR

Only after step 4 succeeded (tracking PR open or reused with the packaging commit):

1. On the **product** plan head (same branch as `SOURCE_PR`), stage:
   - Submodule / nested-repo gitlink bump to the **published tracking commit SHA** from step 4 (when tracking is a submodule).
   - WIP cleanup unless `KEEP_WIP=true`:
     - Delete only `wip-docs/<feature-slug>/<plan-slug>/`.
     - When that feature folder has no plan folders left, delete `wip-docs/<feature-slug>/`, including `coordinator.md`.
     - Leave sibling plan folders in place.
2. One product commit on that plan head, then push — updates the **existing** product PR. Do not create a new product PR. Do not wait for the tracking PR to merge.
3. If this product commit/push fails after the tracking PR is open: leave tracking as-is; resume later at **step 5 only**, pointing the gitlink at the same published SHA. Do not re-run `log-pr` or open another tracking PR.

### 6. Report

Return:

- Tracking PR URL + commit SHA
- Product PR URL (same `SOURCE_PR`)
- Migrated destination path
- Whether `wip-docs/` for this plan was removed
- That packaging is complete without waiting on tracking merge; history status is `pr-open` until the **plan** PR merges into its base (`merged` is a later refresh)

---

## PR body should contain (tracking)

- Link to the source product PR.
- Migration note: source `wip-docs/` → destination `development/<category>/<feature>/plans/<plan>/`.
- The affected architecture objects (`created` / `modified` / `touches`).
- The alignment rating from `log-pr` and a one-line justification.
- Paths to the new/changed history entries plus `updates.md` or `hotfixes.md` evidence.
- Note: product WIP cleanup and gitlink bump happen on the product PR after this tracking PR opens; tracking merge is not required for that cleanup.

---

## Hard rules

- **Never commit product code into the Bindify repo** — only bindify artifacts.
- **Never push directly to the bindify `main`** — always via a `log/...` branch + PR.
- **Tracking PR before product WIP deletion / gitlink bump.** Failure before an open tracking PR must not remove product WIP.
- **One packaging action per plan.** Reuse `log/pr-<SOURCE_PR>` and its PR on retry.
- Use the configured GitHub App installation token (`github_app_token.py`; legacy `blanche_gh_token.py`) for `gh pr create`; never as the human's GitHub user.
- Do not remove the plan folder until migration + link maintenance succeeded **and** the tracking PR is open (unless `KEEP_WIP`).
- Repo-relative paths only in commit bodies and markdown.
- Do not require tracking merge before packaging is considered done.
- Preserve standalone `log-hotfix` / history-only flows: when there is no WIP, still open/reuse the tracking PR then bump gitlink if needed.

---

## Acceptance criteria

- Tracking branch `log/pr-<SOURCE_PR>` (or `BRANCH`) contains migrated plan artifacts when WIP existed, plus log-pr outputs (alignment entry, architecture fill, history `pr-open` with durable links)
- Exactly one tracking PR for that branch is open (or reused), authored by `<slug>[bot]`
- Product `SOURCE_PR` was updated with WIP cleanup (unless `KEEP_WIP`) and gitlink bump when applicable — no new product PR
- Sibling plan folders remain under `wip-docs/`
- If tracking PR could not be opened, product WIP and gitlink are unchanged
- Packaging did not wait for tracking merge
- History card stayed one file; status `pr-open` at package time (not `merged`)

---

## Related

- `[[references/commands/log-pr.md]]`
- `[[references/commands/publish-plan.md]]`
- `[[references/commands/generate-history-summary.md]]`
- `[[references/docs/roles-triggers-and-handoffs.md]]`
