# Command: regenerate-overview

Build the history dashboard from the tracking vault. Idle view shows Architecture and Active/History side by side, with a compact **Connections** map underneath. Selecting a module or update collapses unrelated cards and opens a focused connection diagram in that same strip. **Clear focus**, Escape, or Back restores the idle map.

---

## When to use

- After `generate-history-summary` (that command runs this)
- After manual edits to tracking `history/`, `architecture/`, or an active plan
- When the user asks to open or refresh the overview page
- When reviewing overview UX against the sample vault without overwriting a live overview

---

## Inputs

| Input | Required | Description |
|---|---|---|
| `BINDIFY_TRACKING_PATH` | no | Tracking root; auto-detect `.bindify/` then `bindify/` if omitted |
| `OPEN` | no | If true, open the generated HTML in the browser after write |
| `OUTPUT` | no | Alternate HTML path via `--output`; leave unset to write `<tracking-root>/overview.html` |

---

## Procedure

1. Resolve the tracking root (`.bindify/` then `bindify/`). Stop if neither exists.
2. Run the skill script, not a copy inside the tracking repo:

   ```bash
   python3 <skill>/references/scripts/overview.py --bindify-root <tracking-root> --no-open
   ```

   `<skill>` is the installed bindify skill directory (the folder that contains this command file's `../scripts/`).

3. To generate a clickable preview without overwriting a live overview, pass `--output`:

   ```bash
   python3 <skill>/references/scripts/overview.py \
     --bindify-root <skill>/references/scripts/testdata/overview-sample \
     --output /tmp/overview-preview.html \
     --no-open
   ```

4. If `OPEN` is true, open the written HTML in the browser. Omit `--no-open` only when the user asked to view the page.
5. Report the counts the script prints: history entries, active work, refs.

---

## Output

- `<tracking-root>/overview.html` — static dashboard (or `--output` path). Markdown under `history/`, `architecture/`, and plan docs stays the source of truth.

The page embeds no absolute paths. Paths in its data are relative to the tracking root, and "Open in editor" links resolve at view time against the page's own location. Regenerating from another checkout, worktree or machine gives the same bytes, so a diff in `overview.html` always means the tracking content changed. If you pass `--output`, the page stores where the tracking root sits relative to it. Moving the file afterwards breaks its links, so regenerate it instead.

### Board layout and focus

- Idle layout keeps **Architecture** on the left (modules grouped by layer bands) and **Active work / History** on the right (timeline order). Under both sits a full-width **Connections** map: the same layer bands, architecture nodes, and drawn depends-on / follows edges. Reciprocal used-by duplicates are omitted. Hover still previews a module’s dependencies.
- Selecting a module, history entry, or active-work card collapses unrelated modules and updates out of the way. The selected item stays, and the bottom strip swaps to a focused diagram of that item, its neighbors or impacted modules, and related history. Arrows carry plain colored action or relation text (`depends on`, `modified`, `touched`), with touched and modified in different colors. A recorded note sits on the module card in the same action color. There are no corner focus dots, impact-tag pills, Related rail, or separate “Why they’re connected” list.
- Empty connections keep the selected node and one line that no links were recorded. Deep links to `#/module/…`, `#/history/…`, and `#/active/…` open that focus. **Clear focus**, Escape, and Back reverse the motion and restore the idle map. `prefers-reduced-motion: reduce` skips the motion and swaps instantly.
- Cards that stay keep their place. The left/right panes do not rearrange into a new dashboard. Module detail, plan, and step pages stay separate routes.

### Plan → steps → detail

- Expanding a plan chip shows a completed/total count, then an ordered step list with **Logged** / **Planned** states.
- Each step uses a disclosure button; the detail panel sits outside that button so keyboard users can open the step and still reach its actions.
- Inline and full-page step panels share one layout: **What changed** (logged) or **Goal** (planned), then **Impact**, **Checks**, architecture change rows, **Files**, and **References**. Planned Done Criteria stay planned; Evidence rows are recorded separately. Missing evidence never looks like a passed check.

What the script reads:

- Plans: every coordinator table under `development/*/*/coordinator.md`, plus plan folders no coordinator lists (for example `development/fixes/<area>/plans/<plan>/`). A coordinator row whose folder sits elsewhere under `development/` is found by name.
- Plan steps: `### Step-001: Title` or `### Task 1: Title` in `plan.md`, including **Goal** and **Done Criteria**. Steps logged in `updates.md` but missing from `plan.md` still appear.
- Step updates: `## [timestamp] Step-001: Title` with `### Summary` style subsections, or `## Step-001 — Title (date)` / `## Task 1 — Title (date)` with inline `**Summary:**` style fields. Later entries for the same step add to the first one. Architecture bullets keep the ` — note` text. Evidence bullets become recorded checks.
- Architecture Depends on / Used by / Standards bullets keep the ` — why` note on each edge.
- Intent line: `project/profile.md` `## Intent`, else its `## Overview`, else the Intent of the only feature coordinator.

Sample coverage lives at `references/scripts/testdata/overview-sample/` with assertions in `references/scripts/testdata/test_overview_sample.py`.

---

## Hard rules

- Do not commit `overview.html` unless the tracking repo already tracks it.
- Prefer `--no-open` in agent runs unless the user asked to view the page.
- Do not look in the tracking repo for this script. It lives in the skill.
- Do not publish a preview generated with `--output` unless the user asked to publish.

---

## Related

- `[[references/commands/generate-history-summary.md]]`
- `[[references/scripts/overview.py]]`
- `[[references/scripts/bindify_parse.py]]`
- `[[references/scripts/testdata/overview-sample]]`
