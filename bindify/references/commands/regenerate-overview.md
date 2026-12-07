# Command: regenerate-overview

Build the history dashboard from the tracking vault. Architecture stays on the left, history and active work on the right. Selecting a module, history entry, or active work enters focus mode: unrelated cells dim, related cells stay lit with impact tags, and a RELATED rail lists jump targets. No relationship arrows.

---

## When to use

- After `generate-history-summary` (that command runs this)
- After manual edits to tracking `history/`, `architecture/`, or an active plan
- When the user asks to open or refresh the overview page

---

## Inputs

| Input | Required | Description |
|---|---|---|
| `BINDIFY_TRACKING_PATH` | no | Tracking root; auto-detect `.bindify/` then `bindify/` if omitted |
| `OPEN` | no | If true, open `overview.html` in the browser after write |

---

## Procedure

1. Resolve the tracking root (`.bindify/` then `bindify/`). Stop if neither exists.
2. Run the skill script, not a copy inside the tracking repo:

   ```bash
   python3 <skill>/references/scripts/overview.py --bindify-root <tracking-root> --no-open
   ```

   `<skill>` is the installed bindify skill directory (the folder that contains this command file's `../scripts/`).

3. If `OPEN` is true, open `<tracking-root>/overview.html` in the browser. Omit `--no-open` only when the user asked to view the page.
4. Report the counts the script prints: history entries, active work, refs.

---

## Output

- `<tracking-root>/overview.html` — static dashboard. Markdown under `history/`, `architecture/`, and plan docs stays the source of truth.

The page embeds no absolute paths. Paths in its data are relative to the tracking root, and "Open in editor" links resolve at view time against the page's own location. Regenerating from another checkout, worktree or machine gives the same bytes, so a diff in `overview.html` always means the tracking content changed. If you pass `--output`, the page stores where the tracking root sits relative to it. Moving the file afterwards breaks its links, so regenerate it instead.

The page reads a history card's `touches` / `modified` / `created` properties as focus targets on architecture. When all three are empty (cards written before the architecture graph existed), it uses the links from its plan's step Architecture sections instead. Active work focus comes from the current plan's step Architecture sections. Those sections must use `` `created` `` / `` `modified` `` / `` `touches` `` plus a wikilink, or focus mode has nothing to highlight.

What the script reads:

- Plans: every coordinator table under `development/*/*/coordinator.md`, plus plan folders no coordinator lists (for example `development/fixes/<area>/plans/<plan>/`). A coordinator row whose folder sits elsewhere under `development/` is found by name.
- Plan steps: `### Step-001: Title` or `### Task 1: Title` in `plan.md`. Steps logged in `updates.md` but missing from `plan.md` still appear.
- Step updates: `## [timestamp] Step-001: Title` with `### Summary` style subsections, or `## Step-001 — Title (date)` / `## Task 1 — Title (date)` with inline `**Summary:**` style fields. Later entries for the same step add to the first one.
- Intent line: `project/profile.md` `## Intent`, else its `## Overview`, else the Intent of the only feature coordinator. Expanded history/active cards open Plan steps inline; each step can expand for a short detail with an optional full step page.

---

## Hard rules

- Do not commit `overview.html` unless the tracking repo already tracks it.
- Prefer `--no-open` in agent runs unless the user asked to view the page.
- Do not look in the tracking repo for this script. It lives in the skill.

---

## Related

- `[[references/commands/generate-history-summary.md]]`
- `[[references/scripts/overview.py]]`
- `[[references/scripts/bindify_parse.py]]`
