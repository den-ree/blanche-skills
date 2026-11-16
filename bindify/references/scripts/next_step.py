#!/usr/bin/env python3
"""Print the next unfinished plan step for iterate-planning-mode.

Usage:
  python3 next_step.py --plan wip-docs/<feature-slug>/<plan-slug>/plan.md --updates wip-docs/<feature-slug>/<plan-slug>/updates.md

Output (one line):
  Step-00N
  CHECKPOINT Step-00N
  DONE
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PLAN_STEP_RE = re.compile(r"^### Step-(\d+):\s*(.+)$", re.MULTILINE)
UPDATES_STEP_RE = re.compile(
    r"^## \[[^\]]+\] Step-(\d+):\s*", re.MULTILINE
)
CHECKPOINT_APPROVED_RE = re.compile(
    r"^## \[[^\]]+\] Checkpoint Step-(\d+)\s*[—\-].*approved",
    re.MULTILINE | re.IGNORECASE,
)


def step_label(n: int) -> str:
    return f"Step-{n:03d}"


def parse_plan_steps(text: str) -> list[tuple[int, bool]]:
    steps: list[tuple[int, bool]] = []
    matches = list(PLAN_STEP_RE.finditer(text))
    for i, m in enumerate(matches):
        n = int(m.group(1))
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        block = text[start:end]
        has_cp = bool(
            re.search(
                r"^\*\*Checkpoint:\*\*\s*human\s*$",
                block,
                re.MULTILINE | re.IGNORECASE,
            )
        )
        steps.append((n, has_cp))
    return steps


def logged_nums(text: str) -> set[int]:
    return {int(m.group(1)) for m in UPDATES_STEP_RE.finditer(text)}


def approved_nums(text: str) -> set[int]:
    return {int(m.group(1)) for m in CHECKPOINT_APPROVED_RE.finditer(text)}


def next_action(plan_text: str, updates_text: str) -> str:
    steps = parse_plan_steps(plan_text)
    if not steps:
        return "DONE"
    logged = logged_nums(updates_text)
    approved = approved_nums(updates_text)
    for n, has_cp in steps:
        if n not in logged:
            return step_label(n)
        if has_cp and n not in approved:
            return f"CHECKPOINT {step_label(n)}"
    return "DONE"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--updates", required=True, type=Path)
    args = parser.parse_args()

    if not args.plan.is_file():
        print(f"next_step: plan not found: {args.plan}", file=sys.stderr)
        raise SystemExit(2)
    plan_text = args.plan.read_text(encoding="utf-8")
    updates_text = (
        args.updates.read_text(encoding="utf-8") if args.updates.is_file() else ""
    )
    print(next_action(plan_text, updates_text))


if __name__ == "__main__":
    main()
