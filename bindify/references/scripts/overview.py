#!/usr/bin/env python3
"""Generate a history-first Bindify CTO dashboard."""

from __future__ import annotations

import argparse
import json
import os
import webbrowser
from pathlib import Path
from typing import Any

from bindify_parse import scan_bindify


def render_html(data: dict[str, Any]) -> str:
    payload = json.dumps(data)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bindify Overview</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap">
<style>
:root {{
  --bg: #f4f5f7;
  --panel: #ffffff;
  --surface: #ffffff;
  --surface-2: #f8fafc;
  --frame: #e2e6ea;
  --frame-strong: #cbd2d9;
  --text: #1a1d23;
  --muted: #5c6570;
  --muted-2: #6b7280;
  --select: #059669;
  --select-soft: #ecfdf5;
  --select-ring: rgba(5,150,105,.16);
  --active: #c2410c;
  --active-soft: #fff7ed;
  --active-ring: rgba(194,65,12,.16);
  --arch: #2563eb;
  --arch-soft: #eff6ff;
  --arch-ring: rgba(37,99,235,.14);
  --merged: #166534;
  --radius: 12px;
  --radius-sm: 8px;
  --radius-xs: 6px;
  --font-ui: "IBM Plex Sans", "Segoe UI", sans-serif;
  --font-mono: "IBM Plex Mono", ui-monospace, Menlo, monospace;
}}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; min-height: 100%; background: var(--bg); color: var(--text); }}
body {{ font-family: var(--font-ui); line-height: 1.45; }}
a {{ color: var(--arch); }}

/* Shell + top bar */
.shell {{ max-width: 1280px; margin: 0 auto; padding: 1rem 1.1rem 2.5rem; }}
.topbar {{
  display: flex; justify-content: space-between; align-items: flex-end; gap: 1rem;
  margin-bottom: .85rem; padding-bottom: .65rem; border-bottom: 1px solid var(--frame);
}}
.brand-kicker {{ font-size: .72rem; letter-spacing: .02em; color: var(--muted); margin: 0 0 .25rem; }}
.brand-title {{
  margin: 0; font-size: clamp(1.5rem, 3vw, 2rem); font-weight: 700;
  letter-spacing: -0.02em; color: var(--text); line-height: 1.05;
}}
.breadcrumb {{ margin: .35rem 0 0; font-size: .8rem; color: var(--muted); }}
.breadcrumb a {{ color: var(--arch); text-decoration: none; }}
.breadcrumb a:hover {{ text-decoration: underline; }}
.top-stats {{ display: grid; gap: .28rem; font-size: .78rem; color: var(--muted); text-align: right; }}
.top-stats b {{ color: var(--text); font-weight: 600; }}
.top-actions {{ display: flex; flex-direction: column; align-items: flex-end; gap: .45rem; }}
.clear-focus {{
  display: none; appearance: none; font: inherit; font-size: .78rem; font-weight: 600;
  color: var(--arch); background: #fff; border: 1px solid #93c5fd; border-radius: 999px;
  padding: .28rem .7rem; cursor: pointer;
}}
.clear-focus.visible {{ display: inline-block; }}
.clear-focus:hover {{ background: var(--arch-soft); }}
.intent {{ margin: 0 0 .9rem; color: var(--muted); font-size: .9rem; }}
.muted {{ color: var(--muted); font-size: .85rem; }}
.pane-title {{ margin: 0 0 .7rem; font-size: .85rem; font-weight: 700; color: var(--text); }}
.stack {{ display: flex; flex-direction: column; gap: .45rem; }}

/* Floating canvas board */
.float-board {{
  position: relative; border: 1px solid var(--frame); background:
    radial-gradient(ellipse at 18% 8%, rgba(37,99,235,.05), transparent 42%),
    radial-gradient(ellipse at 82% 86%, rgba(5,150,105,.05), transparent 40%),
    var(--panel);
  border-radius: calc(var(--radius) + 2px); overflow: hidden;
}}
.float-board.is-focus {{ border-color: var(--arch); box-shadow: 0 0 0 3px var(--arch-ring); }}
.float-hint {{
  margin: 0; padding: .75rem 1rem .15rem; font-size: .78rem; color: var(--muted);
}}
.board-stage {{
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(280px, .9fr);
  grid-template-rows: auto auto;
  gap: 0; min-height: 560px;
}}
.zone {{
  position: relative; min-width: 0; padding: .75rem .9rem 1rem;
  display: flex; flex-direction: column; gap: .55rem;
}}
.zone-arch {{
  grid-column: 1; grid-row: 1; border-right: 1px solid var(--frame);
}}
.zone-work {{ grid-column: 2; grid-row: 1; }}
.zone-graph {{
  grid-column: 1 / -1; grid-row: 2;
  border-top: 1px solid var(--frame);
  background: linear-gradient(180deg, rgba(255,255,255,.35), transparent 48px);
}}
.zone-label {{
  margin: 0; font-size: .8rem; font-weight: 700; color: var(--text);
}}
.zone-surface {{
  position: relative; flex: 1; min-height: 0; display: flex; flex-direction: column; gap: .65rem;
}}
.graph-surface {{ gap: .85rem; }}
.graph-group {{ display: flex; flex-direction: column; gap: .4rem; }}
.graph-group-label {{
  margin: 0; font-size: .72rem; color: var(--muted); font-weight: 650;
}}
.graph-rows {{ display: flex; flex-direction: column; gap: .45rem; }}
.graph-row {{
  display: grid; grid-template-columns: minmax(120px, 180px) minmax(88px, 120px) minmax(120px, 180px) minmax(0, 1fr);
  gap: .45rem .55rem; align-items: center;
  padding: .45rem .55rem; background: #fff; border: 1px solid var(--frame);
  border-radius: var(--radius-xs);
}}
.graph-row .uml-box {{ width: 100%; }}
.graph-row .uml-edge {{ min-width: 0; width: 100%; }}
.graph-note {{
  margin: 0; font-size: .78rem; color: var(--muted); line-height: 1.35;
}}
.graph-note.is-missing {{ font-style: italic; color: var(--muted-2); }}
@media (max-width: 900px) {{
  .graph-row {{
    grid-template-columns: 1fr; gap: .3rem;
  }}
  .graph-row .uml-edge {{ justify-content: flex-start; }}
}}
.layer-band {{
  display: flex; flex-direction: column; gap: .4rem;
  padding-top: .45rem; border-top: 1px solid var(--frame);
}}
.zone-surface > .layer-band:first-child {{ padding-top: 0; border-top: none; }}
.layer-band .layer-label {{ margin: 0; font-size: .72rem; color: var(--muted); }}
.layer-nodes {{
  display: flex; flex-wrap: wrap; gap: .55rem .6rem; align-items: flex-start;
}}
.work-band {{
  display: flex; flex-direction: column; gap: .45rem;
}}
.work-band + .work-band {{
  margin-top: .2rem; padding-top: .65rem; border-top: 1px solid var(--frame);
}}
.work-band .band-label {{
  margin: 0; font-size: .72rem; color: var(--muted);
}}
.work-stack {{
  display: flex; flex-direction: column; gap: .45rem;
}}
.float-board:not(.is-focus) .zone-arch .float-card {{
  position: relative; width: min(190px, 100%); left: auto; top: auto;
}}
.float-board:not(.is-focus) .zone-work .float-card {{
  position: relative; width: 100%; left: auto; top: auto;
}}
.float-card {{
  z-index: 1;
  transition: box-shadow .2s ease, border-color .15s ease, background .15s ease, opacity .28s ease, transform .35s cubic-bezier(.2,.8,.2,1);
  will-change: transform, opacity;
}}
.float-card.is-animating {{ z-index: 8; pointer-events: none; }}
.float-card.is-hidden {{
  opacity: 0; pointer-events: none; visibility: hidden;
}}
.float-card.is-selected {{ z-index: 4; }}
.float-card.is-related {{ z-index: 3; }}

/* Focus keeps the same stage: zones become dashboard regions in place */
.float-board.is-focus .board-stage {{
  grid-template-columns: minmax(0, 1.15fr) minmax(280px, .9fr);
  grid-template-rows: auto 1fr auto; gap: .75rem; padding: .85rem .9rem 1rem;
}}
.float-board.is-focus .zone {{
  padding: 0; border: 1px solid var(--frame); background: rgba(255,255,255,.72);
  border-radius: var(--radius);
}}
.float-board.is-focus .zone-arch {{
  grid-column: 1; grid-row: 2; border-right: 1px solid var(--frame);
  padding: .7rem .75rem .8rem;
}}
.float-board.is-focus .zone-work {{
  grid-column: 2; grid-row: 2 / span 2; padding: .7rem .75rem .8rem;
}}
.float-board.is-focus .zone-hero {{
  display: flex; grid-column: 1 / -1; grid-row: 1; padding: .7rem .75rem .8rem;
}}
.float-board.is-focus .zone-prs {{
  display: flex; grid-column: 1; grid-row: 3; padding: .7rem .75rem .8rem;
}}
.zone-hero, .zone-prs {{ display: none; }}
.float-board.is-focus .zone-graph {{ display: none; }}
.float-board.is-focus .zone-surface {{
  position: static; min-height: 0 !important; height: auto; display: flex; flex-direction: column; gap: .45rem;
}}
.float-board.is-focus .zone-arch,
.float-board.is-focus .zone-work {{
  align-self: start;
}}
.float-board.is-focus .float-card {{
  position: relative !important; left: auto !important; top: auto !important;
  width: auto !important; max-width: none; height: auto !important;
}}
.float-board.is-focus .float-card.is-animating {{
  /* keep transform during FLIP; cleared when the transition ends */
}}
.float-board.is-focus .float-card:not(.is-animating) {{
  transform: none;
}}
.float-board.is-focus .zone-hero .dash-slot-body,
.float-board.is-focus .zone-arch .zone-surface,
.float-board.is-focus .zone-work .zone-surface,
.float-board.is-focus .zone-prs .dash-slot-body {{
  min-height: 0;
}}
.float-board.is-focus .zone-label.is-idle-only {{ display: none; }}
.float-board:not(.is-focus) .zone-label.is-focus-only {{ display: none; }}
.dash-slot-body {{ display: flex; flex-direction: column; gap: .45rem; min-height: 0; flex: 1; }}
.dash-slot-body > .float-card {{ width: 100%; }}
.dash-extras {{ display: flex; flex-direction: column; gap: .45rem; margin-top: .35rem; }}
.dash-empty {{ margin: 0; font-size: .8rem; color: var(--muted); font-style: italic; }}
.connection-note-row {{
  margin: 0; padding: .45rem .55rem; background: #fff; border: 1px solid var(--frame);
  border-radius: var(--radius-xs); font-size: .8rem; color: var(--muted);
}}
.connection-note-row strong {{ color: var(--text); font-weight: 650; }}
.connection-note-row.is-missing {{ font-style: italic; }}
.pr-list {{ display: flex; flex-direction: column; gap: .35rem; }}
.pr-item {{
  display: flex; flex-wrap: wrap; gap: .35rem .55rem; align-items: center;
  padding: .45rem .55rem; background: #fff; border: 1px solid var(--frame);
  border-radius: var(--radius-xs);
}}

/* Cards on canvas */
.arch-card {{
  appearance: none; font: inherit; color: inherit; text-align: left; cursor: pointer;
  display: block; width: 100%; padding: .55rem .6rem .5rem;
  background: var(--surface); border: 1px solid var(--frame); border-radius: var(--radius-sm);
  box-shadow: 0 8px 20px rgba(26,29,35,.04);
}}
.arch-card:hover {{ border-color: var(--frame-strong); background: var(--surface-2); }}
.arch-card .name {{ display: block; font-size: .95rem; font-weight: 650; color: var(--text); line-height: 1.25; }}
.arch-card .kind {{ display: block; margin-top: .22rem; font-size: .68rem; font-weight: 500; color: var(--muted-2); }}
.arch-card.system {{ border-color: var(--frame-strong); }}
.arch-card.link, .arch-card.modified, .arch-card.created, .arch-card.touches {{
  border-color: var(--arch); background: var(--arch-soft); box-shadow: 0 0 0 3px var(--arch-ring);
}}
.arch-card.selected, .arch-card.hot {{
  border: 2px solid var(--arch); background: var(--arch-soft);
  box-shadow: 0 0 0 3px var(--arch-ring); padding: calc(.55rem - 1px) calc(.6rem - 1px) calc(.5rem - 1px);
}}
.float-card.is-hidden {{ /* keep rule above */ }}
.arch-card, .history-card, .active-card {{ position: relative; }}
.focus-dot {{
  position: absolute; top: .45rem; right: .45rem; width: .55rem; height: .55rem;
  pointer-events: none; box-sizing: border-box;
}}
.focus-dot.shape-circle {{ border-radius: 999px; }}
.focus-dot.shape-square {{ border-radius: 2px; }}
.focus-dot.shape-diamond {{
  width: .5rem; height: .5rem; border-radius: 1px;
  transform: rotate(45deg); transform-origin: center;
}}
.focus-dot.is-filled {{ background: currentColor; border: 1.5px solid currentColor; }}
.focus-dot.is-outline {{ background: transparent; border: 1.5px solid currentColor; }}
.focus-dot.tone-arch {{ color: var(--arch); }}
.focus-dot.tone-history {{ color: var(--select); }}
.focus-dot.tone-active {{ color: var(--active); }}
.history-card .focus-dot, .active-card .focus-dot {{ top: .55rem; right: .55rem; }}
.impact-tag {{
  display: inline-block; margin-top: .28rem; font-size: .68rem; color: var(--arch);
  background: #fff; border: 1px solid #bfdbfe; border-radius: 999px; padding: .12rem .4rem;
}}

