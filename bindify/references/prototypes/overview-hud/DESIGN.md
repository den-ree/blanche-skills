# Overview HUD prototype — design notes

Review artifact only. Do not wire into `overview.py` until this look is approved.

## Locked direction
- **Keep current UX/layout:** focus spotlight, RELATED rail, Plan → steps → detail, rounded cards.
- **Colors:** restore the original overview palette from before the HUD prototype experiments.
  - Board: `#f4f5f7` / white cards / `#e2e6ea` borders / dark text
  - Architecture selection: blue `#2563eb`
  - History selection / related: green `#059669`
  - Active work selection: amber `#c2410c`
- Soft fills + ring shadows (not neon solid cards).
- **Fonts:** IBM Plex Sans for UI text.
- No Selected badge.

## Hierarchy
| Rank | What |
|---|---|
| 1 | Outcome / module name |
| 2 | Section titles |
| 3 | Body copy |
| 4 | Type labels (`module`, date) |

## Out of scope
- Generator (`overview.py`) changes until approved.
