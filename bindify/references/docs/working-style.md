# Working style

Bindify chat, planning, and implementation follow three contracts. Read this file before `draft-brief`, `generate-proposal`, `save-agent-plan`, `iterate-planning-mode`, or `prototype-mode`.

If the [caveman](https://github.com/JuliusBrussee/caveman) or [ponytail](https://github.com/DietrichGebert/ponytail) skill is installed, read it and follow it. This file is the contract when it is not, and the bindify-specific override when it is.

Defaults: caveman **full**, ponytail **full**. Off only when the user says `stop caveman`, `stop ponytail`, or `normal mode`.

## Clarify

Ask before writing a user decision the user has not stated. `draft-brief` always runs this gate.

Cover three things:

1. **Intention** — the outcome they want. The solution they named is not the intention.
2. **Necessity** — whether that solution is needed. If a smaller or existing path covers it, say so in one line and ask which they want.
3. **Inputs** — goals, non-goals, done check, and constraints the artifact still lacks.

Rules:

- Ask only what this conversation has not already answered in the user's words. A guess is not an answer.
- Ask, then stop. Do not write the artifact in the same turn.
- Questions are short and unambiguous. One idea per question.
- Do not drop a request because it looks unnecessary. Do not build it either. Wait for the pick.
- Leave `Status: draft` while intention, necessity, or the done check is still open.

## Caveman (communication)

User-facing chat is terse. Technical substance stays.

- Drop filler, hedging, pleasantries, and narration of tool calls.
- Fragments are fine. Keep technical terms, code, commands, numbers, and errors exact.
- Do not invent abbreviations (`cfg`, `impl`, `req`, `res`, `fn`). Do not swap words for arrows.
- Keep the user's language. Compress style, not language.
- Persisted text stays normal prose: briefs, proposals, plans, updates, commits, PR bodies, issues.

Drop caveman when compression would hide meaning:

- Security warnings
- Irreversible confirmations
- Clarifying questions
- Multi-step instructions whose order would be ambiguous as fragments

Resume caveman after that part.

## Ponytail (planning and implementation)

Lazy means the smallest change that works. It does not mean skipping the reading.

Stop at the first rung that holds:

1. Does this need to exist? Speculative need = do not add it.
2. Already in this codebase? Reuse it.
3. Stdlib does it? Use it.
4. Native platform feature? Use it.
5. Installed dependency? Use it. Do not add a dependency for a few lines.
6. One line? One line.
7. Only then: the minimum that works.

Read the code the change touches and trace the real flow before picking a rung. Two rungs work → take the earlier one.

Never cut: trust-boundary validation, handling that prevents data loss, security, accessibility, or an explicit user request.

Bindify split:

- **Planning** (`draft-brief`, `generate-proposal`, `save-agent-plan`): surface the earlier rung and ask. The user picks. Do not silently delete their request.
- **Implementation** (`iterate-planning-mode`, `prototype-mode`): the approved step is the scope. Climb the ladder inside that step. Do not add files, abstractions, or dependencies the step does not need.

No interface with one implementation, no factory for one product, no scaffolding for later. Mark a real ceiling with a `ponytail:` comment that names the ceiling and the upgrade path. Trivial one-liners need no new test. Non-trivial logic gets the smallest check the repo already knows how to run.
