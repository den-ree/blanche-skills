# Overview HUD prototype — design notes

Approved and ported into `references/scripts/overview.py`. This page stays as the reference for the look; change the generator, not this file, when the overview changes.

## Locked direction
- Keep current UX/layout: focus spotlight, RELATED rail, Plan → steps → detail, rounded cards.
- Colors: original overview palette from before the HUD prototype experiments.
  - Board: `#f4f5f7` / white cards / `#e2e6ea` borders / dark text
  - Architecture selection: blue `#2563eb`
  - History selection / related: green `#059669`
  - Active work selection: amber `#c2410c`
- Soft fills + ring shadows (not neon solid cards).
- Fonts: IBM Plex Sans.
- No Selected badge.

## Hierarchy
1. Outcome / module name
2. Section titles
3. Body copy
4. Type labels (`module`, date)

## Generator notes
- Detail pages (history entry, plan, step, module, file) are not in the prototype; they use the same tokens: white sections, frame borders, pill chips.
- An empty architecture folder shows "No architecture modules recorded yet." in the left pane.
