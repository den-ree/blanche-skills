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

/* Board: architecture | history on top, dependencies under — content-sized, no stretch */
.split-board {{
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(280px, .85fr);
  grid-template-rows: auto auto;
  border: 1px solid var(--frame); background: var(--panel);
  border-radius: calc(var(--radius) + 2px); overflow: visible;
}}
.split-board.is-focus {{ border-color: var(--frame-strong); }}
.split-arch, .split-history {{
  padding: .85rem .9rem 1rem; min-width: 0; align-self: start;
}}
.split-arch {{ grid-column: 1; grid-row: 1; border-right: 1px solid var(--frame); }}
.split-history {{ grid-column: 2; grid-row: 1; }}
.split-graph {{
  grid-column: 1 / -1; grid-row: 2;
  padding: .85rem .9rem 1rem; min-width: 0;
  border-top: 1px solid var(--frame);
  background: var(--surface-2);
}}
.pane-title {{ margin: 0 0 .7rem; font-size: .85rem; font-weight: 700; color: var(--text); }}
.home-band {{ margin-top: .85rem; }}
.stack {{ display: flex; flex-direction: column; gap: .45rem; }}
.graph-stage {{ position: relative; min-height: 8rem; }}
.graph-idle, .graph-focus {{
  transition: opacity .24s ease, transform .24s ease;
}}
.graph-focus {{
  position: absolute; inset: 0; opacity: 0; transform: translateY(8px) scale(.985);
  pointer-events: none;
}}
.graph-stage.is-focused .graph-idle {{
  opacity: 0; transform: translateY(-6px) scale(.985); pointer-events: none;
  position: absolute; inset: 0;
}}
.graph-stage.is-focused .graph-focus {{
  position: relative; inset: auto; opacity: 1; transform: none; pointer-events: auto;
}}
.map-surface {{
  position: relative; min-height: 7rem; padding: .15rem 0 .2rem;
}}
.map-edges {{
  position: absolute; inset: 0; width: 100%; height: 100%;
  pointer-events: none; overflow: visible;
}}
.map-edges path {{ fill: none; stroke: #94a3b8; stroke-width: 1.4; }}
.map-edges .edge-label, .map-edges .edge-note {{
  fill: var(--muted); font-size: 10px; font-family: var(--font-ui);
}}
.map-node {{
  appearance: none; font: inherit; color: inherit; text-align: left; cursor: pointer;
  position: relative; z-index: 1;
  min-width: 118px; max-width: 180px; padding: .45rem .55rem .4rem;
  background: #fff; border: 1px solid var(--frame); border-radius: var(--radius-sm);
}}
.map-node:hover {{ border-color: var(--frame-strong); background: var(--surface); }}
.map-node .name {{ display: block; font-size: .86rem; font-weight: 650; line-height: 1.25; }}
.map-node .kind {{ display: block; margin-top: .15rem; font-size: .66rem; color: var(--muted-2); }}
.map-node.is-hot {{ border-color: var(--arch); background: var(--arch-soft); }}
.map-node.is-link {{ border-color: #93c5fd; }}
.map-node.is-dim {{ opacity: .34; }}
.map-layer {{ margin-top: 1.35rem; }}
.map-layer:first-of-type {{ margin-top: .2rem; }}
.map-layer-label {{ font-size: .7rem; color: var(--muted); margin: 0 0 .45rem; }}
.map-nodes {{
  display: flex; flex-wrap: wrap; justify-content: space-evenly; gap: .85rem 1.6rem;
  position: relative; z-index: 1; padding: .15rem .4rem;
}}
.map-edges path.is-hot {{ stroke: var(--arch); stroke-width: 1.8; }}
.map-edges path.is-dim {{ opacity: .18; }}
.focus-diagram {{
  position: relative; min-height: 12rem; padding: 1.1rem .4rem 1.6rem; overflow: visible;
}}
.focus-edge-label {{
  position: absolute; z-index: 2; transform: translate(-50%, -50%);
  max-width: 8rem; padding: 0 .28rem;
  background: var(--surface-2); border: 0; border-radius: 0;
  font-size: .7rem; font-weight: 650; color: var(--muted); text-align: center;
  pointer-events: none; line-height: 1.25;
  text-transform: lowercase;
}}
.focus-diagram .map-edges path.tone-touched {{ stroke: #b45309; }}
.focus-diagram .map-edges path.tone-modified {{ stroke: var(--arch); }}
.focus-diagram .map-edges path.tone-created {{ stroke: var(--select); }}
.focus-edge-label.tone-touched {{ color: #b45309; }}
.focus-edge-label.tone-modified {{ color: var(--arch); }}
.focus-edge-label.tone-created {{ color: var(--select); }}
.focus-cols {{
  position: relative; z-index: 3;
  display: grid; justify-content: center; align-items: center;
  gap: 1.6rem 5.5rem;
}}
.focus-cols.cols-3 {{
  grid-template-columns: minmax(170px, 250px) minmax(180px, 260px) minmax(170px, 250px);
}}
.focus-cols.cols-2 {{
  grid-template-columns: minmax(190px, 270px) minmax(190px, 270px);
}}
.focus-col {{ display: flex; flex-direction: column; gap: .7rem; min-width: 0; }}
.focus-col.center {{ align-items: center; }}
.focus-node {{
  appearance: none; font: inherit; color: inherit; text-align: left; cursor: pointer;
  position: relative; z-index: 3;
  width: 100%; max-width: 260px; padding: .55rem .65rem .5rem;
  background: #fff; border: 1px solid var(--frame); border-radius: var(--radius-sm);
}}
.focus-node.is-selected {{
  border-color: var(--arch); background: var(--arch-soft);
}}
.focus-node.kind-history.is-selected {{
  border-color: var(--select); background: var(--select-soft);
}}
.focus-node.kind-active.is-selected {{
  border-color: var(--active); background: var(--active-soft);
}}
.focus-node-name {{ display: block; font-size: .9rem; font-weight: 650; line-height: 1.25; }}
.focus-node-note {{ display: block; margin-top: .28rem; font-size: .74rem; font-weight: 450; color: var(--muted); line-height: 1.35; }}
.focus-node-note.tone-touched {{ color: #b45309; }}
.focus-node-note.tone-modified {{ color: var(--arch); }}
.focus-node-note.tone-created {{ color: var(--select); }}
.focus-empty {{ margin: .7rem 0 0; font-size: .8rem; color: var(--muted); }}
@media (max-width: 900px) {{
  .focus-cols, .focus-cols.cols-2, .focus-cols.cols-3 {{ grid-template-columns: 1fr; gap: 3.2rem; }}
  .focus-col.center {{ align-items: stretch; }}
  .focus-node {{ max-width: none; }}
  .map-nodes {{ justify-content: flex-start; }}
}}

/* Architecture */
.arch-system {{ display: flex; flex-wrap: wrap; gap: .45rem; }}
.layer-band {{ margin-top: .75rem; padding-top: .65rem; border-top: 1px solid var(--frame); }}
.arch-nested > .layer-band:first-child {{ margin-top: 0; padding-top: 0; border-top: none; }}
.layer-label {{ font-size: .72rem; color: var(--muted); margin: 0 0 .4rem; }}
.layer-nodes, .standards-nodes {{ display: flex; flex-wrap: wrap; gap: .45rem; }}
.arch-card {{
  appearance: none; font: inherit; color: inherit; text-align: left; cursor: pointer;
  min-width: 132px; max-width: 200px; padding: .55rem .6rem .5rem;
  background: var(--surface); border: 1px solid var(--frame); border-radius: var(--radius-sm);
  transition: border-color .15s ease, background .15s ease, box-shadow .15s ease;
}}
.arch-card:hover {{ border-color: var(--frame-strong); background: var(--surface-2); }}
.arch-card .name {{ display: block; font-size: .95rem; font-weight: 650; color: var(--text); line-height: 1.25; }}
.arch-card .kind {{ display: block; margin-top: .22rem; font-size: .68rem; font-weight: 500; color: var(--muted-2); }}
.arch-card.system {{ min-width: 180px; border-color: var(--frame-strong); }}
.arch-card.link, .arch-card.modified, .arch-card.created, .arch-card.touches {{
  border-color: var(--arch); background: var(--arch-soft);
}}
.arch-card.selected, .arch-card.hot {{
  border-color: var(--arch); background: var(--arch-soft);
}}
.arch-card.dim, .history-card.dim, .active-card.dim {{ opacity: .42; }}
.arch-card, .history-card, .active-card, .layer-band, .home-band {{
  overflow: hidden;
  transition: opacity .18s ease, transform .18s ease, max-height .26s ease, margin .26s ease, padding .26s ease, border-color .15s ease, background .15s ease, border-width .26s ease;
}}
.arch-card.is-gone, .history-card.is-gone, .active-card.is-gone, .layer-band.is-gone, .home-band.is-gone {{
  opacity: 0; max-height: 0; margin: 0; padding-top: 0; padding-bottom: 0;
  border-width: 0; overflow: hidden; pointer-events: none; transform: translateY(-4px);
}}
.history-detail {{ display: none; }}
.history-card.selected .history-detail {{ display: block; }}
.arch-hint {{ margin: .85rem 0 0; font-size: .75rem; color: var(--muted); }}

/* History + active cards */
.history-card, .active-card {{
  border: 1px solid var(--frame); padding: .7rem .75rem .6rem; background: var(--surface);
  cursor: pointer; border-radius: var(--radius); text-align: left; width: 100%;
  transition: border-color .15s ease, background .15s ease, box-shadow .15s ease;
}}
.history-card:hover, .active-card:hover {{ border-color: var(--frame-strong); background: var(--surface-2); }}
.history-card.linked {{ border-color: var(--select); background: var(--select-soft); }}
.history-card.selected {{ border-color: var(--select); background: var(--select-soft); }}
.active-card.selected {{ border-color: var(--active); background: var(--active-soft); }}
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

@media (max-width: 900px) {{
  .split-board {{ grid-template-columns: 1fr; grid-template-rows: auto; }}
  .split-arch {{
    grid-column: 1; grid-row: auto; border-right: none; border-bottom: 1px solid var(--frame);
  }}
  .split-history {{ grid-column: 1; grid-row: auto; }}
  .split-graph {{ grid-column: 1; grid-row: auto; }}
  .topbar {{ flex-direction: column; align-items: flex-start; }}
  .top-actions, .top-stats {{ text-align: left; align-items: flex-start; }}
}}
@media (prefers-reduced-motion: reduce) {{
  .arch-card, .history-card, .active-card, .layer-band, .home-band,
  .graph-idle, .graph-focus {{
    transition: none !important;
  }}
  .arch-card.is-gone, .history-card.is-gone, .active-card.is-gone, .layer-band.is-gone, .home-band.is-gone {{
    transform: none;
  }}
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
  const detail = el("div", {{ className: "history-detail" }});
  const entry = DATA.history_entries[item.slug];
  const paragraphs = entry && entry.body && entry.body.length ? entry.body : [];
  if (paragraphs.length) paragraphs.forEach(text => detail.appendChild(markdownParagraph(text)));
  else {{
    const summaryList = bullets(item.summaries);
    if (summaryList) detail.appendChild(summaryList);
  }}
  const chips = el("div", {{ className: "chip-row" }});
  if (entry && entry.plan_ref_id) chips.appendChild(planToggle(entry.plan_ref_id));
  if (entry && entry.updates_ref_id) chips.appendChild(ref(entry.updates_ref_id));
  if (entry && entry.pr_ref_id) chips.appendChild(ref(entry.pr_ref_id));
  if (chips.childNodes.length) detail.appendChild(chips);
  card.appendChild(detail);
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

function renderBoard(root, slug, activeName, moduleId) {{
  slug = slug || "";
  activeName = activeName || "";
  moduleId = moduleId || "";
  const entry = slug ? DATA.history_entries[slug] : null;
  if (slug && !entry) {{ renderNotFound(root); return; }}
  const activeItem = activeName
    ? (DATA.active_work || []).find(item => item.name === activeName)
    : null;
  if (activeName && !activeItem) {{ renderNotFound(root); return; }}
  if (moduleId) {{
    const arch = DATA.views.arch[moduleId];
    if (!arch) {{ renderNotFound(root); return; }}
  }}
  if (entry) setBreadcrumb([{{ label: "Timeline", href: "#/" }}, {{ label: entry.title }}]);
  else if (activeItem) setBreadcrumb([{{ label: "Timeline", href: "#/" }}, {{ label: activeTitle(activeItem) }}]);
  else if (moduleId) {{
    const archRef = DATA.refs[(DATA.views.arch[moduleId] || {{}}).ref_id];
    setBreadcrumb([
      {{ label: "Timeline", href: "#/" }},
      {{ label: (archRef && archRef.label) || moduleId.split("/").pop() }},
    ]);
  }}
  else setBreadcrumb([{{ label: "Timeline", href: "#/" }}]);
  if (DATA.intent) root.appendChild(el("p", {{ className: "intent", textContent: DATA.intent }}));

  const board = el("div", {{
    className: "split-board" + ((slug || activeName || moduleId) ? " is-focus" : ""),
  }});
  if (slug) board.dataset.slug = slug;
  if (activeName) board.dataset.active = activeName;
  if (moduleId) board.dataset.module = moduleId;

  const left = el("div", {{ className: "split-arch" }});
  left.appendChild(el("h2", {{ className: "pane-title", textContent: "Architecture" }}));
  left.appendChild(renderArchitecture({{ nested: true }}));
  board.appendChild(left);

  const right = el("div", {{ className: "split-history" }});
  if (DATA.active_work.length) {{
    const stack = el("div", {{ className: "stack" }});
    for (const item of DATA.active_work) stack.appendChild(renderActiveWork(item, item.name === activeName));
    right.appendChild(homeBand("Active work", stack));
  }}
  const history = el("div", {{ className: "stack" }});
  if (!DATA.timeline.length) {{
    history.appendChild(el("p", {{ className: "muted", textContent: "No history entries yet." }}));
  }}
  for (const item of DATA.timeline) history.appendChild(historyCard(item, item.slug === slug));
  right.appendChild(homeBand("History", history));
  board.appendChild(right);

  const graph = el("div", {{ className: "split-graph" }});
  graph.appendChild(el("h2", {{ className: "pane-title", id: "graphTitle", textContent: "Connections" }}));
  const stage = el("div", {{ className: "graph-stage", id: "graphStage" }});
  const idle = el("div", {{ className: "graph-idle" }});
  idle.appendChild(renderArchitectureMap());
  const focus = el("div", {{ className: "graph-focus" }});
  focus.appendChild(el("div", {{ className: "focus-diagram", id: "focusDiagram" }}));
  stage.appendChild(idle);
  stage.appendChild(focus);
  graph.appendChild(stage);
  board.appendChild(graph);
  root.appendChild(board);

  setClearFocusVisible(!!(slug || activeName || moduleId));
  const paint = () => relayoutBoard(board);
  requestAnimationFrame(() => {{
    paint();
    const selectedCard = board.querySelector(".history-card.selected, .active-card.selected, .arch-card.selected");
    if (selectedCard) selectedCard.scrollIntoView({{ block: "nearest" }});
  }});
  if (window.__bindifyRelayout) window.removeEventListener("resize", window.__bindifyRelayout);
  window.__bindifyRelayout = paint;
  window.addEventListener("resize", paint);
}}

function syncBoardRoute(board, slug, activeName, moduleId) {{
  slug = slug || "";
  activeName = activeName || "";
  moduleId = moduleId || "";
  if (slug) board.dataset.slug = slug; else delete board.dataset.slug;
  if (activeName) board.dataset.active = activeName; else delete board.dataset.active;
  if (moduleId) board.dataset.module = moduleId; else delete board.dataset.module;
  board.classList.toggle("is-focus", !!(slug || activeName || moduleId));
  board.querySelectorAll(".history-card").forEach(card => {{
    card.classList.toggle("selected", card.dataset.slug === slug);
  }});
  board.querySelectorAll(".active-card").forEach(card => {{
    card.classList.toggle("selected", card.dataset.active === activeName);
  }});
  const entry = slug ? DATA.history_entries[slug] : null;
  const activeItem = activeName
    ? (DATA.active_work || []).find(item => item.name === activeName)
    : null;
  if (entry) setBreadcrumb([{{ label: "Timeline", href: "#/" }}, {{ label: entry.title }}]);
  else if (activeItem) setBreadcrumb([{{ label: "Timeline", href: "#/" }}, {{ label: activeTitle(activeItem) }}]);
  else if (moduleId) {{
    const archRef = DATA.refs[(DATA.views.arch[moduleId] || {{}}).ref_id];
    setBreadcrumb([
      {{ label: "Timeline", href: "#/" }},
      {{ label: (archRef && archRef.label) || moduleId.split("/").pop() }},
    ]);
  }} else setBreadcrumb([{{ label: "Timeline", href: "#/" }}]);
  setClearFocusVisible(!!(slug || activeName || moduleId));
  relayoutBoard(board);
  const selectedCard = board.querySelector(".history-card.selected, .active-card.selected, .arch-card.selected");
  if (selectedCard) selectedCard.scrollIntoView({{ block: "nearest" }});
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

function architectureGroups() {{
  const arch = DATA.architecture || {{ nodes: [], edges: [], layers: [] }};
  const layerOf = {{}};
  const layerOrder = [];
  for (const layer of arch.layers || []) {{
    const id = layer.ref_id.replace(/^arch\\//, "");
    layerOf[id] = layer.layer;
    if (!layerOrder.includes(layer.layer)) layerOrder.push(layer.layer);
  }}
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
  const layers = [];
  systems.forEach(n => placed.add(n.id));
  for (const layer of layerOrder) {{
    const nodes = [];
    for (const node of arch.nodes || []) {{
      if (layerOf[node.id] !== layer) continue;
      if (placed.has(node.id)) continue;
      placed.add(node.id);
      nodes.push(node);
    }}
    layers.push({{ label: layer, nodes }});
  }}
  standards.forEach(n => placed.add(n.id));
  const leftovers = (arch.nodes || []).filter(n => !placed.has(n.id));
  return {{ systems, layers, standards, leftovers, nodes: arch.nodes || [] }};
}}

function renderArchitecture(options) {{
  options = options || {{}};
  const groups = architectureGroups();
  const panel = el("div", {{ className: options.nested ? "arch-nested" : "arch-diagram" }});

  if (groups.systems.length) {{
    const row = el("div", {{ className: "arch-system" }});
    groups.systems.forEach(n => row.appendChild(archCard(n, "system")));
    panel.appendChild(row);
  }}
  for (const layer of groups.layers) {{
    const band = el("div", {{ className: "layer-band" }});
    band.appendChild(el("div", {{ className: "layer-label", textContent: layer.label }}));
    const nodes = el("div", {{ className: "layer-nodes" }});
    layer.nodes.forEach(node => nodes.appendChild(archCard(node)));
    band.appendChild(nodes);
    panel.appendChild(band);
  }}
  if (groups.standards.length) {{
    const band = el("div", {{ className: "layer-band standards-row" }});
    band.appendChild(el("div", {{ className: "layer-label", textContent: "Standards" }}));
    const nodes = el("div", {{ className: "standards-nodes" }});
    groups.standards.forEach(n => nodes.appendChild(archCard(n)));
    band.appendChild(nodes);
    panel.appendChild(band);
  }}
  if (groups.leftovers.length) {{
    const band = el("div", {{ className: "layer-band" }});
    band.appendChild(el("div", {{ className: "layer-label", textContent: "Modules" }}));
    const nodes = el("div", {{ className: "layer-nodes" }});
    groups.leftovers.forEach(n => nodes.appendChild(archCard(n)));
    band.appendChild(nodes);
    panel.appendChild(band);
  }}
  if (!groups.nodes.length) {{
    panel.appendChild(el("p", {{ className: "muted", textContent: "No architecture modules recorded yet." }}));
  }}
  panel.appendChild(el("p", {{
    className: "muted arch-hint",
    textContent: "Tap a module or update to open its connections.",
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
      if (board) previewMap(board, card.dataset.id);
    }};
    card.onmouseleave = () => {{
      const board = panel.closest(".split-board");
      if (board && (board.dataset.slug || board.dataset.active || board.dataset.module)) return;
      clearHoverFocus(panel);
      if (board) previewMap(board, "");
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
  return Object.values(byId).filter(impact =>
    impact.action === "created" || impact.action === "modified" || impact.action === "touches"
  );
}}

function relatedHistory(impacts) {{
  const shell = "modules/flutter-app-shell";
  const ids = impacts.map(impact => impact.id).filter(id => id !== shell);
  const slugs = [];
  for (const [slug, entry] of Object.entries(DATA.history_entries || {{}})) {{
    let shared = 0;
    const seen = {{}};
    for (const impact of entry.arch_impacts || []) {{
      if (impact.action !== "modified" && impact.action !== "created") continue;
      const id = String(impact.ref_id || "").replace(/^arch\\//, "");
      if (!id || id === shell || seen[id] || ids.indexOf(id) === -1) continue;
      seen[id] = true;
      shared += 1;
    }}
    if (shared >= 2) slugs.push(slug);
  }}
  return slugs;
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
  let text = String(note || "").trim();
  text = text.replace(/`?missing\\s*[—-]\\s*fill at log-pr`?/gi, "").replace(/\\s{{2,}}/g, " ").trim().replace(/[. ]+$/, "");
  if (text) return {{ text, missing: false }};
  return {{ text: "No explanation was recorded.", missing: true }};
}}

function recordedNote(note) {{
  const parsed = connectionNoteText(note);
  return parsed.missing ? "" : parsed.text;
}}

function edgeTone(item) {{
  const action = String((item && (item.action || item.relation)) || "").toLowerCase();
  if (action === "touches" || action === "touched") return "touched";
  if (action === "modified") return "modified";
  if (action === "created") return "created";
  return "";
}}

function edgeWord(item) {{
  return relationLabel(item).toLowerCase();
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

function prefersReducedMotion() {{
  return !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
}}

function relayoutBoard(board) {{
  if (!board || !board.isConnected) return;
  paintFocus(board);
  layoutIdleMap(board);
  layoutFocusEdges(board);
  requestAnimationFrame(() => {{
    if (!board.isConnected) return;
    layoutIdleMap(board);
    layoutFocusEdges(board);
  }});
}}

function svgEl(tag, attrs) {{
  attrs = attrs || {{}};
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) {{
    if (v == null) continue;
    node.setAttribute(k === "className" ? "class" : k, v);
  }}
  return node;
}}

function idleMapEdges() {{
  const edges = (DATA.architecture && DATA.architecture.edges) || [];
  const dependsPairs = new Set();
  edges.forEach(edge => {{
    if (edge.relation === "depends-on") dependsPairs.add(edge.source + "→" + edge.target);
  }});
  const out = [];
  const seen = new Set();
  edges.forEach(edge => {{
    if (edge.relation !== "depends-on" && edge.relation !== "follows" && edge.relation !== "used-by") return;
    if (edge.relation === "used-by" && dependsPairs.has(edge.target + "→" + edge.source)) return;
    const key = edge.source + "|" + edge.target + "|" + edge.relation;
    if (seen.has(key)) return;
    seen.add(key);
    out.push(edge);
  }});
  return out;
}}

function mapNode(node) {{
  const btn = el("button", {{ className: "map-node", type: "button" }});
  btn.dataset.id = node.id;
  btn.appendChild(el("span", {{ className: "name", textContent: nodeLabel(node) }}));
  btn.appendChild(el("span", {{ className: "kind", textContent: String(node.type || "").replace("-", " ") }}));
  btn.onclick = event => {{
    event.preventDefault();
    event.stopPropagation();
    const current = (location.hash.match(/^#\\/module\\/(.+)/) || [])[1];
    const id = decodeURIComponent(current || "");
    navigate(id === node.id ? "#/" : "#/module/" + node.id);
  }};
  return btn;
}}

function appendMapLayer(surface, label, nodes) {{
  if (!nodes.length) return;
  const layer = el("div", {{ className: "map-layer" }});
  if (label) layer.appendChild(el("div", {{ className: "map-layer-label", textContent: label }}));
  const row = el("div", {{ className: "map-nodes" }});
  nodes.forEach(node => row.appendChild(mapNode(node)));
  layer.appendChild(row);
  surface.appendChild(layer);
}}

function renderArchitectureMap() {{
  const groups = architectureGroups();
  const surface = el("div", {{ className: "map-surface", id: "archMap" }});
  surface.appendChild(svgEl("svg", {{ className: "map-edges", "aria-hidden": "true" }}));
  if (!groups.nodes.length) {{
    surface.appendChild(el("p", {{
      className: "muted",
      textContent: "No architecture modules recorded yet.",
    }}));
    return surface;
  }}
  appendMapLayer(surface, "", groups.systems);
  groups.layers.forEach(layer => appendMapLayer(surface, layer.label, layer.nodes));
  appendMapLayer(surface, "Standards", groups.standards);
  appendMapLayer(surface, "Modules", groups.leftovers);
  if (!idleMapEdges().length) {{
    surface.appendChild(el("p", {{
      className: "muted",
      textContent: "No dependency or connection edges recorded yet.",
    }}));
  }}
  wireMap(surface);
  return surface;
}}

function nodeRect(surfaceBox, node) {{
  const box = node.getBoundingClientRect();
  return {{
    left: box.left - surfaceBox.left,
    right: box.right - surfaceBox.left,
    top: box.top - surfaceBox.top,
    bottom: box.bottom - surfaceBox.top,
    cx: box.left + box.width / 2 - surfaceBox.left,
    cy: box.top + box.height / 2 - surfaceBox.top,
  }};
}}

function edgeAnchors(a, b) {{
  const dx = b.cx - a.cx;
  const dy = b.cy - a.cy;
  if (Math.abs(dx) >= Math.abs(dy) + 8) {{
    if (dx >= 0) return {{ x1: a.right, y1: a.cy, x2: b.left, y2: b.cy, axis: "x" }};
    return {{ x1: a.left, y1: a.cy, x2: b.right, y2: b.cy, axis: "x" }};
  }}
  if (dy >= 0) return {{ x1: a.cx, y1: a.bottom, x2: b.cx, y2: b.top, axis: "y" }};
  return {{ x1: a.cx, y1: a.top, x2: b.cx, y2: b.bottom, axis: "y" }};
}}

function edgePath(a, b) {{
  const ends = edgeAnchors(a, b);
  const x1 = ends.x1;
  const y1 = ends.y1;
  const x2 = ends.x2;
  const y2 = ends.y2;
  let d;
  if (ends.axis === "x") {{
    const midX = (x1 + x2) / 2;
    d = "M " + x1 + " " + y1 + " C " + midX + " " + y1 + ", " + midX + " " + y2 + ", " + x2 + " " + y2;
  }} else {{
    const midY = (y1 + y2) / 2;
    d = "M " + x1 + " " + y1 + " C " + x1 + " " + midY + ", " + x2 + " " + midY + ", " + x2 + " " + y2;
  }}
  return {{
    d,
    mx: (x1 + x2) / 2,
    my: (y1 + y2) / 2,
  }};
}}

function sizeSvg(svg, surface) {{
  const box = surface.getBoundingClientRect();
  const width = Math.max(1, Math.round(box.width));
  const height = Math.max(1, Math.round(box.height));
  svg.setAttribute("viewBox", "0 0 " + width + " " + height);
  svg.setAttribute("width", String(width));
  svg.setAttribute("height", String(height));
  return box;
}}

function layoutIdleMap(board) {{
  const surface = board.querySelector("#archMap");
  if (!surface) return;
  const svg = surface.querySelector("svg.map-edges");
  if (!svg) return;
  while (svg.firstChild) svg.removeChild(svg.firstChild);
  const box = sizeSvg(svg, surface);
  idleMapEdges().forEach(edge => {{
    const source = surface.querySelector('.map-node[data-id="' + CSS.escape(edge.source) + '"]');
    const target = surface.querySelector('.map-node[data-id="' + CSS.escape(edge.target) + '"]');
    if (!source || !target) return;
    const path = svgEl("path", {{
      d: edgePath(nodeRect(box, source), nodeRect(box, target)).d,
      "data-source": edge.source,
      "data-target": edge.target,
    }});
    svg.appendChild(path);
  }});
}}

function previewMap(board, moduleId) {{
  const surface = board.querySelector("#archMap");
  if (!surface) return;
  const targets = {{}};
  for (const edge of (DATA.architecture.edges || [])) {{
    if (edge.relation !== "depends-on" && edge.relation !== "follows") continue;
    if (!targets[edge.source]) targets[edge.source] = [];
    targets[edge.source].push(edge.target);
  }}
  const linked = moduleId ? (targets[moduleId] || []) : [];
  surface.querySelectorAll(".map-node").forEach(node => {{
    node.classList.remove("is-hot", "is-link", "is-dim");
    if (!moduleId || !linked.length) return;
    if (node.dataset.id === moduleId) node.classList.add("is-hot");
    else if (linked.indexOf(node.dataset.id) !== -1) node.classList.add("is-link");
    else node.classList.add("is-dim");
  }});
  surface.querySelectorAll("svg.map-edges path").forEach(path => {{
    path.classList.remove("is-hot", "is-dim");
    if (!moduleId || !linked.length) return;
    const hit = path.getAttribute("data-source") === moduleId
      || path.getAttribute("data-target") === moduleId;
    path.classList.add(hit ? "is-hot" : "is-dim");
  }});
}}

function wireMap(surface) {{
  surface.querySelectorAll(".map-node").forEach(node => {{
    node.onmouseenter = () => {{
      const board = surface.closest(".split-board");
      if (!board || board.dataset.slug || board.dataset.active || board.dataset.module) return;
      previewMap(board, node.dataset.id);
    }};
    node.onmouseleave = () => {{
      const board = surface.closest(".split-board");
      if (!board || board.dataset.slug || board.dataset.active || board.dataset.module) return;
      previewMap(board, "");
    }};
  }});
}}

function focusKey(kind, id) {{
  return kind + ":" + id;
}}

function focusNode(model) {{
  const btn = el("button", {{
    className: "focus-node kind-" + model.kind + (model.selected ? " is-selected" : ""),
    type: "button",
  }});
  btn.dataset.focusKey = focusKey(model.kind, model.id);
  btn.appendChild(el("span", {{ className: "focus-node-name", textContent: model.title }}));
  if (model.note) {{
    btn.appendChild(el("span", {{
      className: "focus-node-note" + (model.tone ? " tone-" + model.tone : ""),
      textContent: model.note,
    }}));
  }}
  btn.onclick = event => {{
    event.preventDefault();
    event.stopPropagation();
    navigate(model.href);
  }};
  return btn;
}}

function focusModelForModule(moduleId, neighbors, related) {{
  const left = neighbors.map(row => ({{
    kind: "arch",
    id: row.id,
    title: archTitle(row.id),
    note: recordedNote(row.note),
    href: "#/module/" + row.id,
  }}));
  const right = related.map(slug => ({{
    kind: "history",
    id: slug,
    title: timelineTitle(slug),
    href: "#/history/" + slug,
  }}));
  const edges = neighbors.map(row => ({{
    from: focusKey("arch", moduleId),
    to: focusKey("arch", row.id),
    label: edgeWord(row),
    tone: edgeTone(row),
  }})).concat(related.map(slug => ({{
    from: focusKey("history", slug),
    to: focusKey("arch", moduleId),
    label: "related update",
    tone: "",
  }})));
  return {{
    selected: {{
      kind: "arch",
      id: moduleId,
      title: archTitle(moduleId),
      href: "#/arch/" + moduleId,
      selected: true,
    }},
    left,
    right,
    edges,
  }};
}}

function focusModelForUpdate(kind, id, title, href, impacts, related) {{
  const right = impacts.map(impact => ({{
    kind: "arch",
    id: impact.id,
    title: impact.title,
    note: recordedNote(impact.note),
    tone: edgeTone(impact),
    href: "#/module/" + impact.id,
  }}));
  const left = (related || []).map(slug => ({{
    kind: "history",
    id: slug,
    title: timelineTitle(slug),
    href: "#/history/" + slug,
  }}));
  const edges = impacts.map(impact => ({{
    from: focusKey(kind, id),
    to: focusKey("arch", impact.id),
    label: edgeWord(impact),
    tone: edgeTone(impact),
  }})).concat((related || []).map(slug => ({{
    from: focusKey(kind, id),
    to: focusKey("history", slug),
    label: "related update",
    tone: "",
  }})));
  return {{
    selected: {{
      kind,
      id,
      title,
      href,
      selected: true,
    }},
    left,
    right,
    edges,
  }};
}}

function focusModelForHistory(slug, impacts) {{
  const entry = DATA.history_entries[slug] || {{}};
  return focusModelForUpdate(
    "history",
    slug,
    entry.title || timelineTitle(slug),
    "#/history/" + slug,
    impacts,
    []
  );
}}

function focusModelForActive(activeName, impacts, related) {{
  const item = (DATA.active_work || []).find(row => row.name === activeName) || {{}};
  return focusModelForUpdate(
    "active",
    activeName,
    activeTitle(item) || activeName,
    "#/active/" + activeName,
    impacts,
    related
  );
}}

function renderFocusDiagram(board, model) {{
  const root = board.querySelector("#focusDiagram");
  if (!root) return;
  root.innerHTML = "";
  root.appendChild(svgEl("svg", {{ className: "map-edges", "aria-hidden": "true" }}));
  const hasLeft = (model.left || []).length > 0;
  const hasRight = (model.right || []).length > 0;
  const cols = el("div", {{
    className: "focus-cols " + (hasLeft && hasRight ? "cols-3" : (hasLeft || hasRight ? "cols-2" : "cols-2")),
  }});
  const center = el("div", {{ className: "focus-col center" }});
  center.appendChild(focusNode(model.selected));
  if (hasLeft) {{
    const left = el("div", {{ className: "focus-col" }});
    (model.left || []).forEach(item => left.appendChild(focusNode(item)));
    cols.appendChild(left);
    cols.appendChild(center);
  }} else {{
    cols.appendChild(center);
  }}
  if (hasRight) {{
    const right = el("div", {{ className: "focus-col" }});
    (model.right || []).forEach(item => right.appendChild(focusNode(item)));
    cols.appendChild(right);
  }}
  root.appendChild(cols);
  root._focusEdges = model.edges || [];
  if (!(model.edges || []).length) {{
    root.appendChild(el("p", {{
      className: "focus-empty",
      textContent: "No links were recorded for this selection.",
    }}));
  }}
}}

function layoutFocusEdges(board) {{
  const root = board.querySelector("#focusDiagram");
  if (!root) return;
  const svg = root.querySelector("svg.map-edges");
  if (!svg) return;
  root.querySelectorAll(".focus-edge-label").forEach(node => node.remove());
  while (svg.firstChild) svg.removeChild(svg.firstChild);
  const box = sizeSvg(svg, root);
  (root._focusEdges || []).forEach(edge => {{
    const source = root.querySelector('[data-focus-key="' + CSS.escape(edge.from) + '"]');
    const target = root.querySelector('[data-focus-key="' + CSS.escape(edge.to) + '"]');
    if (!source || !target) return;
    const geom = edgePath(nodeRect(box, source), nodeRect(box, target));
    const toneClass = edge.tone ? " tone-" + edge.tone : "";
    svg.appendChild(svgEl("path", {{ d: geom.d, className: edge.tone ? "tone-" + edge.tone : "" }}));
    const label = el("div", {{ className: "focus-edge-label" + toneClass }});
    label.style.left = geom.mx + "px";
    label.style.top = geom.my + "px";
    label.appendChild(document.createTextNode(edge.label || "related"));
    root.appendChild(label);
  }});
}}

function setGraphFocused(board, on) {{
  const stage = board.querySelector("#graphStage");
  if (stage) stage.classList.toggle("is-focused", !!on);
  const title = board.querySelector("#graphTitle");
  if (title) title.textContent = on ? "Focused connections" : "Connections";
}}

function setCollapsed(node, gone) {{
  if (!node) return;
  const reduced = prefersReducedMotion();
  const gen = (node._collapseGen || 0) + 1;
  node._collapseGen = gen;
  if (!gone) {{
    if (!node.classList.contains("is-gone") && !node.classList.contains("dim")) {{
      node.style.maxHeight = "";
      return;
    }}
    node.classList.remove("is-gone");
    node.style.maxHeight = Math.max(node.scrollHeight, 1) + "px";
    const finish = () => {{
      if (node._collapseGen !== gen) return;
      node.classList.remove("dim");
      node.style.maxHeight = "";
    }};
    if (reduced) finish();
    else setTimeout(finish, 180);
    return;
  }}
  if (node.classList.contains("is-gone")) return;
  node.style.maxHeight = Math.max(node.scrollHeight, 1) + "px";
  node.classList.add("dim");
  const collapse = () => {{
    if (node._collapseGen !== gen) return;
    node.classList.add("is-gone");
    node.style.maxHeight = "0px";
  }};
  if (reduced) collapse();
  else {{
    requestAnimationFrame(() => {{
      setTimeout(collapse, 160);
    }});
  }}
}}

function collapseEmptyBands(board) {{
  board.querySelectorAll(".layer-band").forEach(band => {{
    const cards = Array.from(band.querySelectorAll(".arch-card"));
    const anyVisible = cards.some(card => !card.classList.contains("is-gone") && !card.classList.contains("dim"));
    setCollapsed(band, cards.length > 0 && !anyVisible);
  }});
  board.querySelectorAll(".home-band").forEach(band => {{
    const cards = Array.from(band.querySelectorAll(".history-card, .active-card"));
    if (!cards.length) return;
    const anyVisible = cards.some(card => !card.classList.contains("is-gone") && !card.classList.contains("dim"));
    setCollapsed(band, !anyVisible);
  }});
}}

function applyFocusCollapse(board, keepArch, keepHistory, keepActive) {{
  const idle = keepArch == null;
  board.querySelectorAll(".arch-card").forEach(card => {{
    setCollapsed(card, !idle && !keepArch.has(card.dataset.id));
  }});
  board.querySelectorAll(".history-card").forEach(card => {{
    setCollapsed(card, !idle && !keepHistory.has(card.dataset.slug));
  }});
  board.querySelectorAll(".active-card").forEach(card => {{
    setCollapsed(card, !idle && !keepActive.has(card.dataset.active));
  }});
  const delay = prefersReducedMotion() ? 0 : 180;
  setTimeout(() => {{
    if (!board.isConnected) return;
    collapseEmptyBands(board);
  }}, delay);
}}

function paintFocus(board) {{
  if (!board.isConnected) return;
  board.querySelectorAll(".arch-card").forEach(card => {{
    card.classList.remove("hot", "link", "modified", "touches", "created", "selected");
  }});
  board.querySelectorAll(".history-card").forEach(card => card.classList.remove("linked"));
  const slug = board.dataset.slug || "";
  const activeName = board.dataset.active || "";
  const moduleId = board.dataset.module || "";
  const hint = board.querySelector(".arch-hint");
  const focused = !!(slug || activeName || moduleId);
  setClearFocusVisible(focused);
  previewMap(board, "");
  const archPanel = board.querySelector(".arch-nested, .arch-diagram");
  if (archPanel) clearHoverFocus(archPanel);

  if (activeName) {{
    const impacts = activeImpactRows(activeName);
    const byId = {{}};
    const keepArch = new Set();
    impacts.forEach(impact => {{ byId[impact.id] = impact; keepArch.add(impact.id); }});
    const keepHistory = new Set(relatedHistory(impacts).filter(s => DATA.history_entries[s]));
    const keepActive = new Set([activeName]);
    board.querySelectorAll(".arch-card").forEach(card => {{
      const impact = byId[card.dataset.id];
      if (impact) card.classList.add(impact.action);
    }});
    board.querySelectorAll(".history-card").forEach(card => {{
      if (keepHistory.has(card.dataset.slug)) card.classList.add("linked");
    }});
    applyFocusCollapse(board, keepArch, keepHistory, keepActive);
    renderFocusDiagram(board, focusModelForActive(activeName, impacts, Array.from(keepHistory)));
    setFocusStat("active");
    if (hint) {{
      const moduleLabel = impacts.length === 1 ? "module" : "modules";
      hint.textContent = impacts.length
        ? ("Focus: " + impacts.length + " " + moduleLabel + " in this work")
        : "Focus: this update has no recorded links";
    }}
    setGraphFocused(board, true);
    return;
  }}

  if (slug) {{
    const impacts = historyImpactRows(slug);
    const byId = {{}};
    const keepArch = new Set();
    impacts.forEach(impact => {{ byId[impact.id] = impact; keepArch.add(impact.id); }});
    const keepHistory = new Set([slug]);
    const keepActive = new Set();
    board.querySelectorAll(".arch-card").forEach(card => {{
      const impact = byId[card.dataset.id];
      if (impact) card.classList.add(impact.action);
    }});
    applyFocusCollapse(board, keepArch, keepHistory, keepActive);
    renderFocusDiagram(board, focusModelForHistory(slug, impacts));
    setFocusStat("history");
    if (hint) {{
      const moduleLabel = impacts.length === 1 ? "module" : "modules";
      hint.textContent = impacts.length
        ? ("Focus: " + impacts.length + " " + moduleLabel + " changed by this update")
        : "Focus: this update has no recorded links";
    }}
    setGraphFocused(board, true);
    return;
  }}

  if (moduleId) {{
    const neighbors = moduleNeighborEdges(moduleId);
    const neighborIds = neighbors.map(row => row.id);
    const related = historyForArch(moduleId);
    const keepArch = new Set([moduleId].concat(neighborIds));
    const keepHistory = new Set(related);
    const keepActive = new Set();
    board.querySelectorAll(".arch-card").forEach(card => {{
      if (card.dataset.id === moduleId) card.classList.add("selected", "hot");
      else if (neighborIds.indexOf(card.dataset.id) !== -1) card.classList.add("link");
    }});
    board.querySelectorAll(".history-card").forEach(card => {{
      if (keepHistory.has(card.dataset.slug)) card.classList.add("linked");
    }});
    applyFocusCollapse(board, keepArch, keepHistory, keepActive);
    renderFocusDiagram(board, focusModelForModule(moduleId, neighbors, related));
    setFocusStat("module");
    if (hint) {{
      const moduleLabel = neighbors.length === 1 ? "linked module" : "linked modules";
      const hitLabel = related.length === 1 ? "history hit" : "history hits";
      hint.textContent = "Focus: " + neighbors.length + " " + moduleLabel + " · " + related.length + " " + hitLabel;
    }}
    setGraphFocused(board, true);
    return;
  }}

  applyFocusCollapse(board, null, null, null);
  setGraphFocused(board, false);
  setFocusStat("idle");
  if (hint) hint.textContent = "Tap a module or update to open its connections.";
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

function setClearFocusVisible(on) {{
  const btn = document.getElementById("clearFocus");
  if (btn) btn.classList.toggle("visible", !!on);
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

function route() {{
  const app = document.getElementById("app");
  const {{ parts }} = parseRoute();
  const existing = app.querySelector(".split-board");
  if (existing && isBoardRoute(parts)) {{
    if (!parts.length) {{ syncBoardRoute(existing, "", "", ""); return; }}
    if (parts[0] === "history" && parts[1]) {{
      const slug = decodeURIComponent(parts[1]);
      if (!DATA.history_entries[slug]) {{ app.innerHTML = ""; renderNotFound(app); return; }}
      syncBoardRoute(existing, slug, "", "");
      return;
    }}
    if (parts[0] === "active" && parts[1]) {{
      const activeName = decodeURIComponent(parts[1]);
      const found = (DATA.active_work || []).some(item => item.name === activeName);
      if (!found) {{ app.innerHTML = ""; renderNotFound(app); return; }}
      syncBoardRoute(existing, "", activeName, "");
      return;
    }}
    if (parts[0] === "module" && parts[1]) {{
      const moduleId = decodeURIComponent(parts.slice(1).join("/"));
      if (!DATA.views.arch[moduleId]) {{ app.innerHTML = ""; renderNotFound(app); return; }}
      syncBoardRoute(existing, "", "", moduleId);
      return;
    }}
  }}
  app.innerHTML = "";
  setFocusStat("idle");
  if (!parts.length) {{ renderBoard(app, ""); return; }}
  if (parts[0] === "history" && parts[1]) {{ renderBoard(app, decodeURIComponent(parts[1])); return; }}
  if (parts[0] === "active" && parts[1]) {{ renderBoard(app, "", decodeURIComponent(parts[1])); return; }}
  if (parts[0] === "module" && parts[1]) {{
    renderBoard(app, "", "", decodeURIComponent(parts.slice(1).join("/"))); return;
  }}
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

function isBoardRoute(parts) {{
  if (!parts.length) return true;
  return parts[0] === "history" || parts[0] === "active" || parts[0] === "module";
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
