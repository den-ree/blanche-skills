# Summarize-work-for-updates.md

## Agent Role: Change Summarizer (Append-Only Log)

Summarize completed work and append one structured entry to `updates.md`, with repo-relative file references, **why it matters elsewhere**, and **how it fits the architecture**.

This command writes execution evidence, not the final user-facing story. Root history summaries later synthesize these entries.

## Command Objective

Produce a compact, scannable summary of the latest implementation work and append it to `wip-docs/<feature-slug>/<plan-slug>/updates.md`.

Required in every entry (never empty):

- **Impact & Connections** — abstract ripple effects (callers, contracts, sibling features). Not a file list. If blast radius is zero, say so in one line.
- **Architecture** — `[[wiki-links]]` to tracking `architecture/` objects, tagged `created` / `modified` / `touches`. If an object does not exist yet, link it and flag `missing — fill at log-pr` (do **not** run `scan-architecture` here).

## File Naming and Location Rules

- **Location**: `wip-docs/<feature-slug>/<plan-slug>/updates.md` while active
- Exact filename `updates.md`. No per-step files or `updates/` folder.
- Do **not** write into tracking `development/` during apply.

## Inputs

- `target_md_path` (optional): defaults to `wip-docs/<feature-slug>/<plan-slug>/updates.md`
- `step_name` (recommended): e.g. `Step-003: Add Onboarding Flow`
- `source_context_paths` (optional): e.g. `wip-docs/<feature-slug>/<plan-slug>/plan.md`
- `changed_files` (optional but preferred): repo-relative paths
- `evidence` (optional): list of `{criterion, command, result}` for typed Done Criteria (`test:` / `build:` / `manual:`). Use `not run here — <reason>` when the environment cannot run the command

## Process

1. Gather context from plan step and changed files
2. Build the entry (format below). Scope = this step only
3. Append to `wip-docs/<feature-slug>/<plan-slug>/updates.md` (create with feature overview header if missing — include Category / Feature / Plan)
4. Do not rewrite past entries
5. Do not run `update-links` or `scan-architecture` here
6. Do not rewrite `plan.md`, coordinator, history, or `architecture/_map.md` diagrams. Those refresh at plan save and at history-card write, not after each step

## Output Format

```markdown
## Updates Log — [Plan Name]

**Category:** `features` | `fixes` | `refactor` | `chore`
**Feature:** [feature name]
**Plan:** `<plan-name>`
**WIP path:** `wip-docs/<feature-slug>/<plan-slug>/`
**Created:** [ISO8601 timestamp]

### Feature Overview
- [1-2 bullets: problem and intended outcome]

---

## [<ISO8601 timestamp>] <step_name>

### Summary
- <1–3 bullets of what was implemented>

### File Changes
- `path/to/file.swift:12-34` — <what changed at a high level>
- `path/to/AnotherFile.ts:func startOnboarding()` — <what changed>

### Evidence
- `test: <criterion>` — `command` → pass | fail | not run here — <reason>
- `build: <criterion>` — `command` → pass | fail | not run here — <reason>
- `manual: <criterion>` — left for verify.md

### Impact & Connections
- <what else this can affect>
- <assumptions; breaking/migration; or "none — local change because …">

### Architecture
- `created` [[architecture/modules/<new-object>]] — <one line>
- `modified` [[architecture/modules/<object>]] — <what shifted>
- `touches` [[architecture/data/<model>]] — <how it depends on it>
- (flag missing objects: `missing — fill at log-pr`)

### Notes
- Decisions: <key decisions>
- Follow-ups: <clear next small actions>
```

Checkpoint approval entries (appended by iterate when the human approves a checkpoint):

```markdown
## [<ISO8601 timestamp>] Checkpoint Step-001 — approved

### Summary
- Human approved checkpoint for Step-001
- Quote: "<user words>"
```

## Referencing Rules

- Paths must be repo-relative
- Prefer line ranges (`:45-78`) or symbols
- Keep bullets short; no code snippets

## Acceptance Criteria

- Appends a new section to `wip-docs/<feature-slug>/<plan-slug>/updates.md` with timestamp and step name
- New files include header + feature overview with Category/Feature/Plan
- File Changes lists materially changed files with anchors
- Evidence lists typed criteria results when applicable
- Impact & Connections and Architecture are present and non-empty
- No `scan-architecture` or `update-links` run from this command
