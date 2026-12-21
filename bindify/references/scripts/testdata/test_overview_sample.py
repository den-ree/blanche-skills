#!/usr/bin/env python3
"""Assert overview sample vault parses connection notes and plan details."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bindify_parse import scan_bindify  # noqa: E402
from overview import render_html  # noqa: E402


def edge_note(edges, source, target, relation=None):
    for edge in edges:
        if edge["source"] != source or edge["target"] != target:
            continue
        if relation and edge["relation"] != relation:
            continue
        return edge.get("note", "")
    raise AssertionError(f"missing edge {source} -> {target} ({relation})")


def main() -> None:
    data = scan_bindify(Path(__file__).resolve().parent / "overview-sample")
    edges = data["architecture"]["edges"]

    assert edge_note(edges, "modules/app-shell", "modules/auth-service", "depends-on") == (
        "needs session state for gated routes"
    )
    assert edge_note(edges, "modules/app-shell", "modules/content-api", "depends-on") == ""
    assert edge_note(edges, "modules/auth-service", "modules/app-shell", "used-by") == (
        "shell gates on session"
    )

    modern = data["history_entries"]["shell-focus"]
    by_ref = {item["ref_id"]: item for item in modern["arch_impacts"]}
    assert by_ref["arch/modules/app-shell"]["note"] == "panel explains shell relationships"
    assert by_ref["arch/modules/auth-service"]["note"] == (
        "explicit history note wins over plan steps"
    )

    legacy = data["history_entries"]["sparse-content"]
    assert legacy["arch_impacts"][0]["note"] == "clarified feed payload contract"

    modern_plan = data["views"]["plans"]["modern-plan"]
    assert modern_plan["steps"][0]["goal"].startswith("Surface matched dots")
    assert modern_plan["steps"][0]["done_criteria"][0]["status"] == "planned"
    assert modern_plan["steps"][0]["logged"] is True
    assert modern_plan["steps"][1]["logged"] is True

    step = data["views"]["steps"]["modern-plan/001"]
    assert step["evidence"]
    assert all(item["status"] == "recorded" for item in step["evidence"])
    assert step["done_criteria"][0]["status"] == "planned"

    legacy_steps = data["views"]["plans"]["legacy-plan"]["steps"]
    assert legacy_steps[0]["id"] == "001"
    assert legacy_steps[1]["logged"] is False
    planned_only = data["views"]["steps"]["legacy-plan/002"]
    assert planned_only["done_criteria"] == []
    assert planned_only.get("goal", "").startswith("Planned checks stay planned")

    assert any(item["name"] == "active-only" for item in data["active_work"])
    active_step = data["views"]["steps"]["active-only/001"]
    assert active_step["architecture_links"][0]["note"].startswith("active plan seeds")

    modern_pr = data["history_entries"]["shell-focus"].get("pr_ref_id")
    assert modern_pr, "expected recorded PR on shell-focus"
    assert data["refs"][modern_pr]["external"] is True
    assert "docs-cleanup" in data["history_entries"]
    assert not data["history_entries"]["docs-cleanup"].get("arch_impacts")
    assert "flowchart" not in " ".join(modern["body"])
    assert "flowchart" not in " ".join(data["history_entries"]["docs-cleanup"]["body"])

    html = render_html(data)
    assert "focus-dot" not in html
    assert "impact-tag" not in html
    assert "related-rail" not in html
    assert "Why they’re connected" not in html
    assert "map-surface" in html
    assert "focus-diagram" in html
    assert "function renderArchitectureMap" in html
    assert "function renderFocusDiagram" in html

    print("overview sample assertions passed")
    print(f"  nodes={len(data['architecture']['nodes'])} edges={len(edges)}")
    print(f"  timeline={len(data['timeline'])} active={len(data['active_work'])}")


if __name__ == "__main__":
    main()
