# Command: publish-bindify-pr

Open a pull request against the Bindify tracking repo with the logs and architecture updates produced by
`log-pr`, **including migration of active `wip-docs/` into the durable Bindify layout**.

**When:** per plan, on the **plan head**, after the review round settles and human sign-off on `verify.md`, **before** the plan PR merges into its base (`feature/*` or previous plan branch). Deleting that plan folder and bumping the submodule are one agent product commit on that plan head. Sibling plan folders stay.

The Bindify repo is a **submodule or nested repo inside the product repo** (path `.bindify/` or `bindify/`).
This command migrates WIP artifacts, commits them on a branch in that repo, opens a PR, bumps the submodule
pointer in the product repo, and removes that plan folder from the host tree.

Distinct from `publish-plan`:
- `publish-plan` kickstarts the **product** branch with committed `wip-docs/` and may write tracking `history/` for an `in-progress` card. It never writes tracking `development/`.
- `publish-bindify-pr` is the WIP → Bindify `development/` migration/publish step for **one** plan.

---

## Inputs

| Input | Required | Description |
|---|---|---|
| `BINDIFY_SUBMODULE_PATH` | no | Path to Bindify tracking repo; auto-detect `.bindify/` then `bindify/` if omitted |
| `SOURCE_PR` | yes | The product PR these logs describe (number or URL) — used in the PR title/body |
| `CHANGED_PATHS` | no | Repo-relative bindify paths to include — default: migrated plan folder + architecture + history |
| `BASE` | no | Base branch in the bindify repo (default: `main`) |
| `BRANCH` | no | Branch name to create (default: `log/pr-<SOURCE_PR>`) |
| `KEEP_WIP` | no | If `true`, leave the migrated plan folder in place after copy (default: remove that folder after a successful migrate) |

---

## Detect Bindify path

Resolve `BINDIFY_SUBMODULE_PATH` in order:

1. Explicit input if provided
2. `<host-root>/.bindify` if it is a git repo / submodule
3. `<host-root>/bindify` if it is a git repo / submodule
4. Stop and ask if neither exists or both exist with conflicting content

---

## Procedure

### A. Migrate `wip-docs/` (when present)

1. **Confirm WIP.** Resolve the plan folder for `SOURCE_PR`'s head (`plan/<leaf>`, `plan-iteration-N/<leaf>`, or `plan-fixes/…` → that plan's leaf). Read Category / Feature / Plan from `wip-docs/<feature-slug>/<plan-slug>/brief.md`, else `plan.md`, else `proposal.md`.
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
5. **Rewrite path metadata** in migrated files so `Plan path` / migration destination reflect the Bindify layout (not `wip-docs/`).
6. **Rewrite history card links.** The card slug is `<feature-slug>-<plan-slug>`. If that card still points `plan` / `updates` at `wip-docs/`, point them at the migrated `development/...` notes and sync body aliases via `update-links` on tracking `history/`.
7. **Run `update-links`** on the destination plan folder (and feature folder for coordinator).
8. **Clean up host WIP** unless `KEEP_WIP=true`:
   - Delete only `wip-docs/<feature-slug>/<plan-slug>/`.
   - When that feature folder has no plan directories left, delete `wip-docs/<feature-slug>/`, including `coordinator.md`.
   - Leave sibling plan folders in place.
   - Stage the deletion in the **product** repo.

If `wip-docs/` is absent, skip migration and publish whatever Bindify changes already exist (history, architecture, etc.).

### B. Publish Bindify PR

1. **Validate.** Confirm Bindify path is a git repo and there are changes to publish
   (migrated plan folder, history entries, architecture objects, hotfixes). If nothing changed, stop.
2. **Branch.** In the Bindify repo, checkout `BASE`, pull, and create `BRANCH` (`log/pr-<SOURCE_PR>`).
3. **Commit.** Stage `CHANGED_PATHS` (or all bindify changes) and commit:
   `docs(bindify): log PR #<SOURCE_PR> — <feature/plan> + architecture updates`.
4. **Open PR as `<slug>[bot]`.** Push the branch, then create the PR with a GitHub App installation token (so the human can review/approve). Never use the human's `gh` login:
   ```bash
   # SCRIPT = bindify skill references/scripts/github_app_token.py
   # Legacy alias: references/scripts/blanche_gh_token.py
   AGENT_TOKEN="$(python3 "$SCRIPT")"
   GH_TOKEN="$AGENT_TOKEN" gh pr create --base <BASE> --head <BRANCH> \
     --title "Log: PR #<SOURCE_PR> — <feature/plan>" \
     --body "<summary + affected architecture objects + alignment rating; link to source PR; note WIP migration>"
   ```
   Verify `GH_TOKEN="$AGENT_TOKEN" gh pr view <number> --json author --jq .author.login` matches the App slug from `project/profile.md` (`<slug>[bot]`). App secrets: `references/docs/github-app.md` — never commit the `.pem`.
5. **Bump submodule pointer.** In the product repo, stage the updated submodule reference so the product PR (or a
   follow-up) records which bindify log commit corresponds to it. Do not force-push.
6. **Report.** Return the bindify PR URL, migrated destination path, whether `wip-docs/` was removed, and the updated submodule SHA.

---

## PR body should contain

- Link to the source product PR.
- Migration note: source `wip-docs/` → destination `development/<category>/<feature>/plans/<plan>/`.
- The affected architecture objects (`created` / `modified` / `touches`).
- The alignment rating from `log-pr` and a one-line justification.
- Paths to the new/changed history entries plus `updates.md` or `hotfixes.md` evidence.

---

## Hard rules

- **Never commit product code into the Bindify repo** — only bindify artifacts.
- **Never push directly to the bindify `main`** — always via a `log/...` branch + PR.
- Use the configured GitHub App installation token (`github_app_token.py`; legacy `blanche_gh_token.py`) for `gh pr create`; if credentials or gh are unavailable, push the branch and report the compare URL for a manual `<slug>[bot]`-authored PR.
- Never open the bindify log PR as the human's GitHub user.
- If the submodule has uncommitted unrelated changes, stop and ask before staging.
- Do not remove the plan folder until copy + link maintenance succeeded.
- Repo-relative paths only in commit bodies and markdown.

---

## Acceptance criteria

- If WIP existed: plan artifacts live under Bindify `development/<category>/<feature>/plans/<plan>/` and that plan folder is gone (unless `KEEP_WIP`). Sibling plan folders remain.
- Coordinator is present/merged at the feature level in Bindify.
- A `log/pr-<SOURCE_PR>` branch exists with the bindify artifacts.
- A PR authored by `<slug>[bot]` is open against the bindify `BASE` with body covering source PR, migration, architecture, and alignment.
- The product repo's submodule pointer is updated to the log commit when applicable.

---

## Related

- `[[references/commands/log-pr.md]]`
- `[[references/commands/publish-plan.md]]`
