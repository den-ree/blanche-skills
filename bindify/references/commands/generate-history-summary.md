# Command: generate-history-summary

Create or refresh a root-level history card that Obsidian and an agent can share: YAML properties for tags and links, a short readable body, one evolving file per outcome.

This command creates or refreshes (under the Bindify **tracking** root — `.bindify/` or `bindify/`):
- `history/entries/<date>-<slug>.md` — the history card (properties + short body)
- `history/index.md` — status-grouped discovery list rebuilt from entry properties

While a feature is still active, source evidence may still live in `wip-docs/`; after migration, read the plan under tracking `development/...`. Do not write history into `wip-docs/`.

`generate-history-summary` does not replace `updates.md`. It reads `updates.md` (or the brief, in `in-progress` mode) and turns that evidence into a concise card.

Use the skill template `references/templates/history-entry.md` for the card shape and `references/templates/history-index.md` for the index shape.

---

## When to use

- `publish-plan` has a draft PR URL and needs an `in-progress` card (handoff only; usually invoked from that command)
- A product PR is ready for review and the step work is recorded in `updates.md`
- A merged branch needs its root history card refreshed to reflect final status
- The UI / Obsidian vault needs a clean card instead of the raw step log

Typical timing:
- `in-progress` mode: right after the draft `plan/<leaf>`, `plan-iteration-N/<leaf>`, or `plan-fixes/*` PR URL exists
- `pr-open` mode: at packaging (`publish-bindify-pr` / `log-pr`) after sign-off — durable links point at migrated `development/...` when migration ran
- `merged` mode: after the **plan PR merges into its base** (`feature/*` or the previous plan/iteration branch) — not after feature → `main`, and not when the tracking log PR opens
- `abandoned` mode: after `abandon-plan` closes the plan

---

## Inputs

| Input | Required | Description |
|---|---|---|
| `MODE` | yes | `in-progress` \| `pr-open` \| `merged` \| `abandoned` |
| `PATH_TO_BRIEF_MD` | yes | Repo-relative path to `brief.md` |
| `PATH_TO_PLAN_MD` | yes for `pr-open` / `merged`; preferred for `in-progress` | Repo-relative path to `plan.md` |
| `PATH_TO_UPDATES_MD` | yes for `pr-open` / `merged`; optional for `in-progress` | Repo-relative path to `updates.md` |
| `PATH_TO_VERIFY_MD` | no | Repo-relative path to `verify.md` if available |
| `PR_REF` | no | Product PR number or URL (required in practice for `in-progress` / `pr-open`) |
| `MERGE_REF` | no | Merge commit SHA, merge PR URL, or equivalent final merge reference |
| `FEATURE_NAME` | no | Topic tag source; infer from WIP / plan headers when omitted |
| `ENTRY_SLUG` | no | Preferred history entry slug; infer from feature/plan if omitted |
| `AGENT` | no | Working agent label for in-progress chips (e.g. App slug from `project/profile.md`); omit when unknown |

---

## Placement rules

Write into the tracking root history area (`.bindify/history/` or `bindify/history/`), not inside a feature folder or `wip-docs/`:

- Index: `history/index.md`
- Full entry: `history/entries/<date>-<slug>.md`

Naming guidance for entry files:
- Use the first generation date as the prefix: `<YYYY-MM-DD>-<slug>.md`
- Keep the slug stable across `in-progress` → `pr-open` → `merged` (or → `abandoned`)
- One card per plan. Default slug is `<feature-slug>-<plan-slug>`. Do not reuse a feature-only slug for a second plan
- Never create a second entry for a `plan-iteration-*` or `plan-fixes/*` draft of that same plan — refresh the same slug and update `pr`

---

## Procedure

