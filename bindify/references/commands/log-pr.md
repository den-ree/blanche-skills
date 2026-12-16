# Command: log-pr

Read a pull request — the unit of change — and write an architecture-aware log: what the PR did, what it
affects elsewhere, which architecture objects it moves, and how well it aligns with the project's standards and
patterns. This happens alongside the root history layer, where `generate-history-summary` produces the concise
human/UI digest and `log-pr` records the detailed PR-alignment evidence.

**Normal packaging:** invoke from `publish-bindify-pr` **after** the plan is copied onto the tracking branch and
**before** the tracking PR opens. In that path, `log-pr` only prepares tracking artifacts — it does not open the
tracking PR, bump the product gitlink, or delete `wip-docs/`.

`log-pr` does not change product source code. It reads a PR that already exists and produces bindify artifacts.

When `wip-docs/` is present and packaging has not migrated yet, treat WIP as the **primary step-artifact source**.
When packaging already migrated the plan, prefer the durable `development/...` copies on the tracking branch.

Standalone use (without packaging) is allowed for alignment investigation; still do not delete `wip-docs/` or open
the Bindify tracking PR from this command — hand off to `publish-bindify-pr`.

---

## Inputs

| Input | Required | Description |
|---|---|---|
| `PR` | yes | PR number or URL |
| `BASE` | no | Base branch for diff fallback (default: repo default branch) |
| `STEPS_FILE` | no | Repo-relative path to the iterate-mode steps file attached to / referenced by the PR |
| `CATEGORY` | no | `features` \| `fixes` \| `refactor` \| `chore` — prefer plan headers, else infer from PR |
| `FEATURE_NAME` | no | Prefer plan headers, else infer from branch/labels/linked plan |
| `PLAN_NAME` | no | Prefer plan headers, else infer |
| `MIGRATED_PLAN_PATH` | no | When packaging already copied the plan: tracking-relative `development/<category>/<feature>/plans/<plan>/` |

---

## Ingestion — use the richest source available, fall back in order

1. **Migrated plan folder** when `MIGRATED_PLAN_PATH` is set or packaging already copied into tracking `development/...`.
2. **`wip-docs/<feature-slug>/<plan-slug>/` (preferred when still present and not yet migrated).** Read that plan's `plan.md`, `updates.md`, `brief.md`, `verify.md`, and `wip-docs/<feature-slug>/coordinator.md`. Read sibling plan folders only as nearby context.
3. **gh CLI / GitHub API.** Pull PR metadata, file set, and diff:
   ```bash
   gh pr view <PR> --json title,body,author,commits,files,baseRefName,headRefName,labels,url
   gh pr diff <PR>
   ```
4. **iterate-mode steps file.** If `STEPS_FILE` is given, read it as an additional record of intended steps.
5. **git diff vs base (offline fallback).** If gh is unavailable:
   ```bash
   git diff <BASE>...<head-branch> --stat
   git diff <BASE>...<head-branch>
   ```

Prefer migrated or WIP for plan evidence, gh for metadata + alignment. State in the log which sources were used.

---

## Procedure

1. **Resolve placement.** Determine `CATEGORY` / `FEATURE_NAME` / `PLAN_NAME` from the plan folder headers first,
   then PR labels, branch name, or a linked plan.
2. **Migration ownership.**
   - When called from `publish-bindify-pr` after section migrate: **do not** re-copy plan artifacts; use the migrated tree.
   - When called standalone and `wip-docs/` still exists: you may perform the same **copy / coordinator merge / metadata rewrite / update-links** steps as `publish-bindify-pr` migrate — but **leave product `wip-docs/` in place** and do not bump the gitlink. Prefer finishing packaging via `publish-bindify-pr`.
3. **Rewrite history card plan/updates links after migration** (same slug; never a second card).
   - Update properties `plan` and `updates` from any `wip-docs/` targets to durable `development/<category>/<feature>/plans/<plan>/`.
   - Keep body aliases synchronized (`update-links` history-card rules).
