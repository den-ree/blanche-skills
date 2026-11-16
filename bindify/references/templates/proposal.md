# Proposal — [Plan Name]

**Category:** `features` | `fixes` | `refactor` | `chore`  
**Feature:** [feature-name in kebab-case]  
**Plan:** [plan-name in kebab-case]  
**Brief:** `wip-docs/<feature-slug>/<plan-slug>/brief.md`  
**Generated:** YYYY-MM-DD  
**Status:** `proposed` | `in review` | `approved` | `rejected`  
**Budgets:** Primer ≤ 300 words (+ parameter table); Risks ≤ 3 bullets (excluding frontmatter and human review)

---

## Primer — [technology or concept]

_Teach the thing itself. No project names in this section. Or write `Primer: none — <one line>` when nothing new needs teaching._

**What it is:** 1–2 sentences, plain terms.

**How it works:**
- Part or stage 1
- Part or stage 2

| Parameter | Controls | Typical range | Low vs high |
|---|---|---|---|
| … | … | … | … |

**Fits when:** conditions where this is the standard tool.

**Breaks down when:** limits, costs, failure modes.

**Neighbours:** adjacent technique — the one property that separates it.

**Sources:**
- path or URL actually read

---

## In this project

| Primer item | Value / choice here | Where |
|---|---|---|
| … | … | `path/…` |

---

## Proposed steps

_Step-001 must be a UI / Workflow Prototype for any user-facing feature. Each **Done when** is one line, prefixed `test:`, `build:`, or `manual:`._

| Step | Type | Description | Target outputs | Done when |
|---|---|---|---|---|
| Step-001 | Prototype | Interactive UI slice (mock data, full click-through) | `path/to/Views/...` | `manual: journey clickable end to end` |
| Step-002 | Integration | Connect real services/state to prototype | `path/to/Services/...` | `test: <command from environment.md>` |
| Step-003 | Polish/Edge | Error handling, persistence, edge states | `path/to/...` | `manual: <observable check>` |

---

## Risks and unknowns

- …

---

## Human review

> _Fill this section before approving — by hand, or have the agent record an explicit chat decision (quoted). This is what the agent reads before generating `plan.md`._

**Decision:** `approved` | `rejected` | `approved with changes`

**Recorded:** YYYY-MM-DD — `"quoted user words"` (or `edited in file`)

**Changes to approach:**
_If anything from the proposal is modified, describe it here explicitly._

**Changes to steps:**
_Any steps added, removed, or reordered._

**Primer questions:**
_Ask for more teaching, or note what is still unclear._

**Notes for the agent:**
_Any additional context or constraints to carry into apply phase._

---

## Related

- `[[brief.md]]`
- `[[plan.md]]`
- `[[updates.md]]`
- `[[coordinator.md]]`