/* History + active cards */
.history-card, .active-card {{
  border: 1px solid var(--frame); padding: .7rem .75rem .6rem; background: var(--surface);
  cursor: pointer; border-radius: var(--radius); text-align: left; width: 100%;
  box-shadow: 0 10px 24px rgba(26,29,35,.05);
}}
.history-card:hover, .active-card:hover {{ border-color: var(--frame-strong); background: var(--surface-2); }}
.history-card.linked {{ border-color: var(--select); background: var(--select-soft); box-shadow: 0 0 0 3px var(--select-ring); }}
.history-card.selected, .active-card.selected {{ border-width: 2px; padding: calc(.7rem - 1px) calc(.75rem - 1px) calc(.6rem - 1px); }}
.history-card.selected {{ border-color: var(--select); background: var(--select-soft); box-shadow: 0 0 0 3px var(--select-ring); }}
.active-card.selected {{ border-color: var(--active); background: var(--active-soft); box-shadow: 0 0 0 3px var(--active-ring); }}
.history-card.selected .badge, .active-card.selected .badge {{ border-color: var(--frame); background: #fff; color: var(--muted); }}
.history-card.selected .ref-chip, .history-card.selected .plan-toggle,
.active-card.selected .ref-chip, .active-card.selected .plan-toggle {{ background: #fff; border-color: var(--frame); color: var(--text); }}
.history-card.selected .plan-toggle.open {{ background: var(--select); color: #fff; border-color: var(--select); }}
.active-card.selected .plan-toggle.open {{ background: var(--active); color: #fff; border-color: var(--active); }}
.card-meta {{ display: flex; gap: .45rem; align-items: center; flex-wrap: wrap; margin-bottom: .2rem; }}
.history-card .kind {{ font-size: .72rem; color: var(--muted); }}
.history-card h3, .active-title {{ margin: 0; font-size: 1.02rem; font-weight: 650; color: var(--text); line-height: 1.3; }}
.history-card p, .active-note {{ margin: .45rem 0 .2rem; font-size: .88rem; color: var(--muted); }}
.active-head {{ display: flex; justify-content: space-between; align-items: flex-start; gap: .75rem; }}
.badge {{
  display: inline-block; font-size: .68rem; padding: .12rem .4rem; border: 1px solid var(--frame);
  color: var(--muted); background: var(--surface-2); border-radius: 999px; white-space: nowrap;
}}
.badge-merged, .badge-done {{ color: var(--merged); border-color: #86efac; background: #dcfce7; }}
.badge-in-progress {{ color: #c2410c; border-color: #fdba74; background: #ffedd5; }}
.badge-pr-open {{ color: #1d4ed8; border-color: #93c5fd; background: #dbeafe; }}
.badge-proposed {{ color: #a16207; border-color: #fde68a; background: #fef9c3; }}

/* Chips */
.chip-row {{ margin-top: .4rem; display: flex; flex-wrap: wrap; gap: .3rem; }}
.ref-chip, .plan-toggle {{
  appearance: none; display: inline-block; font-family: var(--font-ui); font-size: .78rem;
  color: var(--text); background: var(--surface-2); border: 1px solid var(--frame);
  padding: .28rem .55rem; cursor: pointer; text-decoration: none; border-radius: 999px;
}}
.ref-chip:hover, .plan-toggle:hover {{ border-color: var(--frame-strong); background: #eef1f5; }}
.plan-toggle.open {{ background: var(--arch-soft); color: var(--arch); border-color: #93c5fd; }}
.inline-ref {{ display: inline-flex; vertical-align: middle; margin: .1rem .15rem; }}

/* Inline plan steps */
.plan-steps {{
  margin-top: .5rem; border: 1px solid var(--frame); padding: .55rem .55rem .45rem;
  background: var(--surface-2); border-radius: var(--radius-sm);
}}
.plan-steps-summary {{
  display: flex; justify-content: space-between; gap: .75rem; align-items: baseline;
  margin: 0 0 .45rem; font-size: .75rem; color: var(--muted);
}}
.plan-steps-summary strong {{ color: var(--text); font-weight: 650; }}
.plan-step {{
  margin: 0 0 .35rem; border: 1px solid transparent; border-radius: var(--radius-xs);
  background: transparent;
}}
.plan-step:last-child {{ margin-bottom: 0; }}
.plan-step.open {{ border-color: var(--frame-strong); background: #fff; }}
.plan-step-toggle {{
  appearance: none; width: 100%; text-align: left; font: inherit; color: inherit; cursor: pointer;
  background: transparent; border: 0; padding: .45rem .5rem; border-radius: var(--radius-xs);
}}
.plan-step-toggle:hover {{ background: var(--surface); }}
.plan-step.open .plan-step-toggle {{ background: transparent; }}
.plan-step.is-planned .plan-step-title {{ color: var(--muted); }}
.plan-step-head {{ display: flex; justify-content: space-between; gap: .75rem; align-items: baseline; }}
.plan-step-title {{ font-size: .9rem; font-weight: 650; color: var(--text); }}
.plan-step-meta {{ font-size: .72rem; color: var(--muted); white-space: nowrap; }}
.plan-step-detail {{
  display: none; margin: 0 .5rem .55rem; padding: .55rem .15rem .15rem;
  border-top: 1px solid var(--frame); font-size: .84rem; color: var(--muted);
}}
.plan-step.open .plan-step-detail {{ display: block; }}
.step-panel {{ display: flex; flex-direction: column; gap: .7rem; }}
.step-panel.full {{ gap: .85rem; }}
.step-block {{ margin: 0; }}
.step-block h4 {{
  margin: 0 0 .35rem; font-size: .75rem; font-weight: 700; color: var(--text);
  letter-spacing: .01em;
}}
.step-block p {{ margin: 0; color: var(--muted); font-size: .84rem; }}
.step-lead {{ color: var(--text); font-size: .9rem; line-height: 1.45; }}
.check-list, .file-list, .ref-list {{ display: flex; flex-direction: column; gap: .35rem; }}
.check-item, .file-item, .ref-item {{
  display: flex; flex-wrap: wrap; gap: .35rem .55rem; align-items: baseline;
  padding: .4rem .5rem; background: var(--surface-2); border: 1px solid var(--frame);
  border-radius: var(--radius-xs);
}}
.step-panel.full .check-item, .step-panel.full .file-item, .step-panel.full .ref-item {{
  background: #fff;
}}
.check-kind, .file-kind, .ref-kind {{
  font-size: .68rem; font-weight: 600; color: var(--muted); text-transform: lowercase;
  background: #fff; border: 1px solid var(--frame); border-radius: 999px; padding: .08rem .4rem;
}}
.check-text, .file-text, .ref-text {{ font-size: .82rem; color: var(--text); flex: 1; min-width: 10rem; }}
.check-state {{ font-size: .68rem; color: var(--muted); }}
.check-state.is-recorded {{ color: var(--merged); }}
.check-state.is-planned {{ color: #a16207; }}
.arch-change-row {{
  display: flex; flex-wrap: wrap; gap: .35rem .55rem; align-items: center;
  padding: .4rem .5rem; background: var(--surface-2); border: 1px solid var(--frame);
  border-radius: var(--radius-xs);
}}
.step-panel.full .arch-change-row {{ background: #fff; }}
.arch-change-action {{
  font-size: .68rem; font-weight: 600; color: var(--arch); background: var(--arch-soft);
  border: 1px solid #bfdbfe; border-radius: 999px; padding: .08rem .4rem;
}}
.arch-change-note {{ font-size: .78rem; color: var(--muted); width: 100%; }}
.plain-label {{ font-weight: 650; color: var(--text); }}
.ref-actions {{ display: flex; flex-wrap: wrap; gap: .3rem; }}
.plan-step-actions {{ margin-top: .15rem; display: flex; flex-wrap: wrap; gap: .35rem; }}
.open-full-link {{
  font-family: var(--font-ui); font-size: .75rem; color: var(--arch); background: #fff;
  border: 1px solid #93c5fd; padding: .28rem .55rem; cursor: pointer; border-radius: 999px;
}}
.open-full-link:hover {{ background: var(--arch-soft); }}

/* Detail pages */
section {{
  background: var(--panel); border: 1px solid var(--frame); border-radius: calc(var(--radius) + 2px);
  padding: 1rem 1.1rem 1.1rem; margin-bottom: 1rem;
}}
section h2 {{ margin: 0; font-size: 1.35rem; font-weight: 700; letter-spacing: -0.01em; line-height: 1.25; }}
section h2.tone-arch {{ color: var(--arch); }}
.page-head {{ margin-bottom: .9rem; padding-bottom: .75rem; border-bottom: 1px solid var(--frame); }}
.page-head.card-meta {{ gap: .6rem; }}
.detail-header {{ display: flex; justify-content: space-between; align-items: flex-start; gap: .75rem; flex-wrap: wrap; }}
.kind-line {{ margin: .3rem 0 0; font-size: .75rem; color: var(--muted); }}
section h3 {{
  margin: 1.1rem 0 .55rem; padding-top: .8rem; border-top: 1px solid var(--frame);
  font-size: .85rem; font-weight: 700; color: var(--text);
}}
section > p, .prose p {{ margin: .45rem 0; }}
.prose strong {{ font-weight: 650; }}
ul.compact {{ margin: .35rem 0; padding-left: 1.15rem; }}
ul.compact li {{ margin: .2rem 0; font-size: .9rem; }}
.board-card {{
  display: block; font: inherit; color: inherit; width: 100%; text-align: left;
  background: var(--surface-2); border: 1px solid var(--frame); border-radius: var(--radius-sm);
  padding: .6rem .7rem .55rem;
}}
button.board-card {{ cursor: pointer; }}
button.board-card:hover {{ border-color: var(--arch); background: var(--arch-soft); }}
.board-card .kind {{ display: block; font-size: .72rem; color: var(--muted); }}
.board-card .name {{ display: block; margin-top: .15rem; font-size: .95rem; font-weight: 650; }}
.board-card p {{ margin: .3rem 0 0; }}
.board-card.is-missing {{ opacity: .6; }}
.open-editor {{
  display: inline-block; font-size: .75rem; color: var(--arch); text-decoration: none;
  background: #fff; border: 1px solid #93c5fd; padding: .28rem .55rem; border-radius: 999px;
}}
.open-editor:hover {{ background: var(--arch-soft); }}
section > .open-editor {{ margin-top: .9rem; }}
details {{ margin: .9rem 0 0; padding-top: .75rem; border-top: 1px solid var(--frame); }}
details summary {{ cursor: pointer; font-size: .82rem; font-weight: 650; color: var(--muted); }}
details ul.compact {{ list-style: none; padding-left: 0; }}
details ul.compact li {{
  background: var(--surface-2); border: 1px solid var(--frame); border-radius: var(--radius-xs);
  padding: .4rem .6rem; margin: .35rem 0;
}}
code, .path-chip {{
  font-family: var(--font-mono); font-size: .8em; background: #eef1f5;
  padding: .05rem .3rem; border-radius: 4px;
}}
.path-chip {{ font-family: var(--font-mono); border: 1px solid transparent; cursor: pointer; color: inherit; }}
.path-chip:hover {{ border-color: #93c5fd; background: var(--arch-soft); }}
.path-chip.copied {{ background: #dcfce7; border-color: #86efac; }}

/* Change log on module pages */
.change-group {{ margin: .35rem 0 .8rem; }}
.change-steps {{ display: flex; flex-direction: column; gap: .45rem; margin-top: .45rem; }}
.change-step {{
  display: grid; grid-template-columns: auto 1fr; gap: .6rem; align-items: start;
  background: var(--surface-2); border: 1px solid var(--frame); border-radius: var(--radius-sm);
  padding: .55rem .65rem;
}}
.change-step.note {{ grid-template-columns: 1fr; }}
.step-pill {{
  font: inherit; font-size: .72rem; font-weight: 600; color: var(--arch); background: #fff;
  border: 1px solid #93c5fd; border-radius: 999px; padding: .2rem .5rem; white-space: nowrap;
}}
button.step-pill {{ cursor: pointer; }}
button.step-pill:hover {{ background: var(--arch-soft); }}
.step-copy {{ font-size: .9rem; line-height: 1.45; padding-top: .08rem; }}

/* Step impact diagram */
.uml {{
  background: var(--surface-2); border: 1px solid var(--frame); border-radius: var(--radius-sm);
  padding: .85rem 1rem .7rem; overflow-x: auto;
}}
.uml-caption {{ font-size: .75rem; font-weight: 650; color: var(--muted); margin: .35rem 0 .25rem; }}
.uml-row {{ display: flex; align-items: center; gap: .35rem; margin: .4rem 0; flex-wrap: nowrap; }}
.uml-box {{
  background: #fff; border: 1px solid var(--frame-strong); border-radius: var(--radius-xs);
  min-width: 128px; max-width: 240px;
}}
button.uml-box {{ font: inherit; color: inherit; cursor: pointer; text-align: left; padding: 0; }}
button.uml-box:hover {{ border-color: var(--arch); background: var(--arch-soft); }}
.uml-box .stereo {{ font-size: .65rem; font-style: italic; color: var(--muted-2); text-align: center; padding: .22rem .45rem 0; }}
.uml-box .uname {{ font-size: .82rem; font-weight: 650; text-align: center; padding: .3rem .55rem .4rem; }}
.uml-box .stereo + .uname {{ border-top: 1px solid var(--frame); margin: .18rem .35rem 0; }}
.uml-edge {{ display: flex; align-items: center; gap: .15rem; min-width: 84px; color: var(--muted); }}
.uml-line {{ flex: 1; border-top: 1.5px solid var(--frame-strong); min-width: 22px; }}
.uml-label {{ font-size: .65rem; font-style: italic; color: var(--muted); white-space: nowrap; }}
.uml-head {{
  width: 0; height: 0; border-top: 5px solid transparent; border-bottom: 5px solid transparent;
  border-left: 8px solid var(--frame-strong);
}}
.uml-link {{
  display: grid; grid-template-columns: 92px 40px minmax(180px, 320px);
  align-items: start; gap: .15rem .4rem; margin: .55rem 0;
}}
.uml-action {{ padding-top: .5rem; text-align: right; font-size: .72rem; font-weight: 600; color: var(--arch); }}
.uml-pointer {{ min-width: 0; width: 40px; padding-top: .85rem; }}
.uml-pointer .uml-line {{ min-width: 0; }}
.uml-note {{ display: block; font-size: .72rem; color: var(--muted); font-weight: 450; margin-top: .15rem; }}

.arch-diagram {{ background: var(--panel); border: 1px solid var(--frame); border-radius: calc(var(--radius) + 2px); padding: .9rem 1rem; }}
.arch-system {{ display: flex; flex-wrap: wrap; gap: .45rem; }}
.arch-diagram .layer-band, .arch-nested .layer-band {{
  margin-top: .75rem; padding-top: .65rem; border-top: 1px solid var(--frame);
}}
.arch-diagram > .layer-band:first-child, .arch-nested > .layer-band:first-child {{
  margin-top: 0; padding-top: 0; border-top: none;
}}
.arch-diagram .layer-label, .arch-nested .layer-label {{ font-size: .72rem; color: var(--muted); margin: 0 0 .4rem; }}
.arch-diagram .layer-nodes, .arch-nested .layer-nodes, .standards-nodes {{ display: flex; flex-wrap: wrap; gap: .45rem; }}

@media (max-width: 900px) {{
  .topbar {{ flex-direction: column; align-items: flex-start; }}
  .top-stats, .top-actions {{ text-align: left; align-items: flex-start; }}
  .board-stage {{ grid-template-columns: 1fr; grid-template-rows: auto; min-height: 0; }}
  .zone-arch {{
    grid-column: 1; grid-row: auto; border-right: none; border-bottom: 1px solid var(--frame);
  }}
  .zone-work {{ grid-column: 1; grid-row: auto; }}
  .zone-graph {{ grid-column: 1; grid-row: auto; border-top: 1px solid var(--frame); }}
  .zone-surface {{ min-height: 280px; }}
  .zone-graph .zone-surface {{ min-height: 0; }}
  .float-board.is-focus .board-stage {{
    grid-template-columns: 1fr; grid-template-rows: none; gap: .65rem;
  }}
  .float-board.is-focus .zone-arch,
  .float-board.is-focus .zone-work,
  .float-board.is-focus .zone-hero,
  .float-board.is-focus .zone-prs {{ grid-column: 1; grid-row: auto; }}
  .float-card {{ width: min(200px, calc(100% - 1.2rem)); }}
}}
@media (prefers-reduced-motion: reduce) {{
  .float-card {{ transition: opacity .01s linear !important; }}
}}
</style>
</head>
<body>
<div class="shell">
<header class="topbar">
  <div>
    <p class="brand-kicker">00_bindify_monitor</p>
    <h1 class="brand-title">Overview</h1>
    <nav class="breadcrumb" id="breadcrumb"></nav>
  </div>
  <div class="top-actions">
    <button class="clear-focus" id="clearFocus" type="button">Clear focus</button>
    <div class="top-stats">
      <div>[ modules: <b id="statModules">0</b> ]</div>
      <div>[ history: <b id="statHistory">0</b> ]</div>
      <div>[ focus: <b id="focusStat">idle</b> ]</div>
    </div>
  </div>
</header>
<main id="app"></main>
</div>
<script>
const DATA = {payload};
let BOARD = null;
const prefersReducedMotion = () =>
  window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

// DATA paths are relative to the tracking root; DATA.root_from_page is that
// root relative to this page. Resolve against location.href at view time so
// the committed file carries no machine-specific paths.
function editorHref(relPath) {{
  if (!relPath) return "#";
  let root = DATA.root_from_page || ".";
  if (!root.endsWith("/")) root += "/";
  const rel = relPath.split("/").map(encodeURIComponent).join("/");
  return new URL(rel, new URL(root, location.href)).href;
}}

function el(tag, attrs, children) {{
  attrs = attrs || {{}};
  children = children || [];
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {{
    if (k === "className") node.className = v;
    else if (k === "textContent") node.textContent = v;
    else if (k === "innerHTML") node.innerHTML = v;
    else if (k === "onclick") node.onclick = v;
    else if (k.startsWith("on")) node.addEventListener(k.slice(2).toLowerCase(), v);
    else node.setAttribute(k, v);
  }}
  for (const c of [].concat(children)) {{
    if (c == null) continue;
    node.appendChild(typeof c === "string" ? document.createTextNode(c) : c);
  }}
  return node;
}}

function ref(refId) {{
  const r = DATA.refs[refId];
  if (!r) return el("span", {{ className: "muted", textContent: refId }});
  const cls = "ref-chip ref-" + (r.kind === "external" ? "external" : r.kind);
  if (r.external) {{
    return el("a", {{ className: cls, href: r.route, target: "_blank", rel: "noopener",
      textContent: r.label }});
  }}
  const a = el("a", {{ className: cls, href: r.route, textContent: r.label }});
  a.onclick = e => {{ e.preventDefault(); navigate(r.route); }};
  return a;
}}

function badge(status) {{
  const cls = {{
    merged: "badge-merged", "in-progress": "badge-in-progress", "pr-open": "badge-pr-open",
    abandoned: "badge-abandoned",
    proposed: "badge-proposed", done: "badge-done", passed: "badge-done",
  }}[status] || "badge-default";
  return el("span", {{ className: "badge " + cls, textContent: status }});
}}

function isFilePath(text) {{
  return /[/\\\\]/.test(text) || /\\.[a-z0-9]{{1,6}}$/i.test(text);
}}

function copyText(text, node) {{
  const done = () => {{
    if (!node) return;
    node.classList.add("copied");
    const previous = node.textContent;
    node.dataset.label = node.dataset.label || previous;
    node.textContent = "Copied";
    setTimeout(() => {{
      node.classList.remove("copied");
      node.textContent = node.dataset.label;
    }}, 900);
  }};
  const fallback = () => {{
    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.left = "-9999px";
    document.body.appendChild(area);
    area.select();
    try {{ document.execCommand("copy"); done(); }} catch (err) {{}}
    area.remove();
  }};
  if (navigator.clipboard && navigator.clipboard.writeText) {{
    navigator.clipboard.writeText(text).then(done).catch(fallback);
  }} else {{
    fallback();
  }}
}}

function appendFormatted(parent, text) {{
  const pattern = /\\*\\*([^*]+)\\*\\*/g;
  let last = 0;
  let match;
  while ((match = pattern.exec(text))) {{
    if (match.index > last) parent.appendChild(document.createTextNode(text.slice(last, match.index)));
    parent.appendChild(el("strong", {{ textContent: match[1] }}));
    last = match.index + match[0].length;
  }}
  if (last < text.length) parent.appendChild(document.createTextNode(text.slice(last)));
}}

// A paragraph from plain markdown text: `code` spans and **bold**.
function markdownParagraph(text) {{
  const p = el("p");
  String(text || "").split(/`([^`]+)`/).forEach((part, i) => {{
    if (i % 2) p.appendChild(el("code", {{ textContent: part }}));
    else if (part) appendFormatted(p, part);
  }});
  return p;
}}

function pathChip(text) {{
  const chip = el("button", {{
    className: "path-chip", type: "button", textContent: text, title: "Copy " + text,
  }});
  chip.onclick = event => {{
    event.preventDefault();
    event.stopPropagation();
    copyText(text, chip);
  }};
  return chip;
}}

function renderInline(parent, segments) {{
  if (!segments) return;
  const list = Array.isArray(segments) ? segments : [{{ type: "text", text: String(segments) }}];
  for (const seg of list) {{
    if (!seg) continue;
    if (seg.type === "ref") {{
      const wrap = el("span", {{ className: "inline-ref" }});
      wrap.appendChild(ref(seg.ref_id));
      wrap.onclick = e => e.stopPropagation();
      parent.appendChild(wrap);
    }} else if (seg.type === "code") {{
      parent.appendChild(isFilePath(seg.text) ? pathChip(seg.text) : el("code", {{ textContent: seg.text }}));
    }} else if (seg.text) {{
      appendFormatted(parent, seg.text);
    }}
  }}
}}

function renderBlocks(parent, blocks) {{
  if (!blocks) return;
  if (!Array.isArray(blocks) || !blocks.length || !blocks[0] || !blocks[0].type) {{
    const paragraph = el("p");
    renderInline(paragraph, blocks);
    parent.appendChild(paragraph);
    return;
  }}
  for (const block of blocks) {{
    if (block.type === "ul") {{
      const list = richBullets(block.items);
      if (list) parent.appendChild(list);
    }} else {{
      const paragraph = el("p");
      renderInline(paragraph, block.segments);
      parent.appendChild(paragraph);
    }}
  }}
}}

function richBullets(items) {{
  if (!items || !items.length) return null;
  return el("ul", {{ className: "compact" }}, items.map(item => {{
    const li = el("li");
    if (typeof item === "string") li.textContent = item;
    else renderInline(li, item);
    return li;
  }}));
}}

function bullets(items) {{
  return richBullets(items);
}}

function setBreadcrumb(parts) {{
  const nav = document.getElementById("breadcrumb");
  nav.innerHTML = "";
  parts.forEach((p, i) => {{
    if (i) nav.appendChild(document.createTextNode(" › "));
    if (p.href) {{
      const a = el("a", {{ href: p.href, textContent: p.label }});
      a.onclick = e => {{ e.preventDefault(); navigate(p.href); }};
      nav.appendChild(a);
    }} else {{
      nav.appendChild(el("span", {{ textContent: p.label }}));
    }}
  }});
}}

function navigate(hash) {{
  if (!hash || hash === "#") {{ location.hash = "#/"; return; }}
  if (!hash.startsWith("#")) hash = "#" + hash;
  location.hash = hash;
}}

function parseRoute() {{
  const h = location.hash.replace(/^#/, "") || "/";
  const parts = h.split("/").filter(Boolean);
  return {{ parts }};
}}

function tidyNote(text) {{
  let sentence = text.replace(/\\s*;\\s*/g, ". ").replace(/\\s+/g, " ").trim();
  sentence = sentence.replace(/\\.\\s+([a-z])/g, (_, ch) => ". " + ch.toUpperCase());
  if (sentence && !/[.!?]$/.test(sentence)) sentence += ".";
  return sentence;
}}

function activeTitle(item) {{
  const planRef = DATA.refs[item.plan_ref_id];
  return planRef && planRef.label
    ? planRef.label.replace(/^(Brief|Plan|Proposal|Updates|Verify) · /, "")
    : (item.name || "").replace(/-/g, " ");
}}

function renderActiveWork(item, selected) {{
  const card = el("div", {{ className: "active-card" + (selected ? " selected" : "") }});
  card.dataset.active = item.name || "";
  const head = el("div", {{ className: "active-head" }});
  head.appendChild(el("div", {{ className: "active-title", textContent: activeTitle(item) }}));
  const badges = el("div", {{ className: "card-meta" }});
  if (item.status) badges.appendChild(badge(item.status));
  if (item.phase && item.phase !== item.status) badges.appendChild(badge(item.phase));
  head.appendChild(badges);
  card.appendChild(head);

  const notes = Array.isArray(item.notes) ? item.notes : [];
  const linked = notes.filter(seg => seg.type === "ref");
  const sentence = tidyNote(notes.filter(seg => seg.type !== "ref").map(seg => seg.text || "").join(" "));
  if (sentence) card.appendChild(el("p", {{ className: "muted active-note", textContent: sentence }}));

  const chips = el("div", {{ className: "chip-row" }});
  if (item.plan_ref_id) chips.appendChild(planToggle(item.plan_ref_id));
  linked.forEach(seg => chips.appendChild(ref(seg.ref_id)));
  if (chips.childNodes.length) card.appendChild(chips);
  card.onclick = event => {{
    if (event.target.closest("a, button")) return;
    const current = (location.hash.match(/^#\\/active\\/([^/]+)/) || [])[1];
    navigate(current === item.name ? "#/" : "#/active/" + item.name);
  }};
  return card;
}}

function homeBand(label, content) {{
  const band = el("div", {{ className: "home-band" }});
  band.appendChild(el("h2", {{ className: "pane-title", textContent: label }}));
  band.appendChild(content);
  return band;
}}

function historyCard(item, selected) {{
  const card = el("div", {{ className: "history-card" + (selected ? " selected" : "") }});
  card.dataset.slug = item.slug;
  const meta = el("div", {{ className: "card-meta" }});
  meta.appendChild(el("span", {{ className: "kind", textContent: item.date }}));
  if (item.status) meta.appendChild(badge(item.status));
  card.appendChild(meta);
  card.appendChild(el("h3", {{ textContent: item.title }}));
  if (selected) {{
    const entry = DATA.history_entries[item.slug];
    const paragraphs = entry && entry.body && entry.body.length ? entry.body : [];
    if (paragraphs.length) paragraphs.forEach(text => card.appendChild(markdownParagraph(text)));
    else {{
      const summaryList = bullets(item.summaries);
      if (summaryList) card.appendChild(summaryList);
    }}
    const chips = el("div", {{ className: "chip-row" }});
    if (entry && entry.plan_ref_id) chips.appendChild(planToggle(entry.plan_ref_id));
    if (entry && entry.updates_ref_id) chips.appendChild(ref(entry.updates_ref_id));
    if (entry && entry.pr_ref_id) chips.appendChild(ref(entry.pr_ref_id));
    if (chips.childNodes.length) card.appendChild(chips);
  }}
  card.onclick = event => {{
    if (event.target.closest("a, button")) return;
    const current = (location.hash.match(/^#\\/history\\/([^/]+)/) || [])[1];
    navigate(current === item.slug ? "#/" : "#/history/" + item.slug);
  }};
  return card;
}}

function planNameFromRef(refId) {{
  const r = DATA.refs[refId];
  if (r && r.route && r.route.indexOf("#/plan/") === 0) {{
    return decodeURIComponent(r.route.slice("#/plan/".length));
  }}
  const match = String(refId || "").match(/^plan-artifact\\/([^/]+)/);
  return match ? match[1] : "";
}}

function planToggle(refId) {{
  const r = DATA.refs[refId];
  const planName = planNameFromRef(refId);
  const label = r ? r.label : ("Plan · " + planName);
  const btn = el("button", {{
    className: "plan-toggle", type: "button", textContent: label,
  }});
  btn.onclick = event => {{
    event.preventDefault();
    event.stopPropagation();
    const card = btn.closest(".history-card, .active-card");
    if (!card) return;
    const existing = card.querySelector(":scope > .plan-steps");
    if (existing) {{
      existing.remove();
      btn.classList.remove("open");
      return;
    }}
    btn.classList.add("open");
    card.appendChild(renderInlinePlanSteps(planName));
  }};
  return btn;
}}

function stepKey(planName, stepId) {{
  const padded = String(stepId).padStart(3, "0");
  const raw = String(stepId);
  if (DATA.views.steps[planName + "/" + padded]) return planName + "/" + padded;
  if (DATA.views.steps[planName + "/" + raw]) return planName + "/" + raw;
  return planName + "/" + padded;
}}

function renderInlinePlanSteps(planName) {{
  const wrap = el("div", {{ className: "plan-steps" }});
  const plan = DATA.views.plans[planName];
  if (!plan || !(plan.steps || []).length) {{
    wrap.appendChild(el("p", {{ className: "muted", textContent: "No plan steps recorded." }}));
    return wrap;
  }}
  const total = plan.steps.length;
  const done = plan.steps.filter(step => step.logged).length;
  const summary = el("div", {{ className: "plan-steps-summary" }});
  summary.appendChild(el("span", {{}}, [
    el("strong", {{ textContent: String(done) }}),
    document.createTextNode(" of " + total + " logged"),
  ]));
  const openPlan = el("button", {{
    className: "open-full-link", type: "button", textContent: "Open plan",
  }});
  openPlan.onclick = event => {{
    event.preventDefault();
    event.stopPropagation();
    navigate("#/plan/" + planName);
  }};
  summary.appendChild(openPlan);
  wrap.appendChild(summary);
  for (const step of plan.steps) {{
    wrap.appendChild(renderInlineStep(planName, step));
  }}
  return wrap;
}}

function renderInlineStep(planName, step) {{
  const key = stepKey(planName, step.id);
  const logged = !!step.logged;
  const row = el("div", {{
    className: "plan-step" + (logged ? "" : " is-planned"),
  }});
  const toggle = el("button", {{
    className: "plan-step-toggle", type: "button",
    "aria-expanded": "false",
  }});
  const head = el("div", {{ className: "plan-step-head" }});
  head.appendChild(el("div", {{ className: "plan-step-title", textContent: step.title || ("Step " + step.id) }}));
  head.appendChild(el("div", {{
    className: "plan-step-meta",
    textContent: (logged ? "Logged" : "Planned") + " · " + displayStep(step.id),
  }}));
  toggle.appendChild(head);
  const detail = el("div", {{ className: "plan-step-detail" }});
  detail.appendChild(renderStepPanel(planName, step, key, {{ compact: true }}));
  toggle.onclick = event => {{
    event.preventDefault();
    event.stopPropagation();
    const open = row.classList.contains("open");
    const parent = row.parentNode;
    parent.querySelectorAll(".plan-step.open").forEach(other => {{
      other.classList.remove("open");
      const btn = other.querySelector(".plan-step-toggle");
      if (btn) btn.setAttribute("aria-expanded", "false");
    }});
    if (open) return;
    row.classList.add("open");
    toggle.setAttribute("aria-expanded", "true");
  }};
  row.appendChild(toggle);
  row.appendChild(detail);
  return row;
}}

function summaryPreview(summary) {{
  if (!summary) return "";
  if (typeof summary === "string") return summary;
  if (!Array.isArray(summary) || !summary.length) return "";
  if (Array.isArray(summary[0])) {{
    const first = summary[0];
    return first.map(seg => {{
      if (!seg) return "";
      if (typeof seg === "string") return seg;
      if (seg.type === "text" || seg.type === "code") return seg.text || "";
      if (seg.type === "ref") {{
        const r = DATA.refs[seg.ref_id];
        return r ? r.label : seg.ref_id;
      }}
      return "";
    }}).join("").trim();
  }}
  if (summary[0] && summary[0].type === "ul") {{
    return summaryPreview(summary[0].items && summary[0].items[0]);
  }}
  if (summary[0] && summary[0].segments) return summaryPreview(summary[0].segments);
  return summaryPreview([summary]);
}}

function collectPlainLabels(segments) {{
  const labels = [];
  const walk = value => {{
    if (!value) return;
    if (Array.isArray(value)) {{
      value.forEach(walk);
      return;
    }}
    if (typeof value === "string") return;
    if (value.type === "ref" && value.ref_id) {{
      const r = DATA.refs[value.ref_id];
      labels.push({{ ref_id: value.ref_id, label: r ? r.label : value.ref_id }});
      return;
    }}
    if (value.segments) walk(value.segments);
    if (value.items) walk(value.items);
  }};
  walk(segments);
  const seen = {{}};
  return labels.filter(item => {{
    if (seen[item.ref_id]) return false;
    seen[item.ref_id] = true;
    return true;
  }});
}}

function proseWithPlainRefs(target, segments) {{
  const nodes = [];
  (segments || []).forEach(seg => {{
    if (!seg) return;
    if (seg.type === "text") nodes.push(document.createTextNode(seg.text || ""));
    else if (seg.type === "code") nodes.push(el("code", {{ textContent: seg.text || "" }}));
    else if (seg.type === "ref") {{
      const r = DATA.refs[seg.ref_id];
      nodes.push(el("span", {{ className: "plain-label", textContent: r ? r.label : seg.ref_id }}));
    }}
  }});
  nodes.forEach(node => target.appendChild(node));
}}

function renderStepPanel(planName, step, key, options) {{
  options = options || {{}};
  const compact = !!options.compact;
  const view = DATA.views.steps[key] || {{}};
  const logged = !!(step && step.logged);
  const panel = el("div", {{ className: "step-panel" + (compact ? "" : " full") }});

  const lead = el("div", {{ className: "step-block" }});
  lead.appendChild(el("h4", {{ textContent: logged ? "What changed" : "Goal" }}));
  const leadText = logged
    ? summaryPreview(view.summary)
    : ((step && step.goal) || view.goal || "");
  if (leadText) {{
    lead.appendChild(el("p", {{
      className: "step-lead",
      textContent: compact && leadText.length > 280 ? leadText.slice(0, 277) + "…" : leadText,
    }}));
  }} else {{
    lead.appendChild(el("p", {{
      className: "muted",
      textContent: logged ? "No summary recorded." : "No goal recorded.",
    }}));
  }}
  panel.appendChild(lead);

  if (view.impact && view.impact.length) {{
    const impact = el("div", {{ className: "step-block" }});
    impact.appendChild(el("h4", {{ textContent: "Impact" }}));
    const body = el("p");
    if (Array.isArray(view.impact) && view.impact[0] && view.impact[0].type) {{
      proseWithPlainRefs(body, view.impact);
    }} else {{
      body.textContent = summaryPreview(view.impact);
    }}
    impact.appendChild(body);
    panel.appendChild(impact);
  }}

  const criteria = (step && step.done_criteria) || view.done_criteria || [];
  const evidence = view.evidence || [];
  if (criteria.length || evidence.length) {{
    const checks = el("div", {{ className: "step-block" }});
    checks.appendChild(el("h4", {{ textContent: "Checks" }}));
    const list = el("div", {{ className: "check-list" }});
    criteria.forEach(item => {{
      const row = el("div", {{ className: "check-item" }});
      row.appendChild(el("span", {{ className: "check-kind", textContent: item.kind || "check" }}));
      row.appendChild(el("span", {{ className: "check-text", textContent: item.text || "" }}));
      row.appendChild(el("span", {{ className: "check-state is-planned", textContent: "Planned" }}));
      list.appendChild(row);
    }});
    evidence.forEach(item => {{
      const row = el("div", {{ className: "check-item" }});
      row.appendChild(el("span", {{ className: "check-kind", textContent: item.kind || "evidence" }}));
      const text = item.note || item.path || "";
      row.appendChild(el("span", {{ className: "check-text", textContent: text }}));
      row.appendChild(el("span", {{ className: "check-state is-recorded", textContent: "Recorded" }}));
      list.appendChild(row);
    }});
    checks.appendChild(list);
    panel.appendChild(checks);
  }}

  const links = view.architecture_links || [];
  if (links.length) {{
    const arch = el("div", {{ className: "step-block" }});
    arch.appendChild(el("h4", {{ textContent: "Architecture changes" }}));
    const list = el("div", {{ className: "check-list" }});
    links.forEach(link => {{
      const row = el("div", {{ className: "arch-change-row" }});
      row.appendChild(el("span", {{ className: "arch-change-action", textContent: link.action || "touches" }}));
      const r = DATA.refs[link.ref_id];
      const open = el("button", {{
        className: "ref-chip ref-arch", type: "button",
        textContent: r ? r.label : link.ref_id,
      }});
      open.onclick = event => {{
        event.preventDefault();
        event.stopPropagation();
        navigate("#/module/" + String(link.ref_id || "").replace(/^arch\\//, ""));
      }};
      row.appendChild(open);
      if (link.note) row.appendChild(el("div", {{ className: "arch-change-note", textContent: link.note }}));
      list.appendChild(row);
    }});
    arch.appendChild(list);
    panel.appendChild(arch);
  }}

  const files = view.file_changes || [];
  if (files.length) {{
    const fileBlock = el("div", {{ className: "step-block" }});
    fileBlock.appendChild(el("h4", {{ textContent: "Files" }}));
    const list = el("div", {{ className: "file-list" }});
    files.forEach(entry => {{
      const row = el("div", {{ className: "file-item" }});
      const label = el("span", {{ className: "file-text" }});
      if (Array.isArray(entry)) proseWithPlainRefs(label, entry);
      else label.textContent = String(entry || "");
      row.appendChild(label);
      const copyTargets = [];
      (Array.isArray(entry) ? entry : []).forEach(seg => {{
        if (seg && seg.type === "code" && seg.text) copyTargets.push(seg.text);
      }});
      if (copyTargets.length) {{
        const actions = el("div", {{ className: "ref-actions" }});
        copyTargets.forEach(path => {{
          const btn = el("button", {{
            className: "path-chip", type: "button", textContent: "Copy path",
          }});
          btn.onclick = event => {{
            event.preventDefault();
            event.stopPropagation();
            navigator.clipboard.writeText(path).then(() => {{
              btn.classList.add("copied");
              btn.textContent = "Copied";
              setTimeout(() => {{ btn.classList.remove("copied"); btn.textContent = "Copy path"; }}, 1200);
            }}).catch(() => {{}});
          }};
          actions.appendChild(btn);
        }});
        row.appendChild(actions);
      }}
      list.appendChild(row);
    }});
    fileBlock.appendChild(list);
    panel.appendChild(fileBlock);
  }}

  const refs = collectPlainLabels([
    view.summary,
    view.impact,
    view.file_changes,
  ].concat(links.map(link => [{{ type: "ref", ref_id: link.ref_id }}])));
  if (refs.length) {{
    const refBlock = el("div", {{ className: "step-block" }});
    refBlock.appendChild(el("h4", {{ textContent: "References" }}));
    const list = el("div", {{ className: "ref-list" }});
    refs.forEach(item => {{
      const row = el("div", {{ className: "ref-item" }});
      row.appendChild(el("span", {{ className: "ref-text", textContent: item.label }}));
      const actions = el("div", {{ className: "ref-actions" }});
      const r = DATA.refs[item.ref_id];
      if (r && r.route) {{
        const open = el("button", {{
          className: "open-full-link", type: "button", textContent: "Open",
        }});
        open.onclick = event => {{
          event.preventDefault();
          event.stopPropagation();
          navigate(r.route);
        }};
        actions.appendChild(open);
      }}
      row.appendChild(actions);
      list.appendChild(row);
    }});
    refBlock.appendChild(list);
    panel.appendChild(refBlock);
  }}

  if (compact) {{
    const actions = el("div", {{ className: "plan-step-actions" }});
    const open = el("button", {{
      className: "open-full-link", type: "button",
      textContent: logged ? "Open full step" : "Open step page",
    }});
    open.onclick = event => {{
      event.preventDefault();
      event.stopPropagation();
      const id = key.split("/")[1] || step.id;
      navigate("#/step/" + planName + "/" + id);
    }};
    actions.appendChild(open);
    panel.appendChild(actions);
  }}
  return panel;
}}

function wrapFloatCard(inner, key, kind) {{
  const wrap = el("div", {{ className: "float-card", "data-key": key, "data-kind": kind }});
  wrap.appendChild(inner);
  if (kind !== "arch") {{
    wrap.tabIndex = 0;
    wrap.addEventListener("keydown", event => {{
      if (event.key !== "Enter" && event.key !== " ") return;
      event.preventDefault();
      const target = wrap.querySelector(".history-card, .active-card");
      if (target) target.click();
    }});
  }}
  return wrap;
}}

function resetCardChrome(board) {{
  board.querySelectorAll(".impact-tag").forEach(node => node.remove());
  clearFocusDots(board);
  board.querySelectorAll(".arch-card").forEach(card => {{
    card.classList.remove("hot", "link", "dim", "modified", "touches", "created", "selected");
  }});
  board.querySelectorAll(".history-card").forEach(card => {{
    card.classList.remove("dim", "linked", "selected");
    collapseHistoryCard(card);
  }});
  board.querySelectorAll(".active-card").forEach(card => card.classList.remove("dim", "selected"));
}}

function collapseHistoryCard(card) {{
  if (!card || card.dataset.enriched !== "1") return;
  card.querySelectorAll(":scope > p, :scope > ul, :scope > .chip-row").forEach(node => node.remove());
  delete card.dataset.enriched;
}}

function measureCards(board) {{
  const first = {{}};
  board.querySelectorAll(".float-card").forEach(card => {{
    const rect = card.getBoundingClientRect();
    first[card.dataset.key] = {{
      left: rect.left, top: rect.top, width: rect.width, height: rect.height,
    }};
  }});
  return first;
}}

function playFlip(board, first) {{
  if (prefersReducedMotion() || !first) return;
  const duration = 380;
  board.querySelectorAll(".float-card").forEach(card => {{
    const key = card.dataset.key;
    const before = first[key];
    if (!before || card.classList.contains("is-hidden")) {{
      card.style.transform = "";
      return;
    }}
    const after = card.getBoundingClientRect();
    const dx = before.left - after.left;
    const dy = before.top - after.top;
    const sx = before.width && after.width ? before.width / after.width : 1;
    const sy = before.height && after.height ? before.height / after.height : 1;
    if (Math.abs(dx) < 1 && Math.abs(dy) < 1 && Math.abs(sx - 1) < 0.02 && Math.abs(sy - 1) < 0.02) {{
      card.style.transform = "";
      return;
    }}
    card.classList.add("is-animating");
    card.style.transition = "none";
    card.style.transformOrigin = "top left";
    card.style.transform = "translate(" + dx + "px," + dy + "px) scale(" + sx + "," + sy + ")";
    requestAnimationFrame(() => {{
      requestAnimationFrame(() => {{
        card.style.transition = "transform " + duration + "ms cubic-bezier(.2,.8,.2,1), opacity .28s ease";
        card.style.transform = "none";
        const done = () => {{
          card.classList.remove("is-animating");
          card.style.transition = "";
          card.style.transform = "";
          card.style.transformOrigin = "";
          card.removeEventListener("transitionend", done);
        }};
        card.addEventListener("transitionend", done);
        setTimeout(done, duration + 40);
      }});
    }});
  }});
}}

function clearIdleBands(surface) {{
  if (!surface) return;
  Array.from(surface.querySelectorAll(".layer-band, .work-band")).forEach(band => {{
    Array.from(band.querySelectorAll(".float-card")).forEach(card => surface.appendChild(card));
    band.remove();
  }});
}}

function homeZoneForCard(board, card) {{
  const kind = card.dataset.kind;
  if (kind === "arch") return board.querySelector(".zone-arch .zone-surface");
  return board.querySelector(".zone-work .zone-surface");
}}

function returnCardsToZones(board) {{
  const archSurface = board.querySelector(".zone-arch .zone-surface");
  const workSurface = board.querySelector(".zone-work .zone-surface");
  const byKey = {{}};
  board.querySelectorAll(".float-card").forEach(card => {{
    byKey[card.dataset.key] = card;
    card.classList.remove("is-hidden", "is-selected", "is-related", "is-animating");
    card.removeAttribute("aria-hidden");
    card.style.transition = "";
    card.style.transform = "";
    card.style.position = "";
    card.style.left = "";
    card.style.top = "";
    card.style.width = "";
    card.style.height = "";
  }});
  // Restore the original build order so layer/timeline stacks stay stable after focus.
  const order = board.__cardOrder || Object.keys(byKey);
  order.forEach(key => {{
    const card = byKey[key];
    if (!card) return;
    const zone = homeZoneForCard(board, card);
    if (zone) zone.appendChild(card);
    delete byKey[key];
  }});
  Object.values(byKey).forEach(card => {{
    const zone = homeZoneForCard(board, card);
    if (zone) zone.appendChild(card);
  }});
  clearIdleBands(archSurface);
  clearIdleBands(workSurface);
  board.querySelectorAll(".dash-extras").forEach(node => {{ node.innerHTML = ""; }});
  board.querySelectorAll('.zone[data-slot="hero"] .dash-slot-body, .zone[data-slot="prs"] .dash-slot-body').forEach(body => {{
    body.innerHTML = "";
  }});
  board.querySelectorAll(".zone-hero, .zone-prs").forEach(zone => {{ zone.hidden = false; }});
}}

function layoutArchitectureLayers(board, surface) {{
  if (!surface) return;
  clearIdleBands(surface);
  const cards = Array.from(surface.querySelectorAll(".float-card"));
  const layerOf = board.__layerOf || {{}};
  const layerOrder = board.__layerOrder || [];
  const byLayer = {{}};
  const leftovers = [];
  cards.forEach(card => {{
    const id = (card.dataset.key || "").replace(/^arch:/, "");
    const layer = layerOf[id] || card.dataset.layer || "";
    if (!layer) {{ leftovers.push(card); return; }}
    if (!byLayer[layer]) byLayer[layer] = [];
    byLayer[layer].push(card);
  }});
  const orderedLayers = layerOrder.filter(layer => byLayer[layer] && byLayer[layer].length);
  Object.keys(byLayer).forEach(layer => {{
    if (!orderedLayers.includes(layer)) orderedLayers.push(layer);
  }});
  const cardOrder = board.__cardOrder || [];
  orderedLayers.forEach(layer => {{
    const band = el("div", {{ className: "layer-band", "data-layer": layer }});
    band.appendChild(el("div", {{ className: "layer-label", textContent: layer }}));
    const nodes = el("div", {{ className: "layer-nodes" }});
    const layerCards = byLayer[layer].slice().sort((a, b) => {{
      const ai = cardOrder.indexOf(a.dataset.key);
      const bi = cardOrder.indexOf(b.dataset.key);
      return (ai < 0 ? 999 : ai) - (bi < 0 ? 999 : bi);
    }});
    layerCards.forEach((card, index) => {{
      card.style.position = "relative";
      card.style.left = "";
      card.style.top = "";
      card.style.width = "";
      card.style.transform = prefersReducedMotion()
        ? "none"
        : "translateY(" + ((index % 3) - 1) * 2 + "px)";
      nodes.appendChild(card);
    }});
    band.appendChild(nodes);
    surface.appendChild(band);
  }});
  if (leftovers.length) {{
    const band = el("div", {{ className: "layer-band", "data-layer": "other" }});
    band.appendChild(el("div", {{ className: "layer-label", textContent: "Modules" }}));
    const nodes = el("div", {{ className: "layer-nodes" }});
    leftovers.forEach(card => {{
      card.style.position = "relative";
      card.style.transform = "none";
      nodes.appendChild(card);
    }});
    band.appendChild(nodes);
    surface.appendChild(band);
  }}
  surface.style.minHeight = "";
}}

function layoutWorkTimeline(board, surface) {{
  if (!surface) return;
  clearIdleBands(surface);
  const cards = Array.from(surface.querySelectorAll(".float-card"));
  const active = [];
  const history = [];
  cards.forEach(card => {{
    if (card.dataset.kind === "active") active.push(card);
    else history.push(card);
  }});
  // Keep history in DATA.timeline order (newest-first as indexed).
  const timelineOrder = (DATA.timeline || []).map(item => "history:" + item.slug);
  history.sort((a, b) => {{
    const ai = timelineOrder.indexOf(a.dataset.key);
    const bi = timelineOrder.indexOf(b.dataset.key);
    return (ai < 0 ? 999 : ai) - (bi < 0 ? 999 : bi);
  }});
  const activeOrder = (DATA.active_work || []).map(item => "active:" + item.name);
  active.sort((a, b) => {{
    const ai = activeOrder.indexOf(a.dataset.key);
    const bi = activeOrder.indexOf(b.dataset.key);
    return (ai < 0 ? 999 : ai) - (bi < 0 ? 999 : bi);
  }});
  if (active.length) {{
    const band = el("div", {{ className: "work-band", "data-band": "active" }});
    band.appendChild(el("div", {{ className: "band-label", textContent: "Active" }}));
    const stack = el("div", {{ className: "work-stack" }});
    active.forEach(card => {{
      card.style.position = "relative";
      card.style.width = "100%";
      card.style.transform = "none";
      stack.appendChild(card);
    }});
    band.appendChild(stack);
    surface.appendChild(band);
  }}
  if (history.length) {{
    const band = el("div", {{ className: "work-band", "data-band": "history" }});
    band.appendChild(el("div", {{ className: "band-label", textContent: "History" }}));
    const stack = el("div", {{ className: "work-stack" }});
    history.forEach(card => {{
      card.style.position = "relative";
      card.style.width = "100%";
      card.style.transform = "none";
      stack.appendChild(card);
    }});
    band.appendChild(stack);
    surface.appendChild(band);
  }}
  surface.style.minHeight = "";
}}

function layoutCanvas(board, options) {{
  options = options || {{}};
  if (!board || (board.classList.contains("is-focus") && !options.force)) return;
  resetCardChrome(board);
  returnCardsToZones(board);
  const archSurface = board.querySelector(".zone-arch .zone-surface");
  const workSurface = board.querySelector(".zone-work .zone-surface");
  layoutArchitectureLayers(board, archSurface);
  layoutWorkTimeline(board, workSurface);
}}

function slotBody(board, slot) {{
  return board.querySelector('.zone[data-slot="' + slot + '"] .dash-slot-body');
}}

function moveCardToSlot(board, key, slotName) {{
  const card = board.querySelector('.float-card[data-key="' + CSS.escape(key) + '"]');
  const slot = slotBody(board, slotName);
  if (!card || !slot) return null;
  card.classList.remove("is-hidden");
  card.removeAttribute("aria-hidden");
  // Drop absolute canvas coords so focus CSS can flow cards in the slot.
  card.style.position = "relative";
  card.style.left = "";
  card.style.top = "";
  card.style.width = "";
  card.style.height = "";
  card.style.transform = "";
  slot.appendChild(card);
  return card;
}}

function hideUnrelatedCards(board, keepKeys) {{
  const keep = new Set(keepKeys || []);
  board.querySelectorAll(".float-card").forEach(card => {{
    if (keep.has(card.dataset.key)) return;
    card.classList.add("is-hidden");
    card.setAttribute("aria-hidden", "true");
    card.classList.remove("is-selected", "is-related");
  }});
}}

function buildBoardShell(root) {{
  if (DATA.intent) {{
    const existingIntent = root.querySelector(":scope > .intent");
    if (existingIntent) existingIntent.remove();
    root.appendChild(el("p", {{ className: "intent", textContent: DATA.intent }}));
  }}
  const board = el("div", {{ className: "float-board", id: "float-board" }});
  board.appendChild(el("p", {{
    className: "float-hint",
    id: "floatHint",
    textContent: "Tap a card — related items glide into place; unrelated ones step aside.",
  }}));
  const stage = el("div", {{ className: "board-stage" }});

  const hero = el("div", {{ className: "zone zone-hero", "data-slot": "hero" }});
  hero.appendChild(el("div", {{ className: "zone-label is-focus-only", textContent: "Selection" }}));
  hero.appendChild(el("div", {{ className: "dash-slot-body" }}));
  stage.appendChild(hero);

  const archZone = el("div", {{ className: "zone zone-arch", "data-slot": "connections" }});
  archZone.appendChild(el("div", {{ className: "zone-label is-idle-only", textContent: "Architecture" }}));
  archZone.appendChild(el("div", {{ className: "zone-label is-focus-only", textContent: "Connections" }}));
  const archSurface = el("div", {{ className: "zone-surface dash-slot-body" }});
  archZone.appendChild(archSurface);
  archZone.appendChild(el("div", {{ className: "dash-extras", "data-extras": "connections" }}));
  stage.appendChild(archZone);

  const workZone = el("div", {{ className: "zone zone-work", "data-slot": "changes" }});
  workZone.appendChild(el("div", {{ className: "zone-label is-idle-only", textContent: "Active & history" }}));
  workZone.appendChild(el("div", {{ className: "zone-label is-focus-only", textContent: "Changes & plans" }}));
  const workSurface = el("div", {{ className: "zone-surface dash-slot-body" }});
  workZone.appendChild(workSurface);
  workZone.appendChild(el("div", {{ className: "dash-extras", "data-extras": "changes" }}));
  stage.appendChild(workZone);

  const graphZone = el("div", {{ className: "zone zone-graph is-idle-only" }});
  graphZone.appendChild(el("div", {{ className: "zone-label", textContent: "Dependencies & connections" }}));
  const graphSurface = el("div", {{ className: "zone-surface graph-surface" }});
  graphSurface.appendChild(renderDependencyGraph());
  graphZone.appendChild(graphSurface);
  stage.appendChild(graphZone);

  const prs = el("div", {{ className: "zone zone-prs", "data-slot": "prs" }});
  prs.appendChild(el("div", {{ className: "zone-label is-focus-only", textContent: "Pull requests" }}));
  prs.appendChild(el("div", {{ className: "dash-slot-body" }}));
  stage.appendChild(prs);

  const archNodes = (DATA.architecture && DATA.architecture.nodes) || [];
  const layerOrder = [];
  const layerOf = {{}};
  for (const layer of (DATA.architecture.layers || [])) {{
    const id = String(layer.ref_id || "").replace(/^arch\\//, "");
    layerOf[id] = layer.layer;
    if (!layerOrder.includes(layer.layer)) layerOrder.push(layer.layer);
  }}
  archNodes.forEach(node => {{
    if (!layerOf[node.id] && node.layer) {{
      layerOf[node.id] = node.layer;
      if (!layerOrder.includes(node.layer)) layerOrder.push(node.layer);
    }}
    if (!layerOf[node.id] && (node.type === "standard" || node.type === "pattern" || String(node.id).startsWith("standards/"))) {{
      layerOf[node.id] = "Standards";
      if (!layerOrder.includes("Standards")) layerOrder.push("Standards");
    }}
  }});
  const orderedArch = [];
  layerOrder.forEach(layer => {{
    archNodes.filter(n => layerOf[n.id] === layer).forEach(n => orderedArch.push(n));
  }});
  archNodes.forEach(n => {{ if (!orderedArch.includes(n)) orderedArch.push(n); }});
  orderedArch.forEach(node => {{
    const card = wrapFloatCard(archCard(node), "arch:" + node.id, "arch");
    if (layerOf[node.id]) card.dataset.layer = layerOf[node.id];
    archSurface.appendChild(card);
  }});
  (DATA.active_work || []).forEach(item => {{
    workSurface.appendChild(wrapFloatCard(renderActiveWork(item, false), "active:" + item.name, "active"));
  }});
  // Timeline order is newest-first, matching the original history stack.
  (DATA.timeline || []).forEach(item => {{
    workSurface.appendChild(wrapFloatCard(historyCard(item, false), "history:" + item.slug, "history"));
  }});
  if (!orderedArch.length) {{
    archSurface.appendChild(el("p", {{ className: "muted", textContent: "No modules recorded yet." }}));
  }}
  if (!(DATA.active_work || []).length && !(DATA.timeline || []).length) {{
    workSurface.appendChild(el("p", {{ className: "muted", textContent: "No updates recorded yet." }}));
  }}

  board.appendChild(stage);
  board.__layerOf = layerOf;
  board.__layerOrder = layerOrder;
  board.__cardOrder = Array.from(board.querySelectorAll(".float-card")).map(card => card.dataset.key);
  root.appendChild(board);
  return board;
}}

function setBoardBreadcrumb(slug, activeName, moduleId) {{
  const entry = slug ? DATA.history_entries[slug] : null;
  const activeItem = activeName
    ? (DATA.active_work || []).find(item => item.name === activeName)
    : null;
  if (entry) setBreadcrumb([{{ label: "Canvas", href: "#/" }}, {{ label: entry.title }}]);
  else if (activeItem) setBreadcrumb([{{ label: "Canvas", href: "#/" }}, {{ label: activeTitle(activeItem) }}]);
  else if (moduleId) {{
    setBreadcrumb([{{ label: "Canvas", href: "#/" }}, {{ label: archTitle(moduleId) }}]);
  }} else {{
    setBreadcrumb([{{ label: "Canvas", href: "#/" }}]);
  }}
}}

function renderBoard(root, slug, activeName, moduleId) {{
  slug = slug || "";
  activeName = activeName || "";
  moduleId = moduleId || "";
  if (slug && !DATA.history_entries[slug]) {{ BOARD = null; renderNotFound(root); return; }}
  if (activeName && !(DATA.active_work || []).find(item => item.name === activeName)) {{
    BOARD = null; renderNotFound(root); return;
  }}
  if (moduleId && !DATA.views.arch[moduleId]) {{ BOARD = null; renderNotFound(root); return; }}

  setBoardBreadcrumb(slug, activeName, moduleId);
  if (!BOARD || !BOARD.isConnected) {{
    root.innerHTML = "";
    BOARD = buildBoardShell(root);
  }} else if (BOARD.parentNode !== root) {{
    root.innerHTML = "";
    root.appendChild(BOARD);
  }}

  const board = BOARD;
  if (slug) board.dataset.slug = slug; else delete board.dataset.slug;
  if (activeName) board.dataset.active = activeName; else delete board.dataset.active;
  if (moduleId) board.dataset.module = moduleId; else delete board.dataset.module;
  // Keep is-focus off until paintFocus measures idle positions, so FLIP can animate.

  const paint = () => {{
    if (!board.isConnected) return;
    if (slug || activeName || moduleId) paintFocus(board);
    else {{
      const first = measureCards(board);
      board.classList.remove("is-focus");
      returnCardsToZones(board);
      layoutCanvas(board, {{ force: true }});
      playFlip(board, first);
      setFocusStat("idle");
      setClearFocusVisible(false);
      const hint = board.querySelector("#floatHint");
      if (hint) hint.textContent = "Tap a card — related items glide into place; unrelated ones step aside.";
    }}
  }};
  requestAnimationFrame(() => {{
    paint();
    const selected = board.querySelector(".float-card.is-selected, .history-card.selected, .active-card.selected, .arch-card.selected");
    if (selected) selected.scrollIntoView({{ block: "nearest" }});
  }});
  if (window.__bindifyRelayout) window.removeEventListener("resize", window.__bindifyRelayout);
  window.__bindifyRelayout = () => {{
    if (!board.classList.contains("is-focus")) layoutCanvas(board);
  }};
  window.addEventListener("resize", window.__bindifyRelayout);
}}

function setClearFocusVisible(on) {{
  const btn = document.getElementById("clearFocus");
  if (!btn) return;
  btn.classList.toggle("visible", !!on);
}}

function nodeLabel(node) {{
  const r = DATA.refs[node.ref_id];
  return (r && r.label) || node.id.split("/").pop();
}}

function archCard(node, extraClass) {{
  const card = el("button", {{ className: "arch-card" + (extraClass ? " " + extraClass : ""), type: "button" }});
  card.dataset.id = node.id;
  card.appendChild(el("span", {{ className: "name", textContent: nodeLabel(node) }}));
  card.appendChild(el("span", {{ className: "kind", textContent: node.type.replace("-", " ") }}));
  card.onclick = () => {{
    const current = (location.hash.match(/^#\\/module\\/(.+)/) || [])[1];
    const id = decodeURIComponent(current || "");
    navigate(id === node.id ? "#/" : "#/module/" + node.id);
  }};
  return card;
}}

function renderArchitecture(options) {{
  options = options || {{}};
  const arch = DATA.architecture || {{ nodes: [], edges: [], layers: [] }};
  const panel = el("div", {{ className: options.nested ? "arch-nested" : "arch-diagram" }});

  const layerOf = {{}};
  const layerOrder = [];
  for (const layer of arch.layers || []) {{
    const id = layer.ref_id.replace(/^arch\\//, "");
    layerOf[id] = layer.layer;
    if (!layerOrder.includes(layer.layer)) layerOrder.push(layer.layer);
  }}
  const byId = Object.fromEntries((arch.nodes || []).map(n => [n.id, n]));
  // Include modules that declare a layer in frontmatter even when _map.md only lists anchors.
  for (const node of arch.nodes || []) {{
    if (layerOf[node.id]) continue;
    if (!node.layer || node.type === "system" || node.type === "standard" || node.type === "pattern") continue;
    layerOf[node.id] = node.layer;
    if (!layerOrder.includes(node.layer)) layerOrder.push(node.layer);
  }}
  const systems = (arch.nodes || []).filter(n => n.type === "system" && !layerOf[n.id]);
  const standards = (arch.nodes || []).filter(n =>
    !layerOf[n.id] && (n.type === "standard" || n.type === "pattern" || n.id.startsWith("standards/"))
  );
  const placed = new Set();

  if (systems.length) {{
    const row = el("div", {{ className: "arch-system" }});
    systems.forEach(n => {{
      placed.add(n.id);
      row.appendChild(archCard(n, "system"));
    }});
    panel.appendChild(row);
  }}
  for (const layer of layerOrder) {{
    const band = el("div", {{ className: "layer-band" }});
    band.appendChild(el("div", {{ className: "layer-label", textContent: layer }}));
    const nodes = el("div", {{ className: "layer-nodes" }});
    for (const node of arch.nodes || []) {{
      if (layerOf[node.id] !== layer) continue;
      if (placed.has(node.id)) continue;
      placed.add(node.id);
      nodes.appendChild(archCard(node));
    }}
    band.appendChild(nodes);
    panel.appendChild(band);
  }}
  if (standards.length) {{
    const band = el("div", {{ className: "layer-band standards-row" }});
    band.appendChild(el("div", {{ className: "layer-label", textContent: "Standards" }}));
    const nodes = el("div", {{ className: "standards-nodes" }});
    standards.forEach(n => {{
      placed.add(n.id);
      nodes.appendChild(archCard(n));
    }});
    band.appendChild(nodes);
    panel.appendChild(band);
  }}
  const leftovers = (arch.nodes || []).filter(n => !placed.has(n.id));
  if (leftovers.length) {{
    const band = el("div", {{ className: "layer-band" }});
    band.appendChild(el("div", {{ className: "layer-label", textContent: "Modules" }}));
    const nodes = el("div", {{ className: "layer-nodes" }});
    leftovers.forEach(n => nodes.appendChild(archCard(n)));
    band.appendChild(nodes);
    panel.appendChild(band);
  }}
  if (!(arch.nodes || []).length) {{
    panel.appendChild(el("p", {{ className: "muted", textContent: "No architecture modules recorded yet." }}));
  }}
  panel.appendChild(el("p", {{
    className: "muted arch-hint",
    textContent: "Tap a module to focus related work. Hover to preview dependencies.",
  }}));
  wireDiagram(panel);
  return panel;
}}

function clearHoverFocus(panel) {{
  panel.querySelectorAll(".arch-card").forEach(card => card.classList.remove("hot", "link", "dim"));
}}

function wireDiagram(panel) {{
  const depends = {{}};
  for (const edge of (DATA.architecture.edges || [])) {{
    if (edge.relation !== "depends-on" && edge.relation !== "follows") continue;
    if (!depends[edge.source]) depends[edge.source] = [];
    depends[edge.source].push(edge.target);
  }}
  panel.querySelectorAll(".arch-card").forEach(card => {{
    card.onmouseenter = () => {{
      const board = panel.closest(".split-board");
      if (board && (board.dataset.slug || board.dataset.active || board.dataset.module)) return;
      const targets = depends[card.dataset.id] || [];
      panel.querySelectorAll(".arch-card").forEach(other => {{
        other.classList.remove("hot", "link", "dim");
        if (!targets.length) return;
        if (other === card) other.classList.add("hot");
        else if (targets.includes(other.dataset.id)) other.classList.add("link");
        else other.classList.add("dim");
      }});
    }};
    card.onmouseleave = () => {{
      const board = panel.closest(".split-board");
      if (board && (board.dataset.slug || board.dataset.active || board.dataset.module)) return;
      clearHoverFocus(panel);
    }};
  }});
}}

function historyImpacts(slug) {{
  const entry = DATA.history_entries[slug];
  if (!entry) return [];
  const rank = {{ modified: 3, created: 2, touches: 1 }};
  const byId = {{}};
  for (const impact of entry.arch_impacts || []) {{
    const id = String(impact.ref_id || "").replace(/^arch\\//, "");
    if (!id) continue;
    const prev = byId[id];
    const note = impact.note || "";
    if (!prev || (rank[impact.action] || 0) > (rank[prev.action] || 0)) {{
      byId[id] = {{ id: id, action: impact.action || "modified", note: note }};
    }} else if ((rank[impact.action] || 0) === (rank[prev.action] || 0) && note && !prev.note) {{
      prev.note = note;
    }}
  }}
  return Object.values(byId);
}}

function activeImpacts(name) {{
  const rank = {{ modified: 3, created: 2, touches: 1 }};
  const byId = {{}};
  for (const [key, step] of Object.entries(DATA.views.steps || {{}})) {{
    if (key.indexOf(name + "/") !== 0) continue;
    for (const link of step.architecture_links || []) {{
      const id = String(link.ref_id || "").replace(/^arch\\//, "");
      if (!id) continue;
      const prev = byId[id];
      const note = link.note || "";
      if (!prev || (rank[link.action] || 0) > (rank[prev.action] || 0)) {{
        byId[id] = {{ id: id, action: link.action || "modified", note: note }};
      }} else if ((rank[link.action] || 0) === (rank[prev.action] || 0) && note && !prev.note) {{
        prev.note = note;
      }}
    }}
  }}
  return Object.values(byId).filter(impact => impact.action === "created" || impact.action === "modified");
}}

function relatedHistory(impacts, options) {{
  options = options || {{}};
  const minShared = options.minShared == null ? 1 : options.minShared;
  const excludeSlug = options.excludeSlug || "";
  const ids = impacts.map(impact => impact.id);
  const slugs = [];
  for (const [slug, entry] of Object.entries(DATA.history_entries || {{}})) {{
    if (slug === excludeSlug) continue;
    let shared = 0;
    const seen = {{}};
    for (const impact of entry.arch_impacts || []) {{
      const id = String(impact.ref_id || "").replace(/^arch\\//, "");
      if (!id || seen[id] || ids.indexOf(id) === -1) continue;
      seen[id] = true;
      shared += 1;
    }}
    if (shared >= minShared) slugs.push(slug);
  }}
  return slugs;
}}

function sharedModuleLabels(impacts, relatedSlug) {{
  const ids = new Set(impacts.map(impact => impact.id));
  const entry = DATA.history_entries[relatedSlug] || {{}};
  const names = [];
  for (const impact of entry.arch_impacts || []) {{
    const id = String(impact.ref_id || "").replace(/^arch\\//, "");
    if (id && ids.has(id)) names.push(archTitle(id));
  }}
  return names;
}}

function collectPrItems(keys) {{
  const items = [];
  const seen = {{}};
  (keys || []).forEach(key => {{
    if (!key.startsWith("history:")) return;
    const slug = key.slice("history:".length);
    const entry = DATA.history_entries[slug];
    if (!entry || !entry.pr_ref_id) return;
    const r = DATA.refs[entry.pr_ref_id];
    if (!r) return;
    const dedupe = r.route || entry.pr_ref_id;
    if (seen[dedupe]) return;
    seen[dedupe] = true;
    items.push({{
      ref_id: entry.pr_ref_id,
      label: r.label,
      href: r.route,
      source: timelineTitle(slug),
    }});
  }});
  return items;
}}

function fillPrSlot(board, items) {{
  const body = slotBody(board, "prs");
  const zone = board.querySelector('.zone[data-slot="prs"]');
  if (!body || !zone) return;
  if (!(items || []).length) {{
    zone.hidden = true;
    return;
  }}
  zone.hidden = false;
  const list = el("div", {{ className: "pr-list" }});
  items.forEach(item => {{
    const row = el("div", {{ className: "pr-item" }});
    row.appendChild(ref(item.ref_id));
    row.appendChild(el("span", {{ className: "muted", textContent: item.source }}));
    list.appendChild(row);
  }});
  body.appendChild(list);
}}

function fillConnectionNotes(board, rows) {{
  const extras = board.querySelector('[data-extras="connections"]');
  if (!extras || !(rows || []).length) return;
  rows.forEach(row => {{
    if (!row.note && !row.forceNote) return;
    const note = connectionNoteText(row.note);
    const line = el("p", {{
      className: "connection-note-row" + (note.missing ? " is-missing" : ""),
    }});
    line.appendChild(el("strong", {{ textContent: row.title + " · " + relationLabel(row) + ": " }}));
    line.appendChild(document.createTextNode(note.text));
    extras.appendChild(line);
  }});
}}

function syncCardSelection(board, slug, activeName, moduleId) {{
  board.querySelectorAll(".arch-card").forEach(card => {{
    card.classList.toggle("selected", !!moduleId && card.dataset.id === moduleId);
    card.classList.remove("hot", "link", "dim", "modified", "touches", "created");
  }});
  board.querySelectorAll(".history-card").forEach(card => {{
    const on = !!slug && card.dataset.slug === slug;
    card.classList.toggle("selected", on);
    card.classList.remove("dim", "linked");
    if (on) enrichHistoryCard(card, slug, {{ omitPr: true }});
  }});
  board.querySelectorAll(".active-card").forEach(card => {{
    card.classList.toggle("selected", !!activeName && card.dataset.active === activeName);
    card.classList.remove("dim");
  }});
}}

function enrichHistoryCard(card, slug, options) {{
  if (!card || card.dataset.enriched === "1") return;
  options = options || {{}};
  const entry = DATA.history_entries[slug];
  if (!entry) return;
  const paragraphs = entry.body && entry.body.length ? entry.body : [];
  if (paragraphs.length) paragraphs.forEach(text => card.appendChild(markdownParagraph(text)));
  else {{
    const summaryList = bullets((DATA.timeline.find(item => item.slug === slug) || {{}}).summaries);
    if (summaryList) card.appendChild(summaryList);
  }}
  const chips = el("div", {{ className: "chip-row" }});
  if (entry.plan_ref_id) chips.appendChild(planToggle(entry.plan_ref_id));
  if (entry.updates_ref_id) chips.appendChild(ref(entry.updates_ref_id));
  // PR links live in the Pull requests dashboard section when focusing.
  if (entry.pr_ref_id && !options.omitPr) chips.appendChild(ref(entry.pr_ref_id));
  if (chips.childNodes.length) card.appendChild(chips);
  card.dataset.enriched = "1";
}}

function historyForArch(archId) {{
  const slugs = [];
  for (const [slug, entry] of Object.entries(DATA.history_entries || {{}})) {{
    for (const impact of entry.arch_impacts || []) {{
      const id = String(impact.ref_id || "").replace(/^arch\\//, "");
      if (id === archId) {{ slugs.push(slug); break; }}
    }}
  }}
  return slugs;
}}

function moduleNeighborEdges(moduleId) {{
  const byId = {{}};
  const prefer = {{ "depends-on": 3, "used-by": 3, follows: 2 }};
  const remember = row => {{
    const prev = byId[row.id];
    if (!prev || (prefer[row.relation] || 0) > (prefer[prev.relation] || 0)) {{
      byId[row.id] = row;
      return;
    }}
    if ((prefer[row.relation] || 0) === (prefer[prev.relation] || 0) && row.note && !prev.note) {{
      prev.note = row.note;
    }}
  }};
  for (const edge of (DATA.architecture.edges || [])) {{
    if (edge.relation !== "depends-on" && edge.relation !== "follows" && edge.relation !== "used-by") continue;
    if (edge.source === moduleId) {{
      remember({{
        id: edge.target,
        relation: edge.relation,
        direction: edge.relation === "used-by"
          ? "consumer"
          : (edge.relation === "follows" ? "follows" : "dependency"),
        note: edge.note || "",
      }});
    }} else if (edge.target === moduleId) {{
      let relation = edge.relation;
      let direction = "related";
      if (edge.relation === "depends-on") {{
        relation = "used-by";
        direction = "consumer";
      }} else if (edge.relation === "used-by") {{
        relation = "depends-on";
        direction = "dependency";
      }} else if (edge.relation === "follows") {{
        direction = "followed-by";
      }}
      remember({{
        id: edge.source,
        relation,
        direction,
        note: edge.note || "",
      }});
    }}
  }}
  return Object.values(byId);
}}

function moduleNeighbors(moduleId) {{
  return Array.from(new Set(moduleNeighborEdges(moduleId).map(row => row.id)));
}}

function timelineTitle(slug) {{
  const item = (DATA.timeline || []).find(row => row.slug === slug);
  if (item) return item.title;
  const entry = DATA.history_entries[slug];
  return entry ? entry.title : slug;
}}

function archTitle(archId) {{
  const node = (DATA.architecture.nodes || []).find(n => n.id === archId);
  if (node) return nodeLabel(node);
  const view = DATA.views.arch[archId];
  if (view) {{
    const r = DATA.refs[view.ref_id];
    if (r) return r.label;
  }}
  return archId.split("/").pop();
}}

function clearFocusDots(board) {{
  board.querySelectorAll(".focus-dot").forEach(node => node.remove());
}}

function focusDotShape(role) {{
  if (role === "selected" || role === "created" || role === "depends-on" || role === "dependency") return "shape-circle";
  if (role === "modified" || role === "used-by" || role === "consumer") return "shape-square";
  return "shape-diamond";
}}

function placeFocusDot(card, tone, role, filled) {{
  if (!card) return;
  card.appendChild(el("span", {{
    className: "focus-dot tone-" + tone + " " + focusDotShape(role) + (filled ? " is-filled" : " is-outline"),
    "aria-hidden": "true",
  }}));
}}

function relationLabel(item) {{
  if (item.roleLabel) return item.roleLabel;
  const action = String(item.action || item.relation || "").toLowerCase();
  const direction = String(item.direction || "").toLowerCase();
  if (action === "created") return "Created";
  if (action === "modified") return "Modified";
  if (action === "touches") return "Touched";
  if (action === "follows" || direction === "follows") return "Follows";
  if (action === "followed-by" || direction === "followed-by") return "Followed by";
  if (action === "depends-on" || direction === "dependency") return "Depends on";
  if (action === "used-by" || direction === "consumer") return "Used by";
  if (action === "history") return "Related update";
  return capitalize(action || "Related");
}}

function connectionNoteText(note) {{
  const text = String(note || "").trim();
  if (text) return {{ text, missing: false }};
  return {{ text: "No explanation was recorded.", missing: true }};
}}

function fillConnectionPanel(board, items) {{
  const panel = board.querySelector("#connection-panel");
  if (!panel) return;
  const list = panel.querySelector(".connection-list");
  list.innerHTML = "";
  if (!(items || []).length) {{
    panel.classList.remove("visible");
    return;
  }}
  panel.classList.add("visible");
  for (const item of items) {{
    const row = el("div", {{ className: "connection-item" }});
    row.appendChild(el("div", {{ className: "connection-name", textContent: item.title }}));
    row.appendChild(el("div", {{ className: "connection-role", textContent: relationLabel(item) }}));
    const note = connectionNoteText(item.note);
    row.appendChild(el("p", {{
      className: "connection-note" + (note.missing ? " is-missing" : ""),
      textContent: note.text,
    }}));
    list.appendChild(row);
  }}
}}

function fillRelatedRail(board, items) {{
  const rail = board.querySelector("#related-rail");
  if (!rail) return;
  const list = rail.querySelector(".rail-list");
  list.innerHTML = "";
  if (!(items || []).length) {{
    rail.classList.remove("visible");
    list.appendChild(el("p", {{ className: "rail-empty", textContent: "No related items." }}));
    return;
  }}
  rail.classList.add("visible");
  for (const item of items) {{
    const btn = el("button", {{
      className: "rail-item " + item.kind, type: "button",
    }});
    btn.appendChild(el("span", {{ className: "rail-title", textContent: item.title }}));
    btn.appendChild(el("span", {{ className: "rail-kind", textContent: item.kindLabel || item.kind }}));
    btn.onclick = event => {{
      event.preventDefault();
      event.stopPropagation();
      navigate(item.href);
    }};
    list.appendChild(btn);
  }}
}}

function capitalize(text) {{
  text = String(text || "");
  return text ? text[0].toUpperCase() + text.slice(1) : text;
}}

function setFocusStat(label) {{
  const node = document.getElementById("focusStat");
  if (node) node.textContent = label;
}}

function fillTopStats() {{
  const modules = document.getElementById("statModules");
  const history = document.getElementById("statHistory");
  if (modules) modules.textContent = String(((DATA.architecture || {{}}).nodes || []).length);
  if (history) history.textContent = String((DATA.timeline || []).length);
}}

function historyImpactRows(slug) {{
  const entry = DATA.history_entries[slug];
  if (!entry) return [];
  return (entry.arch_impacts || []).map(impact => ({{
    id: String(impact.ref_id || "").replace(/^arch\\//, ""),
    action: impact.action,
    note: impact.note || "",
    title: archTitle(String(impact.ref_id || "").replace(/^arch\\//, "")),
  }})).filter(row => row.id);
}}

function activeImpactRows(name) {{
  return activeImpacts(name).map(impact => ({{
    id: impact.id,
    action: impact.action,
    note: impact.note || "",
    title: archTitle(impact.id),
  }}));
}}

function appendChangesExtra(board, node) {{
  const extras = board.querySelector('[data-extras="changes"]');
  if (extras && node) extras.appendChild(node);
}}

function paintFocus(board) {{
  if (!board.isConnected) return;
  const first = measureCards(board);
  returnCardsToZones(board);
  resetCardChrome(board);
  const slug = board.dataset.slug || "";
  const activeName = board.dataset.active || "";
  const moduleId = board.dataset.module || "";
  const hint = board.querySelector("#floatHint");
  syncCardSelection(board, slug, activeName, moduleId);
  board.classList.add("is-focus");
  setClearFocusVisible(true);

  const keep = [];
  const connectionRows = [];
  let focusLabel = "focus";

  if (activeName) {{
    focusLabel = "active";
    const impacts = activeImpactRows(activeName);
    const related = relatedHistory(impacts).filter(s => DATA.history_entries[s]);
    const selectedKey = "active:" + activeName;
    keep.push(selectedKey);
    moveCardToSlot(board, selectedKey, "hero");
    const selectedWrap = board.querySelector('.float-card[data-key="' + CSS.escape(selectedKey) + '"]');
    if (selectedWrap) {{
      selectedWrap.classList.add("is-selected");
      placeFocusDot(selectedWrap.querySelector(".active-card"), "active", "selected", true);
    }}
    impacts.forEach(impact => {{
      const key = "arch:" + impact.id;
      keep.push(key);
      const wrap = moveCardToSlot(board, key, "connections");
      if (wrap) {{
        wrap.classList.add("is-related");
        const card = wrap.querySelector(".arch-card");
        if (card) {{
          card.classList.add(impact.action || "modified");
          card.appendChild(el("span", {{ className: "impact-tag", textContent: impact.action }}));
          placeFocusDot(card, "active", impact.action, false);
        }}
      }}
      connectionRows.push({{ title: impact.title, action: impact.action, note: impact.note, forceNote: true }});
    }});
    related.forEach(relatedSlug => {{
      const key = "history:" + relatedSlug;
      keep.push(key);
      const wrap = moveCardToSlot(board, key, "changes");
      if (wrap) {{
        wrap.classList.add("is-related");
        const card = wrap.querySelector(".history-card");
        if (card) {{
          card.classList.add("linked");
          placeFocusDot(card, "active", "history", false);
        }}
      }}
      const shared = sharedModuleLabels(impacts, relatedSlug);
      connectionRows.push({{
        title: timelineTitle(relatedSlug),
        roleLabel: "Shared module",
        note: shared.length ? ("Shares " + shared.join(", ")) : "",
        forceNote: true,
      }});
    }});
    const open = el("button", {{
      className: "open-full-link", type: "button", textContent: "Open plan steps",
    }});
    open.onclick = event => {{
      event.preventDefault();
      event.stopPropagation();
      navigate("#/plan/" + activeName);
    }};
    appendChangesExtra(board, open);
    const item = (DATA.active_work || []).find(row => row.name === activeName);
    if (item && item.plan_ref_id) {{
      const toggleHost = el("div", {{ className: "chip-row" }});
      toggleHost.appendChild(planToggle(item.plan_ref_id));
      appendChangesExtra(board, toggleHost);
    }}
    if (hint) hint.textContent = "Focused active work — modules stayed left, related updates on the right.";
  }} else if (slug) {{
    focusLabel = "history";
    const impacts = historyImpactRows(slug);
    const related = relatedHistory(impacts, {{ excludeSlug: slug }});
    const selectedKey = "history:" + slug;
    keep.push(selectedKey);
    moveCardToSlot(board, selectedKey, "hero");
    const selectedWrap = board.querySelector('.float-card[data-key="' + CSS.escape(selectedKey) + '"]');
    if (selectedWrap) {{
      selectedWrap.classList.add("is-selected");
      placeFocusDot(selectedWrap.querySelector(".history-card"), "history", "selected", true);
    }}
    impacts.forEach(impact => {{
      const key = "arch:" + impact.id;
      keep.push(key);
      const wrap = moveCardToSlot(board, key, "connections");
      if (wrap) {{
        wrap.classList.add("is-related");
        const card = wrap.querySelector(".arch-card");
        if (card) {{
          card.classList.add(impact.action || "modified");
          card.appendChild(el("span", {{ className: "impact-tag", textContent: impact.action }}));
          placeFocusDot(card, "history", impact.action, false);
        }}
      }}
      connectionRows.push({{ title: impact.title, action: impact.action, note: impact.note, forceNote: true }});
    }});
    related.forEach(relatedSlug => {{
      const key = "history:" + relatedSlug;
      keep.push(key);
      const wrap = moveCardToSlot(board, key, "changes");
      if (wrap) {{
        wrap.classList.add("is-related");
        const card = wrap.querySelector(".history-card");
        if (card) {{
          card.classList.add("linked");
          placeFocusDot(card, "history", "history", false);
        }}
      }}
      const shared = sharedModuleLabels(impacts, relatedSlug);
      connectionRows.push({{
        title: timelineTitle(relatedSlug),
        roleLabel: "Shared module",
        note: shared.length ? ("Shares " + shared.join(", ")) : "",
        forceNote: true,
      }});
    }});
    const entry = DATA.history_entries[slug];
    if (entry && entry.plan_ref_id) {{
      const toggleHost = el("div", {{ className: "chip-row" }});
      toggleHost.appendChild(planToggle(entry.plan_ref_id));
      appendChangesExtra(board, toggleHost);
    }}
    if (hint) hint.textContent = "Focused update — affected modules left, shared work right.";
  }} else if (moduleId) {{
    focusLabel = "module";
    const neighbors = moduleNeighborEdges(moduleId);
    const related = historyForArch(moduleId);
    const activeHits = (DATA.active_work || []).filter(item =>
      activeImpactRows(item.name).some(impact => impact.id === moduleId)
    );
    const selectedKey = "arch:" + moduleId;
    keep.push(selectedKey);
    moveCardToSlot(board, selectedKey, "hero");
    const selectedWrap = board.querySelector('.float-card[data-key="' + CSS.escape(selectedKey) + '"]');
    if (selectedWrap) {{
      selectedWrap.classList.add("is-selected");
      const card = selectedWrap.querySelector(".arch-card");
      if (card) {{
        card.classList.add("selected", "hot");
        placeFocusDot(card, "arch", "selected", true);
      }}
    }}
    neighbors.forEach(row => {{
      const key = "arch:" + row.id;
      keep.push(key);
      const wrap = moveCardToSlot(board, key, "connections");
      if (wrap) {{
        wrap.classList.add("is-related");
        const card = wrap.querySelector(".arch-card");
        if (card) {{
          card.classList.add("link");
          placeFocusDot(card, "arch", row.relation || "link", false);
        }}
      }}
      connectionRows.push({{
        title: archTitle(row.id),
        relation: row.relation,
        direction: row.direction,
        note: row.note,
        forceNote: true,
      }});
    }});
    related.forEach(relatedSlug => {{
      const key = "history:" + relatedSlug;
      keep.push(key);
      const wrap = moveCardToSlot(board, key, "changes");
      if (wrap) {{
        wrap.classList.add("is-related");
        const card = wrap.querySelector(".history-card");
        if (card) {{
          card.classList.add("linked");
          placeFocusDot(card, "arch", "history", false);
        }}
      }}
      const entry = DATA.history_entries[relatedSlug] || {{}};
      const impact = (entry.arch_impacts || []).find(item =>
        String(item.ref_id || "").replace(/^arch\\//, "") === moduleId
      );
      connectionRows.push({{
        title: timelineTitle(relatedSlug),
        roleLabel: "Related update",
        note: (impact && impact.note) || "",
        forceNote: true,
      }});
    }});
    activeHits.forEach(item => {{
      const key = "active:" + item.name;
      keep.push(key);
      const wrap = moveCardToSlot(board, key, "changes");
      if (wrap) wrap.classList.add("is-related");
    }});
    const open = el("button", {{
      className: "open-full-link", type: "button",
      textContent: "Open module details",
    }});
    open.onclick = event => {{
      event.preventDefault();
      event.stopPropagation();
      navigate("#/arch/" + moduleId);
    }};
    appendChangesExtra(board, open);
    if (hint) hint.textContent = "Focused module — connections stay in Architecture; work stays on the right.";
  }}

  hideUnrelatedCards(board, keep);
  board.querySelectorAll(".zone-surface").forEach(surface => {{
    surface.style.minHeight = "0";
  }});
  fillConnectionNotes(board, connectionRows);
  fillPrSlot(board, collectPrItems(keep.concat(slug ? ["history:" + slug] : [])));
  setFocusStat(focusLabel);
  requestAnimationFrame(() => playFlip(board, first));
}}

function renderHistoryEntry(root, slug) {{
  const entry = DATA.history_entries[slug];
  if (!entry) {{ renderNotFound(root); return; }}
  setBreadcrumb([
    {{ label: "Timeline", href: "#/" }},
    {{ label: entry.title }},
  ]);
  const sec = el("section");
  const hdr = el("div", {{ className: "detail-header page-head" }});
  const left = el("div");
  left.appendChild(el("h2", {{ textContent: entry.title }}));
  const meta = el("div", {{ className: "card-meta" }});
  meta.appendChild(el("span", {{ className: "muted", textContent: entry.date }}));
  if (entry.status) meta.appendChild(badge(entry.status));
  if (entry.merge) meta.appendChild(el("span", {{ className: "muted", textContent: entry.merge }}));
  left.appendChild(meta);
  const links = el("div", {{ className: "chip-row" }});
  if (entry.plan_ref_id) links.appendChild(ref(entry.plan_ref_id));
  if (entry.updates_ref_id) links.appendChild(ref(entry.updates_ref_id));
  if (entry.pr_ref_id) links.appendChild(ref(entry.pr_ref_id));
  left.appendChild(links);
  hdr.appendChild(left);
  hdr.appendChild(el("a", {{
    className: "open-editor", href: editorHref(entry.path), textContent: "Open in editor",
  }}));
  sec.appendChild(hdr);

  if (entry.body && entry.body.length) {{
    entry.body.forEach(p => sec.appendChild(markdownParagraph(p)));
  }} else {{
    sec.appendChild(el("h3", {{ textContent: "What changed" }}));
    sec.appendChild(bullets(entry.what_changed));
    sec.appendChild(el("h3", {{ textContent: "User impact" }}));
    sec.appendChild(bullets(entry.user_impact));
  }}

  sec.appendChild(el("h3", {{ textContent: "Architecture" }}));
  const impacts = el("div", {{ className: "stack" }});
  for (const impact of entry.arch_impacts || []) {{
    const row = el("div", {{ className: "board-card" }});
    row.appendChild(el("span", {{ className: "kind", textContent: impact.action }}));
    const line = el("div", {{ className: "chip-row" }});
    line.appendChild(ref(impact.ref_id));
    row.appendChild(line);
    if (impact.note) row.appendChild(el("p", {{ className: "muted", textContent: impact.note }}));
    impacts.appendChild(row);
  }}
  sec.appendChild(impacts);

  if (entry.follow_ups && entry.follow_ups.length) {{
    sec.appendChild(el("h3", {{ textContent: "Follow-ups" }}));
    sec.appendChild(bullets(entry.follow_ups));
  }}

  const evCount = (entry.evidence || []).length;
  if (evCount) {{
    const det = el("details");
    det.appendChild(el("summary", {{ textContent: "Evidence (" + evCount + " links)" }}));
    const ul = el("ul", {{ className: "compact" }});
    for (const ev of entry.evidence) {{
      const li = el("li");
      li.appendChild(ref(ev.ref_id));
      if (ev.note) li.appendChild(el("span", {{ className: "muted", textContent: " — " + ev.note }}));
      ul.appendChild(li);
    }}
    det.appendChild(ul);
    sec.appendChild(det);
  }}
  root.appendChild(sec);
}}

function renderPlan(root, planName) {{
  const plan = DATA.views.plans[planName];
  if (!plan) {{ renderNotFound(root); return; }}
  setBreadcrumb([
    {{ label: "Timeline", href: "#/" }},
    {{ label: planName }},
  ]);
  const sec = el("section");
  const hdr = el("div", {{ className: "page-head card-meta" }});
  hdr.appendChild(el("h2", {{ textContent: planName }}));
  hdr.appendChild(badge(plan.phase));
  if (plan.verify_status) hdr.appendChild(badge(plan.verify_status));
  sec.appendChild(hdr);
  sec.appendChild(renderInlinePlanSteps(planName));
  root.appendChild(sec);
}}

function displayStep(stepId) {{
  const number = Number(stepId);
  return "Step " + (Number.isFinite(number) ? String(number) : stepId);
}}

function umlBox(name, stereo, note) {{
  const box = el("div", {{ className: "uml-box" }});
  if (stereo) box.appendChild(el("div", {{ className: "stereo", textContent: "«" + stereo + "»" }}));
  box.appendChild(el("div", {{ className: "uname", textContent: name }}));
  if (note) box.appendChild(el("div", {{ className: "uml-note", textContent: note }}));
  return box;
}}

function umlArrow(label) {{
  const edge = el("div", {{ className: "uml-edge" }});
  edge.appendChild(el("span", {{ className: "uml-line" }}));
  if (label) edge.appendChild(el("span", {{ className: "uml-label", textContent: "«" + label + "»" }}));
  edge.appendChild(el("span", {{ className: "uml-line" }}));
  edge.appendChild(el("span", {{ className: "uml-head" }}));
  return edge;
}}

function moduleStereo(nodeId) {{
  const node = (DATA.architecture.nodes || []).find(n => n.id === nodeId);
  if (!node) return "";
  if (node.type === "standard" || node.type === "pattern") return node.type;
  if (node.layer) return node.layer;
  return node.type || "";
}}

function graphModuleBox(nodeId) {{
  const box = el("button", {{ className: "uml-box", type: "button" }});
  const stereo = moduleStereo(nodeId);
  if (stereo) box.appendChild(el("div", {{ className: "stereo", textContent: "«" + stereo + "»" }}));
  box.appendChild(el("div", {{ className: "uname", textContent: archTitle(nodeId) }}));
  box.onclick = event => {{
    event.preventDefault();
    event.stopPropagation();
    navigate("#/module/" + nodeId);
  }};
  return box;
}}

function dependencyGraphRows() {{
  const edges = (DATA.architecture && DATA.architecture.edges) || [];
  const nodes = (DATA.architecture && DATA.architecture.nodes) || [];
  const nodeOrder = nodes.map(node => node.id);
  const dependsPairs = new Set();
  edges.forEach(edge => {{
    if (edge.relation === "depends-on") dependsPairs.add(edge.source + "→" + edge.target);
  }});
  const groups = {{
    "Depends on": [],
    Follows: [],
    "Used by": [],
  }};
  edges.forEach(edge => {{
    if (edge.relation === "depends-on") {{
      groups["Depends on"].push(edge);
      return;
    }}
    if (edge.relation === "follows") {{
      groups.Follows.push(edge);
      return;
    }}
    if (edge.relation === "used-by") {{
      // Skip mirror of an existing depends-on edge.
      if (dependsPairs.has(edge.target + "→" + edge.source)) return;
      groups["Used by"].push(edge);
    }}
  }});
  const orderKey = id => {{
    const index = nodeOrder.indexOf(id);
    return index < 0 ? 999 : index;
  }};
  Object.keys(groups).forEach(label => {{
    groups[label].sort((a, b) => {{
      const src = orderKey(a.source) - orderKey(b.source);
      if (src) return src;
      return orderKey(a.target) - orderKey(b.target);
    }});
  }});
  return groups;
}}

function renderDependencyGraph() {{
  const panel = el("div", {{ className: "dependency-graph" }});
  const groups = dependencyGraphRows();
  let rows = 0;
  Object.keys(groups).forEach(label => {{
    const edges = groups[label];
    if (!edges.length) return;
    const group = el("div", {{ className: "graph-group" }});
    group.appendChild(el("div", {{ className: "graph-group-label", textContent: label }}));
    const list = el("div", {{ className: "graph-rows" }});
    edges.forEach(edge => {{
      rows += 1;
      const row = el("div", {{ className: "graph-row" }});
      row.appendChild(graphModuleBox(edge.source));
      row.appendChild(umlArrow(edge.relation));
      row.appendChild(graphModuleBox(edge.target));
      const note = connectionNoteText(edge.note);
      row.appendChild(el("p", {{
        className: "graph-note" + (note.missing ? " is-missing" : ""),
        textContent: note.missing ? "" : note.text,
      }}));
      list.appendChild(row);
    }});
    group.appendChild(list);
    panel.appendChild(group);
  }});
  if (!rows) {{
    panel.appendChild(el("p", {{
      className: "muted",
      textContent: "No dependency or connection edges recorded yet.",
    }}));
  }}
  return panel;
}}

function renderImpactDiagram(step, stepId) {{
  const flows = step.impact_flows || [];
  const links = step.architecture_links || [];
  if (!flows.length && !links.length) return null;
  const panel = el("div", {{ className: "uml" }});
  if (flows.length) {{
    panel.appendChild(el("div", {{ className: "uml-caption", textContent: "Flow" }}));
    for (const flow of flows) {{
      const row = el("div", {{ className: "uml-row" }});
      row.appendChild(umlBox(flow.from));
      row.appendChild(umlArrow(""));
      row.appendChild(umlBox(flow.to));
      panel.appendChild(row);
    }}
  }}
  if (links.length) {{
    for (const link of links) {{
      const row = el("div", {{ className: "uml-link" }});
      row.appendChild(el("div", {{ className: "uml-action", textContent: link.action }}));
      const pointer = el("div", {{ className: "uml-edge uml-pointer" }});
      pointer.appendChild(el("span", {{ className: "uml-line" }}));
      pointer.appendChild(el("span", {{ className: "uml-head" }}));
      row.appendChild(pointer);
      const target = DATA.refs[link.ref_id];
      const cell = el("div");
      const box = el("button", {{ className: "uml-box", type: "button" }});
      box.appendChild(el("div", {{ className: "uname", textContent: target ? target.label : link.ref_id }}));
      if (target && target.route) box.onclick = () => navigate(target.route);
      cell.appendChild(box);
      const rawNote = (link.note || "").replace(/`/g, "");
      const note = rawNote.length > 90 ? rawNote.slice(0, 87) + "…" : rawNote;
      if (note) cell.appendChild(el("div", {{ className: "uml-note", textContent: note }}));
      row.appendChild(cell);
      panel.appendChild(row);
    }}
  }}
  return panel;
}}

function trimChangeText(text) {{
  return text.replace(/^\\s+|\\s+$/g, "").replace(/\\s{{2,}}/g, " ");
}}

function parseChange(segments) {{
  const parts = (segments || []).map(seg => ({{ ...seg }}));
  if (parts[0] && parts[0].type === "text") {{
    parts[0].text = parts[0].text.replace(/^\\d{{4}}-\\d{{2}}-\\d{{2}}\\s+—\\s+/, "");
  }}
  let stepId = "";
  let sourceRef = "";
  for (const part of parts) {{
    if (!sourceRef && part.type === "ref" && /^plan-artifact\\//.test(part.ref_id)) sourceRef = part.ref_id;
    if (!stepId && part.type === "text") {{
      const match = part.text.match(/Step-(\\d+)/i);
      if (match) {{
        stepId = match[1];
        part.text = part.text.replace(/\\s*Step-\\d+\\s*(?:—|-|–)?\\s*/i, " ");
      }}
    }}
  }}
  const body = parts.filter(part => {{
    if (part.type === "ref" && part.ref_id === sourceRef) return false;
    if (part.type === "text") part.text = trimChangeText(part.text);
    return part.type === "ref" || part.type === "code" || part.text;
  }});
  return {{ stepId, sourceRef, body }};
}}

function stepPill(stepId, sourceRef) {{
  const plan = (sourceRef || "").split("/")[1] || "";
  const padded = stepId.padStart(3, "0");
  const label = "Step " + padded;
  const key = plan + "/" + padded;
  const canOpen = plan && DATA.views.steps && DATA.views.steps[key];
  const pill = el(canOpen ? "button" : "span", {{ className: "step-pill", textContent: label }});
  if (canOpen) {{
    pill.type = "button";
    pill.onclick = e => {{ e.stopPropagation(); navigate("#/step/" + plan + "/" + padded); }};
  }}
  return pill;
}}

function renderChangeLog(entries) {{
  const parsed = entries.map(parseChange);
  const groups = [];
  const bySource = {{}};
  for (const item of parsed) {{
    const key = item.sourceRef || "";
    if (!bySource[key]) {{
      bySource[key] = {{ sourceRef: item.sourceRef, items: [] }};
      groups.push(bySource[key]);
    }}
    bySource[key].items.push(item);
  }}
  const wrap = el("div");
  for (const group of groups) {{
    const block = el("div", {{ className: "change-group" }});
    if (group.sourceRef) {{
      const source = el("div", {{ className: "chip-row" }});
      source.appendChild(ref(group.sourceRef));
      block.appendChild(source);
    }}
    const steps = group.items.filter(item => item.stepId).sort((a, b) => Number(a.stepId) - Number(b.stepId));
    const notes = group.items.filter(item => !item.stepId);
    const list = el("div", {{ className: "change-steps" }});
    for (const item of steps.concat(notes)) {{
      const row = el("div", {{ className: "change-step" + (item.stepId ? "" : " note") }});
      if (item.stepId) row.appendChild(stepPill(item.stepId, group.sourceRef));
      const copy = el("div", {{ className: "step-copy" }});
      renderInline(copy, item.body);
      row.appendChild(copy);
      list.appendChild(row);
    }}
    block.appendChild(list);
    wrap.appendChild(block);
  }}
  return wrap;
}}

function renderStep(root, planName, stepId) {{
  const key = stepKey(planName, stepId);
  const step = DATA.views.steps[key];
  if (!step) {{ renderNotFound(root); return; }}
  const plan = DATA.views.plans[planName] || {{ steps: [] }};
  const planStep = (plan.steps || []).find(s => stepKey(planName, s.id) === key) || {{
    id: step.step_id || stepId,
    title: step.title,
    logged: !!(step.summary && step.summary.length) || !!(step.timestamp),
    goal: step.goal || "",
    done_criteria: step.done_criteria || [],
  }};
  setBreadcrumb([
    {{ label: "Timeline", href: "#/" }},
    {{ label: planName, href: "#/plan/" + planName }},
    {{ label: displayStep(stepId) }},
  ]);
  const sec = el("section");
  const head = el("div", {{ className: "page-head" }});
  head.appendChild(el("h2", {{ textContent: displayStep(stepId) + ": " + step.title }}));
  const meta = el("p", {{
    className: "kind-line",
    textContent: (planStep.logged ? "Logged" : "Planned") + (step.timestamp ? " · " + step.timestamp : ""),
  }});
  head.appendChild(meta);
  sec.appendChild(head);
  sec.appendChild(renderStepPanel(planName, planStep, key, {{ compact: false }}));
  root.appendChild(sec);
}}

function renderArch(root, archId) {{
  const obj = DATA.views.arch[archId];
  if (!obj) {{ renderNotFound(root); return; }}
  const archRef = DATA.refs[obj.ref_id];
  const archName = (archRef && archRef.label) || obj.id.split("/").pop();
  setBreadcrumb([
    {{ label: "Timeline", href: "#/" }},
    {{ label: archName }},
  ]);
  const sec = el("section");
  const head = el("div", {{ className: "page-head" }});
  head.appendChild(el("h2", {{
    className: "tone-arch", textContent: archName,
  }}));
  head.appendChild(el("p", {{ className: "kind-line",
    textContent: obj.type + " · " + obj.status + (obj.layer ? " · " + obj.layer : "") }}));
  sec.appendChild(head);
  const responsibility = el("div", {{ className: "prose" }});
  renderBlocks(responsibility, obj.responsibility);
  sec.appendChild(responsibility);
  if (obj.change_log && obj.change_log.length) {{
    sec.appendChild(el("h3", {{ textContent: "Recent changes" }}));
    sec.appendChild(renderChangeLog(obj.change_log));
  }}
  root.appendChild(sec);
}}

function renderFile(root, fileKey) {{
  const view = DATA.views.files[fileKey];
  if (!view) {{
    const refObj = Object.values(DATA.refs).find(r => r.id === "file/" + fileKey);
    if (refObj) {{
      setBreadcrumb([{{ label: "Timeline", href: "#/" }}, {{ label: refObj.label }}]);
      root.appendChild(el("section", {{}}, [
        el("p", {{ textContent: refObj.label }}),
        el("a", {{ href: editorHref(refObj.path), textContent: "Open in editor" }}),
      ]));
      return;
    }}
    renderNotFound(root); return;
  }}
  setBreadcrumb([{{ label: "Timeline", href: "#/" }}, {{ label: view.title }}]);
  const sec = el("section");
  const head = el("div", {{ className: "page-head" }});
  head.appendChild(el("h2", {{ textContent: view.title }}));
  sec.appendChild(head);
  for (const s of view.sections || []) {{
    sec.appendChild(el("h3", {{ textContent: s.heading }}));
    sec.appendChild(bullets(s.bullets));
  }}
  sec.appendChild(el("a", {{ href: editorHref(view.path), textContent: "Open in editor", className: "open-editor" }}));
  root.appendChild(sec);
}}

function renderNotFound(root) {{
  setBreadcrumb([{{ label: "Timeline", href: "#/" }}, {{ label: "Not found" }}]);
  root.appendChild(el("section", {{}}, [
    el("p", {{ textContent: "Page not found." }}),
    el("a", {{ href: "#/", textContent: "Back to timeline" }}),
  ]));
}}

function isBoardRoute(parts) {{
  if (!parts.length) return true;
  return parts[0] === "history" || parts[0] === "active" || parts[0] === "module";
}}

function route() {{
  const app = document.getElementById("app");
  const {{ parts }} = parseRoute();
  if (isBoardRoute(parts)) {{
    if (!parts.length) {{ renderBoard(app, ""); return; }}
    if (parts[0] === "history" && parts[1]) {{ renderBoard(app, decodeURIComponent(parts[1])); return; }}
    if (parts[0] === "active" && parts[1]) {{ renderBoard(app, "", decodeURIComponent(parts[1])); return; }}
    if (parts[0] === "module" && parts[1]) {{
      renderBoard(app, "", "", decodeURIComponent(parts.slice(1).join("/"))); return;
    }}
  }}
  BOARD = null;
  app.innerHTML = "";
  setFocusStat("idle");
  setClearFocusVisible(false);
  if (parts[0] === "plan" && parts[1]) {{ renderPlan(app, parts[1]); return; }}
  if (parts[0] === "step" && parts[1] && parts[2]) {{ renderStep(app, parts[1], parts[2]); return; }}
  if (parts[0] === "arch" && parts[1]) {{
    renderArch(app, parts.slice(1).join("/")); return;
  }}
  if (parts[0] === "file" && parts[1]) {{
    renderFile(app, parts.slice(1).join("--")); return;
  }}
  renderNotFound(app);
}}

document.getElementById("clearFocus").onclick = () => navigate("#/");
window.addEventListener("keydown", event => {{
  if (event.key !== "Escape") return;
  const {{ parts }} = parseRoute();
  if (!isBoardRoute(parts) || !parts.length) return;
  event.preventDefault();
  navigate("#/");
}});
window.addEventListener("hashchange", route);
fillTopStats();
route();
</script>
</body>
</html>"""


def resolve_bindify_root(explicit: Path | None) -> Path:
    if explicit is not None:
        return explicit.resolve()
    parent = Path(__file__).resolve().parent.parent
    if (parent / "history").is_dir() or (parent / "architecture").is_dir():
        return parent
    raise SystemExit(
        "Pass --bindify-root pointing at the tracking folder (.bindify/ or bindify/)."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Bindify history-first dashboard")
    parser.add_argument("--bindify-root", type=Path, default=None)
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--no-open", action="store_true")
    args = parser.parse_args()

    bindify_root = resolve_bindify_root(args.bindify_root)
    output = args.output or bindify_root / "overview.html"

    data = scan_bindify(bindify_root)
    # The page resolves DATA paths against its own URL; tell it where the
    # tracking root sits relative to it ("." for the default output path).
    data["root_from_page"] = os.path.relpath(
        bindify_root, output.resolve().parent
    ).replace(os.sep, "/")
    output.write_text(render_html(data), encoding="utf-8")
    print(f"Wrote {output}")
    print(f"  History entries: {len(data['timeline'])}")
    print(f"  Active work: {len(data['active_work'])}")
    print(f"  Refs: {len(data['refs'])}")

    if not args.no_open:
        webbrowser.open(output.as_uri())


if __name__ == "__main__":
    main()