4. **Read the architecture skeleton.** Load `architecture/_map.md` from `.bindify/` or `bindify/` and the objects
   the diff plausibly touches.
5. **Summarize the change** in the impact-aware `updates.md` format from `summarize-work-for-updates`:
   - Prefer appending the PR alignment entry to the **migrated** plan `updates.md` when present.
   - Else append to `wip-docs/<feature-slug>/<plan-slug>/updates.md` when still active.
   - If the PR is a standalone fix with no plan, route to `development/fixes/<feature>/hotfixes.md` instead.
   - Include Summary, File Changes, Evidence (when present), **Impact & Connections**, **Architecture**, Alignment.
6. **Write the Alignment assessment** (see format below).
7. **Update the architecture graph.** Invoke `scan-architecture` in `fill` mode with this PR's changes as
   `SOURCE_REFS`.
8. **Refresh links.** Run `update-links` for the affected plan folder and for tracking `history/` when a card was rewritten.
9. **Refresh root history status.** Run or refresh `generate-history-summary` in `pr-open` mode (same slug) so the
   card synthesizes the outcome, fills architecture link roles, and the index lists it under **In review**.
   Do **not** set `merged` here — that waits until the plan PR merges into its base.
10. **Hand off.**
    - From `publish-bindify-pr`: return log path, architecture objects, history card path — caller opens the tracking PR next.
    - Standalone: report the same and tell the human to run `publish-bindify-pr` to open the tracking PR and finish product WIP cleanup / gitlink bump.

---

## Alignment assessment format

Append this block inside the PR's `updates.md` entry, after **Architecture**:

```markdown
### Alignment
- **Follows:** [[architecture/standards/<pattern>]] — how the PR conforms
- **Deviates:** [[architecture/standards/<pattern>]] — where and why it diverges (or "none")
- **New convention:** <any pattern the PR introduces that should become a `standard` object> (or "none")
- **Rating:** `aligned` | `mostly aligned` | `diverges` — one-line justification
```

Base the rating on evidence from the diff and the standard/pattern objects, not vibes. If the codebase has no
`standard`/`pattern` objects yet, note that and recommend a `scan-architecture bootstrap` first.

---

## Hard rules

- **Read-only on product code.** Never push product source or delete `wip-docs/` from this command.
- **Do not open the Bindify tracking PR** and **do not bump the product submodule pointer** from this command.
- **`updates.md` / `hotfixes.md` are append-only.** Add one PR entry; never rewrite history.
- **Ground alignment in objects**, not opinion — cite the `standard`/`pattern` object you measured against.
- **Repo-relative paths only.** No absolute paths in markdown.
- Prefer migrated `development/...` evidence during packaging; otherwise `wip-docs/` until packaging completes.
- After migration, history-card `plan` / `updates` must not still point at `wip-docs/`.
- If feature/plan placement is ambiguous, stop and ask before writing.
- Idempotent retries: if the alignment entry / history `pr-open` refresh for this PR already exists on the tracking branch, do not duplicate — report and continue.

---

## Acceptance criteria

- A single impact-aware entry is appended for the PR (or already present on retry), including non-empty Impact & Connections, Architecture,
  and Alignment sections.
- When packaging provided a migrated tree, that tree was the evidence source and product `wip-docs/` was left for `publish-bindify-pr`.
- When migration ran or was already done, the matching history card's `plan` / `updates` properties (and body aliases) point at the
  durable `development/...` notes, not `wip-docs/`.
- `scan-architecture fill` has run; objects the PR touched exist and carry a change-log line citing the PR.
- The root history card is refreshed in `pr-open` mode (or an equivalent refresh is reported).
- The log states which ingestion sources were used.
- No tracking PR was opened and no product WIP deletion / gitlink bump happened in this command.

---

## Related

- `[[references/commands/summarize-work-for-updates.md]]`
- `[[references/commands/generate-history-summary.md]]`
- `[[references/commands/scan-architecture.md]]`
- `[[references/commands/publish-bindify-pr.md]]`
- `[[references/commands/log-hotfix.md]]`