1. **Resolve the tracking root and existing card.**
   - Detect `.bindify/` then `bindify/`. Stop and ask if neither exists (except when invoked from `publish-plan`, which may skip the card — see that command).
   - Infer `ENTRY_SLUG` from `FEATURE_NAME` / plan name when omitted.
   - If `history/entries/*-<slug>.md` already exists, reuse that file (keep its date prefix). Do not fork a new date for status transitions.

2. **Load evidence for the mode.**
   - `in-progress`: read `PATH_TO_BRIEF_MD` (and `PATH_TO_PLAN_MD` when present). Do not require `updates.md`.
   - `pr-open` / `merged`: read `PATH_TO_UPDATES_MD` as the primary source; also read plan, brief, and `PATH_TO_VERIFY_MD` when present.
   - `abandoned`: read brief when present; body is the one-line abandon reason (from caller). Do not require updates.

3. **Determine title, tags, and link roles.**
   - Title: short outcome title (not `History Summary — …`).
   - Tags: always include `history`; add lowercase topic tags from the feature name / brief (e.g. `auth`).
   - `plan` / `updates` properties: wikilinks to the current plan and updates files.
     - While still in `wip-docs/<feature-slug>/<plan-slug>/`: `[[plan]]` / `[[updates]]` (or paths that resolve to those WIP files).
     - After migration: point at the durable `development/...` plan and updates notes.
   - Architecture link roles (`touches` / `modified` / `created`): empty lists in `in-progress`; fill from Architecture sections in `updates.md` for `pr-open` / `merged`.

4. **Write the card body.**
   - `in-progress`: two or three sentences stating the intended outcome from the brief.
   - `pr-open` / `merged`: synthesize the combined result across steps — not a flattened changelog.
   - `abandoned`: one or two sentences: abandoned, with the reason.
   - After the sentences, list architecture connections as aliased wikilinks only, matching the property lists:
     - `Touches [[session-store|Session store]].`
     - `Modified [[…|…]].` / `Created [[…|…]].` when applicable.
   - After the connection sentences, write `## Diagram` with one mermaid fence from the same `touches` / `modified` / `created` lists as the YAML properties. Empty lists still get the outcome node. Follow `references/docs/layout.md` mermaid rules. Shared object ids with `architecture/_map.md`.
   - No status block, no path rows, no Evidence section, no `## Related` dump. Step evidence stays in `updates.md`.

5. **Write or refresh properties.**
   - `type: history`
   - `status`: `in-progress` | `pr-open` | `merged` | `abandoned` matching `MODE`
   - `date`: keep the original entry date on refresh; set today only when creating
   - `pr`: URL string from `PR_REF`, or `""` when absent
   - `merge`: URL/SHA from `MERGE_REF` in `merged` mode (plan PR merge into its base); `""` otherwise
   - Keep property link lists and body aliases on the same targets

6. **Rebuild `history/index.md` from all entry properties.**
   - Ensure the file exists (under `.bindify/` or `bindify/`).
   - Scan every `history/entries/*.md` frontmatter.
   - Rebuild sections: **In progress**, **In review**, **Done**, **Abandoned**.
   - Map status → section: `in-progress` → In progress; `pr-open` → In review; `merged` → Done; `abandoned` → Abandoned.
   - Each item is one line: `[[entries/<file>|Title]] — <topic tags>` plus `· #<pr-number>` and `· <agent>` when those values exist on the card.
   - Omit empty sections, or leave them with no bullets. Never put path rows or status words in the line body.

7. **Refresh links.**
   - Run `update-links` for tracking `history/` (history-card rules: sync properties with body aliases; do not add `## Related`). Leave the mermaid fence unchanged.

8. **Refresh the architecture map diagram.**
   - Rewrite tracking `architecture/_map.md` `## Diagram` from object **Depends on** / **Used by** / **Standards & patterns** edges.
   - Overlay every history card's `touches` / `modified` / `created` lists onto object labels (`app-shell · modified`). Strongest action wins when several cards name the same object: `created`, then `modified`, then `touches`.
   - If `_map.md` is missing, skip the overlay and continue. Do not invent architecture objects here.

