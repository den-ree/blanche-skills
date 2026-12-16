# Bindify Agent Skill

Filesystem-based coordination for AI agents working on software — brief, propose, plan, apply, and verify through structured markdown. **Active plan work lives in `wip-docs/<feature>/<plan>/` at the project root**, so several plans of one feature can sit side by side. Durable plans migrate into a Bindify tracking repo (`.bindify/` or `bindify/`, often a submodule). Tracking `history/` is an Obsidian-friendly brain of short property-backed cards that can appear as soon as a draft plan PR opens.

Compatible with any AI coding tool that supports the [Agent Skills open format](https://agentskills.io/home).

## Who this is for

- Humans running a desktop Claude (or similar) as the **orchestrator**, with an optional remote **executor** and a flexible **reviewer** (same orchestrator or another agent).
- Teams coordinating through shared markdown + git, not a proprietary queue.
- Anyone using `wip-docs/`, Bindify tracking folders, coordinator/brief/proposal/plan/updates/verify files, or bindify commands.

## How to Use This Skill

### Option A: Using skills.sh

Install this skill with a single command:

```bash
npx skills add https://github.com/den-ree/bindify-skill --skill bindify
```

Then ask your agent to use the bindify skill, for example:

> Use the bindify skill and set up a new feature plan in this repo.

### Option B: Claude Code Plugin

#### Personal usage

1. Add the marketplace:

   ```bash
   /plugin marketplace add den-ree/bindify-skill
   ```

2. Install the skill:

   ```bash
   /plugin install bindify@bindify-skill
   ```

#### Project configuration

To provide this skill to everyone working in a repository, add `.claude/settings.json`:

```json
{
  "enabledPlugins": {
    "bindify@bindify-skill": true
  },
  "extraKnownMarketplaces": {
    "bindify-skill": {
      "source": {
        "source": "github",
        "repo": "den-ree/bindify-skill"
      }
    }
  }
}
```

### Option C: Using pi package manager

Install via [pi](https://github.com/mariozechner/pi-mono):

```bash
pi install https://github.com/den-ree/bindify-skill
```

The skill is available automatically in pi sessions.

### Option D: Manual install

1. Clone this repository.
2. Install or symlink the `bindify/` folder following your tool's skills installation docs:
   - [Codex: Where to save skills](https://developers.openai.com/codex/skills/#where-to-save-skills)
   - [Claude: Using Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview)
   - [Cursor: Enabling Skills](https://cursor.com/docs/context/skills#enabling-skills)
3. Ask your agent to use the **bindify** skill when coordinating multi-step work.

**How to verify:** Your agent should reference `bindify/SKILL.md`, load command files from `bindify/references/commands/` on demand, and follow the plan → propose → apply → verify pipeline.

## What This Skill Offers

Bindify is a filesystem protocol — no message queue, no HTTP. Agents communicate by reading and writing markdown. Active work stays in `wip-docs/<feature>/<plan>/` at the host root, so several plans of one feature can sit side by side. Completed plans migrate into the Bindify tracking repo.

### Pipeline

```
human + orchestrator dialogue
        ↓
   wip-docs/<feature>/<plan>/brief.md      ← problem, goals, constraints
        ↓
   wip-docs/<feature>/<plan>/proposal.md   ← primer + project choices; human reviews
        ↓
   wip-docs/<feature>/<plan>/plan.md       ← source of truth for execution
        ↓
   publish-plan → draft PR handoff         ← optional remote executor, or local when asked
        ↓
   wip-docs/<feature>/<plan>/updates.md    ← append-only execution log
        ↓
   gh pr ready → review-plan               ← orchestrator or separate reviewer
        ↓
   wip-docs/<feature>/<plan>/verify.md     ← human checklist
        ↓
   publish-bindify-pr     ← migrate that plan into Bindify development/...
```

`wip-docs/<feature>/coordinator.md` is the shared journal for every plan of that feature.

Roles and handoff fields: `bindify/references/docs/roles-triggers-and-handoffs.md`.

### Commands

| Command | Purpose |
|---|---|
| `coordinate-updates` | Update the feature coordinator journal |
| `save-agent-plan` | Persist a planning discussion as `plan.md` |
| `iterate-planning-mode` | Execute one step from `plan.md` |
| `summarize-work-for-updates` | Append step results to `updates.md` |
| `generate-verify` | Build a human verification checklist |
| `investigate` | Look up prior fixes in `.bindify/` before code research; seed a later brief |
| `regenerate-overview` | Rebuild the history dashboard from the tracking vault |
| `research-codebase` | Research before proposing |

### Two placements (+ WIP)

- **Global skill** — install for shared commands and templates across projects.
- **Project tracking** — `.bindify/` or `bindify/` inside each product repo (often a submodule) for history cards, architecture, and completed plans.
- **Active WIP** — `wip-docs/` at the host project root while a feature is in progress.

## Skill Structure

```
bindify/
├── SKILL.md                           # Router: path layers, command table, hard rules
└── references/
    ├── AGENTS.md                      # Drop-in AGENTS.md for bindify-managed repos
    ├── commands/                      # One file per command (see SKILL.md table)
    ├── templates/                     # brief, proposal, plan, verify, history, …
    ├── docs/                          # workflow, roles/handoffs, layout, working-style, GitHub App
    └── scripts/                       # next_step.py, github_app_token.py, overview, …
```

## License

MIT — see [LICENSE](LICENSE).
