# Verify — [Plan Name]

**Category:** `features` | `fixes` | `refactor` | `chore`  
**Feature:** [feature-name in kebab-case]  
**Plan:** [plan-name in kebab-case]  
**WIP path:** `wip-docs/<feature-slug>/<plan-slug>/verify.md`  
**Plan file:** `wip-docs/<feature-slug>/<plan-slug>/plan.md`  
**Generated:** YYYY-MM-DD  
**Status:** `pending` | `in review` | `passed` | `issues found`

---

## How to use this file

Checklist of **manual** done criteria and brief success criteria after all steps completed.
Automated `test:` / `build:` evidence is in `updates.md` (Evidence). Use the product PR diff for file-level review.

---

## How to run

_From tracking `project/environment.md` when present._

- Dev server: …
- Verification commands: …

---

## Manual checks

### [Step name]

- [ ] `manual: <criterion from plan Done Criteria>`

---

## Not run here

_Automated criteria the executor could not run (e.g. Linux cloud on an Apple project)._

- [ ] `test: …` — reason: …

---

## Overall checklist

- [ ] All steps have a corresponding `updates.md` entry
- [ ] No unresolved notes flagged in any update
- [ ] Success criteria from `brief.md` are met
- [ ] No new scope was introduced during apply

---

## Outcome

**Result:** `passed` | `issues found`

**Issues:**
_List anything that needs follow-up. Each issue should become a new entry in `fixes/` or a new plan step._

- [ ] Issue: ...  
  → Action: ...

---

## Related

- `[[plan.md]]`
- `[[updates.md]]`
- `[[brief.md]]`
- `[[coordinator.md]]`
