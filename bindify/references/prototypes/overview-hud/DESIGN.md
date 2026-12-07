# Overview HUD prototype — design notes

Review artifact only. Do not wire into `overview.py` until this look is approved.

## Locked direction
- **Theme:** light board — white/off-white surfaces, dark text, gray labels; warm amber only for selection/accents.
- **Readability rule:** dark text on light ground; Related rail is title-first with a readable type chip under it.
- **No Selected badge** — selection is border/fill only.
- **Shape:** rounded cards/panels (`12px` / `8px`), not sharp HUD rectangles.
- **Selection:** selected item gets 2px amber border + stronger fill + `Selected` pill; related items use a quieter amber tint.
- **Keep behavior:** focus spotlight + RELATED rail (no arrows); Plan → inline steps → step detail → Open full.

## Hierarchy rules (the current bug)
| Rank | What | Size / weight |
|---|---|---|
| 1 | Outcome / module **name** (e.g. Waitlist hardened, Waitlist) | largest readable text |
| 2 | Board chrome titles (ARCHITECTURE / HISTORY) | medium mono caps |
| 3 | Status values, counts, focus strip | mono data |
| 4 | Meta type labels (`module`, `system`, date, MERGED) | smallest caps — never hero |

`MODULE` must never outrank the human name beside it.

## Layout
- Left: architecture cells in layer bands; name dominant, type whisper.
- Right: RELATED rail (when focused) + active work + history list.
- Expanded history: body copy, then chips; Plan opens a missions-style step list.
- Focus: dim non-related; lit border/fill on related; impact tags stay tiny.

## Out of scope for prototype
- Real vault parsing / generator changes.
- Dot-matrix illustrations, CRT scanlines, fake charts.
