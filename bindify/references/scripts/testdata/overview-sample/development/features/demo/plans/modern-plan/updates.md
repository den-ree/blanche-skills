# Updates: modern-plan

## [2026-03-01 10:00] Step-001: Wire shell focus

**Summary:** Added focus dots and a Why they’re connected panel under architecture.
**File Changes:**
- `bindify/references/scripts/overview.py` — focus UI
- `bindify/references/scripts/bindify_parse.py` — edge notes
**Impact & Connections:** Shell now explains `app-shell` → `auth-service`.
**Architecture:**
- `modified` [[architecture/modules/app-shell]] — panel explains shell relationships
- `touches` [[architecture/modules/auth-service]] — dependency note reused when history note missing
**Evidence:**
- `manual:` `preview.html` — verified connection panel text
- `test:` `testdata/overview-sample` — fixture asserts notes and checks

## [2026-03-01 12:00] Step-002: Web plan panels

**Summary:** Shared step panels lead with What changed or Goal, then Impact, Checks, Files, References.
**File Changes:**
- `bindify/references/scripts/overview.py` — step panels
**Architecture:**
- `modified` [[architecture/modules/app-shell]] — step disclosure buttons keep actions outside the toggle
**Evidence:**
- `manual:` keyboard open step then activate Open full step
