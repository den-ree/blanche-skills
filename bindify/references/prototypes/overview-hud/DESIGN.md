# Overview HUD prototype — design notes

Review artifact only. Do not wire into `overview.py` until this look is approved.

## Locked direction
- **Theme:** white board for readability.
- **Exactly two accents:**
  - Yellow `#ffe566` / border `#d4b20a` — selected architecture + history + related tint
  - Orange `#ff5a36` — selected active work only
- Everything else stays neutral gray/white. No mint/cyan/extra neons.
- **Selection:** filled color only (no Selected badge).
- **Related rail:** title-first; type chip is neutral gray.
- **Fonts:** IBM Plex Sans only. No mono headers/chips.
- **Shape:** rounded cards (`12px`).

## Hierarchy
| Rank | What | Size |
|---|---|---|
| 1 | Outcome / module **name** | largest |
| 2 | Section titles (Architecture / History) | medium sans |
| 3 | Body copy | regular |
| 4 | Type labels (`module`, date) | smallest |

## Out of scope for prototype
- Real vault parsing / generator changes.