9. **Rebuild the overview.**
   - Run `regenerate-overview` with `OPEN` false.
   - The dashboard is written to `<tracking-root>/overview.html` from the history cards and architecture graph just written.

---

## Card format: `history/entries/<date>-<slug>.md`

```markdown
---
type: history
status: in-progress
date: YYYY-MM-DD
tags:
  - history
  - <topic>
pr: "<url or empty>"
merge: ""
plan: "[[plan]]"
updates: "[[updates]]"
touches:
  - "[[object-id]] — optional one-line why this object matters"
modified: []
created: []
---

# Short Outcome Title

Two or three sentences.

Touches [[object-id|Object Name]].

## Diagram

```mermaid
flowchart LR
  feature_plan["Short Outcome Title"]
  object_id["object-id"]
  feature_plan -->|touches| object_id
```
```

Properties are the contract for Obsidian / agents. The body is what humans read. Optional ` — note` suffixes on `touches` / `modified` / `created` rows feed the overview connection panel; without them the overview reuses matching plan-step Architecture notes when present.

---

## Index format: `history/index.md`

```markdown
# History Index

## In progress

- [[entries/<date>-<slug>|Short Outcome Title]] — `<topic>` · `#<pr>` · `<agent>`

## In review

- [[entries/<date>-<slug>|Short Outcome Title]] — `<topic>` · `#<pr>`

## Done

- [[entries/<date>-<slug>|Short Outcome Title]] — `<topic>`
```

Do not copy the card body into the index. Do not list plan/updates paths.

---

## Hard rules

- **Never replace `updates.md` with this card.** `updates.md` stays the append-only execution ledger.
- **Write root history only under tracking `history/`** (`.bindify/history/` or `bindify/history/`). Do not place these cards in feature folders or `wip-docs/`.
- **One evolving entry per outcome.** Refresh the same file for `in-progress` → `pr-open` → `merged` (or `abandoned`); do not fork duplicates for `plan-fixes/*`.
- **`in-progress` body = intent; `pr-open`/`merged` = synthesized result; `abandoned` = reason.**
- **`merged` means the plan PR merged into its base**, not feature → `main`.
- **No path dumps in the body or index.** Paths belong in properties (`plan`, `updates`, `pr`, `merge`) or stay in `updates.md`.
- **No `## Related` on history cards.** Properties + aliased body links are the graph edges.
- **The card `## Diagram` matches the YAML link lists.** Do not invent extra architecture objects.
- **Repo-relative / vault-relative targets only.** No absolute paths in markdown.

---

## Acceptance criteria

- A card exists under tracking `history/entries/` with YAML properties and a short body.
- Tracking `history/index.md` groups the card under In progress / In review / Done / Abandoned from its `status`.
- The same slug is reused across status transitions.
- `pr-open` / `merged` cards synthesize outcomes and fill architecture link roles; `in-progress` cards use brief intent and may leave those lists empty; `abandoned` cards state the reason.
- Property link lists and body aliases target the same objects.
- The card does not contain a status block, path rows, Evidence section, or `## Related` dump.
- The card has a `## Diagram` mermaid fence drawn from the same architecture link lists as YAML.
- Tracking `architecture/_map.md` `## Diagram` was regenerated from object edges plus all history-card overlays, when `_map.md` exists.
- `<tracking-root>/overview.html` was regenerated after the card and index write.

---

## Related

- `[[references/templates/history-entry.md]]`
- `[[references/templates/history-index.md]]`
- `[[references/commands/publish-plan.md]]`
- `[[references/commands/summarize-work-for-updates.md]]`
- `[[references/commands/generate-verify.md]]`
- `[[references/commands/log-pr.md]]`
- `[[references/commands/update-links.md]]`
- `[[references/commands/regenerate-overview.md]]`
- `[[references/docs/layout.md]]`
