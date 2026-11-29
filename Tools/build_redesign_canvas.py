#!/usr/bin/env python3
"""Builds Design/anatomorf-redesign.html — a full, self-contained, interactive HTML5 <canvas>
redesign of Anatomorf implementing the Impeccable 'Clinical Lightbox Workbench' design system
powered by the real 477-structure catalog and all 41 vector plates.
"""

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def build() -> None:
    resources = REPO_ROOT / "Resources"
    catalog = json.loads((resources / "AnatomyCatalog" / "anatomy_catalog.json").read_text(encoding="utf-8"))
    index = json.loads((resources / "Illustrations" / "index.json").read_text(encoding="utf-8"))

    plates = {}
    for item in index["illustrations"]:
        pfile = resources / "Illustrations" / item["relativePath"]
        plates[item["id"]] = json.loads(pfile.read_text(encoding="utf-8"))

    embedded_data = json.dumps(
        {
            "catalog": catalog["structures"],
            "index": index["illustrations"],
            "plates": plates,
        },
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("</", "<\\/")

    html = f"""<!DOCTYPE html>
<html lang="cs" data-theme="light" data-viewport="workbench">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Anatomorf — Clinical Lightbox Workbench</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Albert+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Source+Serif+4:ital,wght@0,400;0,500;1,400;1,500&display=swap" rel="stylesheet" />
<style>
  :root {{
    --rail-bg: #132232;
    --rail-elevated: #1C3147;
    --rail-border: rgba(234, 240, 246, 0.10);
    --rail-ink: #EAF0F6;
    --rail-muted: #93A7BC;

    --primary: #1754A0;
    --primary-hover: #0E3C76;
    --primary-tint: rgba(23, 84, 160, 0.11);

    --ground: #F3F5F7;
    --surface: #FFFFFF;
    --surface-subtle: #EDF1F5;
    --ink: #0F1D2B;
    --ink-secondary: #4A5E73;
    --rule: #D4DCE4;

    --correct: #1B7A4B;
    --correct-bg: rgba(27, 122, 75, 0.11);
    --incorrect: #C0292B;
    --incorrect-bg: rgba(192, 41, 43, 0.10);
    --hint: #B4690E;
    --hint-bg: rgba(180, 105, 14, 0.11);

    --font-ui: 'Albert Sans', -apple-system, BlinkMacSystemFont, 'SF Pro Text', sans-serif;
    --font-latin: 'Source Serif 4', Georgia, serif;
    --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
    --ease: cubic-bezier(0.22, 1, 0.36, 1);
  }}

  html[data-theme="dark"] {{
    --rail-bg: #0C1621;
    --rail-elevated: #16273A;
    --ground: #111923;
    --surface: #16202C;
    --surface-subtle: #1D2A38;
    --ink: #EDF2F7;
    --ink-secondary: #98ABC0;
    --rule: #273748;
    --primary: #4A8FE2;
    --primary-hover: #6BA5EC;
    --primary-tint: rgba(74, 143, 226, 0.16);
  }}

  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  ::selection {{ background: rgba(23, 84, 160, 0.22); color: var(--ink); }}
  input, button, select {{ font-family: inherit; caret-color: var(--primary); }}

  ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
  ::-webkit-scrollbar-track {{ background: transparent; }}
  ::-webkit-scrollbar-thumb {{ background: rgba(120, 145, 170, 0.32); border-radius: 999px; }}
  ::-webkit-scrollbar-thumb:hover {{ background: rgba(120, 145, 170, 0.55); }}

  body {{
    font-family: var(--font-ui);
    background: var(--ground);
    color: var(--ink);
    height: 100vh;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    -webkit-font-smoothing: antialiased;
  }}

  /* Device frame preview shell */
  .preview-shell {{
    flex: 1;
    min-height: 0;
    display: flex;
    align-items: stretch;
    justify-content: center;
    background: var(--ground);
    transition: padding 260ms var(--ease);
  }}

  html[data-viewport="ipad"] .preview-shell {{
    padding: 16px;
    background: #0C141D;
  }}
  html[data-viewport="ipad"] .app-grid {{
    width: min(1194px, 100%);
    height: 100%;
    border-radius: 18px;
    overflow: hidden;
    border: 1px solid rgba(255,255,255,0.14);
    box-shadow: 0 24px 64px rgba(0, 0, 0, 0.45);
  }}

  html[data-viewport="iphone"] .preview-shell {{
    padding: 16px;
    background: #0C141D;
  }}
  html[data-viewport="iphone"] .app-grid {{
    width: 402px;
    max-width: 100%;
    height: 100%;
    border-radius: 34px;
    overflow: hidden;
    border: 2px solid rgba(255,255,255,0.18);
    box-shadow: 0 24px 64px rgba(0, 0, 0, 0.5);
    grid-template-columns: 1fr;
    grid-template-rows: auto 1fr auto;
  }}
  html[data-viewport="iphone"] .rail {{ display: none; }}
  html[data-viewport="iphone"] .inspector {{
    width: 100%;
    border-left: none;
    border-top: 1px solid var(--rule);
    max-height: 40%;
  }}
  html[data-viewport="iphone"] .mobile-system-strip {{ display: flex; }}

  /* Primary 3-pane Clinical Workbench Grid */
  .app-grid {{
    width: 100%;
    height: 100%;
    max-height: 100vh;
    overflow: hidden;
    display: grid;
    grid-template-columns: 248px minmax(0, 1fr) 364px;
    min-height: 0;
    background: var(--surface);
    transition: grid-template-columns 220ms var(--ease);
  }}
  html[data-sidebar="collapsed"] .app-grid {{
    grid-template-columns: 0px minmax(0, 1fr) 364px;
  }}
  html[data-sidebar="collapsed"] .rail {{
    border-right-width: 0;
    opacity: 0;
    pointer-events: none;
  }}

  /* LEFT COMMITTED COBALT-SLATE RAIL */
  .rail {{
    background: var(--rail-bg);
    color: var(--rail-ink);
    display: flex;
    flex-direction: column;
    min-height: 0;
    min-width: 0;
    overflow: hidden;
    border-right: 1px solid var(--rail-border);
    user-select: none;
    transition: opacity 180ms var(--ease);
  }}
  .sidebar-toggle-btn {{
    width: 30px;
    height: 28px;
    padding: 0;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 7px;
    border: 1px solid var(--rule);
    background: var(--surface);
    color: var(--ink);
    cursor: pointer;
    flex-shrink: 0;
    transition: background 140ms var(--ease), border-color 140ms var(--ease);
  }}
  .sidebar-toggle-btn:hover {{
    background: var(--surface-subtle);
    border-color: var(--primary);
  }}
  html[data-viewport="iphone"] .sidebar-toggle-btn {{ display: none; }}

  .rail-brand {{
    padding: 20px 18px 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid var(--rail-border);
  }}

  .brand-lockup {{
    display: flex;
    align-items: center;
    gap: 10px;
  }}

  .brand-mark {{
    width: 28px;
    height: 28px;
    border-radius: 7px;
    background: #1754A0;
    display: grid;
    place-items: center;
    flex-shrink: 0;
  }}

  .brand-name {{
    font-size: 17px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #FFFFFF;
  }}

  .rail-version {{
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--rail-muted);
    font-variant-numeric: tabular-nums;
  }}

  .rail-nav {{
    padding: 12px 10px;
    display: flex;
    flex-direction: column;
    gap: 2px;
    border-bottom: 1px solid var(--rail-border);
  }}

  .nav-btn {{
    display: flex;
    align-items: center;
    gap: 10px;
    width: 100%;
    padding: 9px 10px;
    border: none;
    border-radius: 8px;
    background: transparent;
    color: var(--rail-muted);
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    text-align: left;
    transition: background 140ms var(--ease), color 140ms var(--ease);
  }}
  .nav-btn:hover {{ background: var(--rail-elevated); color: #FFFFFF; }}
  .nav-btn.active {{ background: #1754A0; color: #FFFFFF; font-weight: 600; }}
  .nav-btn:focus-visible {{ outline: 2px solid #6BA5EC; outline-offset: -2px; }}
  .nav-btn svg {{ width: 17px; height: 17px; flex-shrink: 0; }}
  .nav-badge {{
    margin-left: auto;
    font-family: var(--font-mono);
    font-size: 11px;
    opacity: 0.85;
    font-variant-numeric: tabular-nums;
  }}

  /* System Index Ledger (Replaces 8-card bento grid!) */
  .rail-systems-wrap {{
    flex: 1;
    min-height: 0;
    overflow-y: auto;
    padding: 14px 10px 16px;
  }}

  .rail-heading {{
    font-size: 12px;
    font-weight: 600;
    color: var(--rail-muted);
    padding: 0 10px 8px;
    display: flex;
    justify-content: space-between;
  }}

  .sys-row {{
    position: relative;
    width: 100%;
    display: grid;
    grid-template-columns: 10px 1fr auto;
    align-items: center;
    gap: 10px;
    padding: 9px 10px 11px;
    border: none;
    border-radius: 8px;
    background: transparent;
    color: var(--rail-ink);
    cursor: pointer;
    text-align: left;
    transition: background 140ms var(--ease);
  }}
  .sys-row:hover {{ background: var(--rail-elevated); }}
  .sys-row.active {{ background: var(--rail-elevated); }}
  .sys-row.active::before {{
    content: "";
    position: absolute;
    left: 0;
    top: 7px;
    bottom: 7px;
    width: 3px;
    border-radius: 0 3px 3px 0;
    background: #FFFFFF;
  }}
  .sys-dot {{
    width: 8px;
    height: 8px;
    border-radius: 50%;
    flex-shrink: 0;
  }}
  .sys-meta {{ min-width: 0; }}
  .sys-name {{
    font-size: 13.5px;
    font-weight: 600;
    color: #FFFFFF;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .sys-latin {{
    font-family: var(--font-latin);
    font-style: italic;
    font-size: 11.5px;
    color: var(--rail-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .sys-count {{
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--rail-muted);
    font-variant-numeric: tabular-nums;
  }}
  .sys-bar {{
    position: absolute;
    left: 28px;
    right: 10px;
    bottom: 4px;
    height: 2px;
    background: rgba(255, 255, 255, 0.08);
    border-radius: 2px;
    overflow: hidden;
  }}
  .sys-bar-fill {{
    height: 100%;
    border-radius: 2px;
    transition: width 320ms var(--ease);
  }}

  .rail-rank {{
    padding: 14px 16px;
    border-top: 1px solid var(--rail-border);
    background: rgba(0, 0, 0, 0.16);
  }}
  .rail-rank-top {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 6px;
  }}
  .rail-rank-title {{ font-size: 13px; font-weight: 600; color: #FFFFFF; }}
  .rail-rank-xp {{ font-family: var(--font-mono); font-size: 11px; color: #82B2EC; font-variant-numeric: tabular-nums; }}
  .rail-rank-track {{ height: 4px; background: rgba(255,255,255,0.12); border-radius: 99px; overflow: hidden; }}
  .rail-rank-fill {{ height: 100%; background: #4D8EE0; transition: width 300ms var(--ease); }}

  /* CENTER SPECIMEN LIGHTBOX STAGE */
  .stage {{
    display: flex;
    flex-direction: column;
    min-width: 0;
    min-height: 0;
    background: var(--surface);
  }}

  .stage-toolbar {{
    height: 52px;
    padding: 0 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    background: var(--ground);
    border-bottom: 1px solid var(--rule);
    flex-shrink: 0;
  }}

  .plate-title-group {{
    display: flex;
    align-items: baseline;
    gap: 10px;
    min-width: 0;
  }}
  .plate-title {{
    font-size: 15px;
    font-weight: 700;
    letter-spacing: -0.015em;
    color: var(--ink);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .plate-meta-mono {{
    font-family: var(--font-mono);
    font-size: 11.5px;
    color: var(--ink-secondary);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }}

  .toolbar-controls {{
    display: flex;
    align-items: center;
    gap: 6px;
    flex-shrink: 0;
  }}

  .tool-select, .tool-btn {{
    height: 32px;
    padding: 0 10px;
    border-radius: 7px;
    border: 1px solid var(--rule);
    background: var(--surface);
    color: var(--ink);
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    transition: background 120ms var(--ease), border-color 120ms var(--ease);
  }}
  .tool-btn:hover, .tool-select:hover {{ background: var(--surface-subtle); }}
  .tool-btn.active {{
    background: var(--rail-bg);
    color: #FFFFFF;
    border-color: var(--rail-bg);
  }}
  .tool-btn:focus-visible, .tool-select:focus-visible {{ outline: 2px solid var(--primary); outline-offset: 1px; }}

  .segmented {{
    display: inline-flex;
    border: 1px solid var(--rule);
    border-radius: 7px;
    overflow: hidden;
    background: var(--surface);
  }}
  .segmented button {{
    height: 30px;
    padding: 0 9px;
    border: none;
    background: transparent;
    color: var(--ink-secondary);
    font-size: 11.5px;
    font-weight: 600;
    cursor: pointer;
    border-right: 1px solid var(--rule);
  }}
  .segmented button:last-child {{ border-right: none; }}
  .segmented button.active {{ background: var(--rail-bg); color: #FFFFFF; }}

  .mobile-system-strip {{
    display: none;
    overflow-x: auto;
    gap: 6px;
    padding: 8px 12px;
    background: var(--rail-bg);
    border-bottom: 1px solid var(--rail-border);
  }}

  /* THE HTML5 CANVAS LIGHTBOX */
  .canvas-container {{
    position: relative;
    flex: 1;
    min-height: 0;
    background: var(--surface);
    overflow: hidden;
    touch-action: none;
  }}

  canvas#anatomyCanvas {{
    display: block;
    width: 100%;
    height: 100%;
    cursor: crosshair;
  }}
  canvas#anatomyCanvas.dragging {{ cursor: grabbing; }}

  .canvas-float-zoom {{
    position: absolute;
    right: 14px;
    bottom: 14px;
    display: flex;
    flex-direction: column;
    background: var(--surface);
    border: 1px solid var(--rule);
    border-radius: 10px;
    box-shadow: 0 4px 14px rgba(15, 29, 43, 0.08);
    overflow: hidden;
  }}
  .canvas-float-zoom button {{
    width: 36px;
    height: 34px;
    border: none;
    border-bottom: 1px solid var(--rule);
    background: transparent;
    color: var(--ink);
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    display: grid;
    place-items: center;
  }}
  .canvas-float-zoom button:last-child {{ border-bottom: none; font-family: var(--font-mono); font-size: 10.5px; }}
  .canvas-float-zoom button:hover {{ background: var(--surface-subtle); }}

  .canvas-hover-pill {{
    position: absolute;
    pointer-events: none;
    left: 14px;
    top: 14px;
    padding: 8px 12px;
    border-radius: 8px;
    background: var(--surface);
    border: 1px solid var(--rule);
    box-shadow: 0 4px 14px rgba(15, 29, 43, 0.09);
    opacity: 0;
    transform: translateY(-3px);
    transition: opacity 130ms var(--ease), transform 130ms var(--ease);
    max-width: 280px;
  }}
  .canvas-hover-pill.visible {{ opacity: 1; transform: translateY(0); }}
  .hover-cs {{ font-size: 13px; font-weight: 700; color: var(--ink); }}
  .hover-la {{ font-family: var(--font-latin); font-style: italic; font-size: 12.5px; color: var(--ink-secondary); }}
  .hover-side {{ font-family: var(--font-mono); font-size: 10.5px; color: var(--primary); margin-top: 2px; }}

  .knowledge-legend {{
    position: absolute;
    left: 14px;
    bottom: 14px;
    display: none;
    gap: 10px;
    padding: 6px 12px;
    background: var(--surface);
    border: 1px solid var(--rule);
    border-radius: 999px;
    box-shadow: 0 4px 14px rgba(15, 29, 43, 0.08);
    font-size: 11px;
    color: var(--ink-secondary);
  }}
  .knowledge-legend.visible {{ display: flex; align-items: center; flex-wrap: wrap; }}
  .legend-item {{ display: inline-flex; align-items: center; gap: 5px; }}
  .legend-dot {{ width: 8px; height: 8px; border-radius: 50%; }}

  /* Perspective bar along bottom of lightbox */
  .perspective-bar {{
    min-height: 46px;
    padding: 8px 14px;
    background: var(--ground);
    border-top: 1px solid var(--rule);
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;
    flex-shrink: 0;
  }}

  .persp-chip {{
    padding: 6px 12px;
    border-radius: 9999px;
    border: 1px solid var(--rule);
    background: var(--surface);
    color: var(--ink-secondary);
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
    cursor: pointer;
    transition: background 120ms var(--ease), color 120ms var(--ease), border-color 120ms var(--ease);
  }}
  .persp-chip:hover {{ color: var(--ink); border-color: #9EB0C2; }}
  .persp-chip.active {{
    background: var(--rail-bg);
    color: #FFFFFF;
    border-color: var(--rail-bg);
  }}

  /* RIGHT CONTEXTUAL INSPECTOR / QUIZ DOCK */
  .inspector {{
    border-left: 1px solid var(--rule);
    background: var(--surface);
    display: flex;
    flex-direction: column;
    min-height: 0;
    overflow-y: auto;
  }}

  .inspector-section {{
    padding: 18px 20px;
    border-bottom: 1px solid var(--rule);
  }}
  .inspector-section:last-child {{ border-bottom: none; }}

  .specimen-title {{
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.025em;
    line-height: 1.18;
    color: var(--ink);
  }}
  .specimen-latin {{
    font-family: var(--font-latin);
    font-style: italic;
    font-size: 16.5px;
    color: var(--ink-secondary);
    margin-top: 3px;
  }}
  .specimen-en {{
    font-size: 12.5px;
    color: var(--ink-secondary);
    margin-top: 4px;
  }}

  .meta-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 12px;
  }}
  .meta-tag {{
    padding: 3px 9px;
    border-radius: 999px;
    font-size: 11.5px;
    font-weight: 600;
    border: 1px solid var(--rule);
    background: var(--ground);
    color: var(--ink-secondary);
    display: inline-flex;
    align-items: center;
    gap: 5px;
  }}

  .field-label {{
    font-size: 12.5px;
    font-weight: 700;
    color: var(--ink);
    margin-top: 16px;
    margin-bottom: 5px;
  }}
  .field-label:first-child {{ margin-top: 0; }}
  .field-body {{
    font-size: 14px;
    line-height: 1.55;
    color: var(--ink-secondary);
    max-width: 68ch;
  }}

  .rel-list {{
    display: flex;
    flex-direction: column;
    gap: 5px;
    margin-top: 6px;
  }}
  .rel-btn {{
    width: 100%;
    padding: 8px 10px;
    border-radius: 7px;
    border: 1px solid var(--rule);
    background: var(--ground);
    color: var(--ink);
    font-size: 13px;
    text-align: left;
    cursor: pointer;
    display: flex;
    justify-content: space-between;
    align-items: center;
    transition: background 120ms var(--ease);
  }}
  .rel-btn:hover {{ background: var(--surface-subtle); }}
  .rel-btn span.la {{ font-family: var(--font-latin); font-style: italic; color: var(--ink-secondary); font-size: 12px; }}

  .btn-primary {{
    width: 100%;
    padding: 11px 16px;
    border: none;
    border-radius: 8px;
    background: var(--primary);
    color: #FFFFFF;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    transition: background 140ms var(--ease);
  }}
  .btn-primary:hover {{ background: var(--primary-hover); }}
  .btn-primary:disabled {{ opacity: 0.45; cursor: not-allowed; }}

  .btn-secondary {{
    width: 100%;
    padding: 9px 14px;
    border: 1px solid var(--rule);
    border-radius: 8px;
    background: var(--surface);
    color: var(--ink);
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    transition: background 140ms var(--ease);
  }}
  .btn-secondary:hover {{ background: var(--ground); }}

  .btn-row {{ display: flex; gap: 8px; margin-top: 10px; }}

  /* QUIZ DOCK */
  .quiz-progress-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--ink-secondary);
    font-variant-numeric: tabular-nums;
    margin-bottom: 8px;
  }}
  .quiz-bar {{ height: 4px; background: var(--surface-subtle); border-radius: 99px; overflow: hidden; margin-bottom: 18px; }}
  .quiz-bar-fill {{ height: 100%; background: var(--primary); transition: width 240ms var(--ease); }}

  .quiz-prompt-verb {{ font-size: 13px; color: var(--ink-secondary); margin-bottom: 4px; }}
  .quiz-prompt-main {{ font-size: 24px; font-weight: 700; letter-spacing: -0.025em; line-height: 1.15; color: var(--ink); }}
  .quiz-prompt-sub {{ font-family: var(--font-latin); font-style: italic; font-size: 17px; color: var(--ink-secondary); margin-top: 4px; }}

  .feedback-box {{
    margin-top: 16px;
    padding: 12px 14px;
    border-radius: 8px;
    border: 1px solid var(--rule);
    font-size: 13px;
    line-height: 1.45;
  }}
  .feedback-box.correct {{ background: var(--correct-bg); border-color: rgba(27, 122, 75, 0.35); color: var(--ink); }}
  .feedback-box.incorrect {{ background: var(--incorrect-bg); border-color: rgba(192, 41, 43, 0.35); color: var(--ink); }}
  .feedback-box.hint {{ background: var(--hint-bg); border-color: rgba(180, 105, 14, 0.35); color: var(--ink); }}
  .feedback-head {{ font-weight: 700; display: flex; align-items: center; gap: 6px; margin-bottom: 4px; }}

  .config-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 12px; margin-bottom: 14px; }}
  .config-field label {{ display: block; font-size: 11.5px; font-weight: 600; color: var(--ink-secondary); margin-bottom: 4px; }}
  .config-field select {{
    width: 100%;
    height: 34px;
    padding: 0 8px;
    border-radius: 7px;
    border: 1px solid var(--rule);
    background: var(--ground);
    color: var(--ink);
    font-size: 12.5px;
    font-weight: 500;
  }}

  /* DICTIONARY */
  .dict-input {{
    width: 100%;
    height: 38px;
    padding: 0 12px;
    border-radius: 8px;
    border: 1px solid var(--rule);
    background: var(--ground);
    color: var(--ink);
    font-size: 14px;
    margin-bottom: 10px;
  }}
  .dict-input:focus {{ outline: 2px solid var(--primary); border-color: var(--primary); }}
  .dict-list {{ display: flex; flex-direction: column; }}
  .dict-row {{
    padding: 10px 20px;
    border: none;
    border-bottom: 1px solid var(--rule);
    background: transparent;
    text-align: left;
    cursor: pointer;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
  }}
  .dict-row:hover {{ background: var(--ground); }}
  .dict-row-cs {{ font-size: 13.5px; font-weight: 600; color: var(--ink); }}
  .dict-row-la {{ font-family: var(--font-latin); font-style: italic; font-size: 12px; color: var(--ink-secondary); }}
  .dict-row-mod {{ font-family: var(--font-mono); font-size: 10.5px; color: var(--ink-secondary); white-space: nowrap; }}

  /* STATISTICS */
  .stats-ledger {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    border-top: 1px solid var(--rule);
    border-left: 1px solid var(--rule);
    margin-top: 12px;
  }}
  .stats-cell {{
    padding: 12px;
    border-right: 1px solid var(--rule);
    border-bottom: 1px solid var(--rule);
  }}
  .stats-val {{ font-family: var(--font-mono); font-size: 19px; font-weight: 600; color: var(--ink); font-variant-numeric: tabular-nums; }}
  .stats-lbl {{ font-size: 11.5px; color: var(--ink-secondary); margin-top: 2px; }}

  canvas#statsChartCanvas {{
    display: block;
    width: 100%;
    height: 220px;
    margin-top: 12px;
  }}

  @media (max-width: 980px) {{
    .app-grid {{ grid-template-columns: 1fr; grid-template-rows: auto 1fr auto; }}
    .rail {{ display: none; }}
    .mobile-system-strip {{ display: flex; }}
    .inspector {{ border-left: none; border-top: 1px solid var(--rule); max-height: 44vh; }}
  }}
</style>
</head>
<body>
<div class="preview-shell">
  <div class="app-grid">
    <!-- LEFT COMMITTED COBALT-SLATE RAIL -->
    <aside class="rail" aria-label="Hlavní navigace">
      <div class="rail-brand">
        <div class="brand-lockup">
          <div class="brand-mark" aria-hidden="true">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="5" r="2.5"></circle>
              <path d="M12 8v8M8 11h8M9.5 21l2.5-5 2.5 5"></path>
            </svg>
          </div>
          <span class="brand-name">Anatomorf</span>
        </div>
        <span class="rail-version">477 · TA2</span>
      </div>

      <nav class="rail-nav">
        <button class="nav-btn active" data-tab="atlas">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path></svg>
          <span>Studijní atlas</span>
        </button>
        <button class="nav-btn" data-tab="quiz">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"></circle><path d="M9.5 9a2.5 2.5 0 0 1 5 0c0 2-2.5 2.2-2.5 4"></path><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>
          <span>Interaktivní kvíz</span>
        </button>
        <button class="nav-btn" data-tab="dictionary">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>
          <span>Slovník</span>
          <span class="nav-badge" id="dictBadgeCount">477</span>
        </button>
        <button class="nav-btn" data-tab="statistics">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg>
          <span>Statistiky</span>
        </button>
      </nav>

      <div class="rail-systems-wrap">
        <div class="rail-heading">
          <span>Anatomické soustavy</span>
          <span>Počet</span>
        </div>
        <div id="systemIndexList"></div>
      </div>

      <div class="rail-rank">
        <div class="rail-rank-top">
          <span class="rail-rank-title" id="railRankTitle">Úroveň 1 · Začátečník I</span>
          <span class="rail-rank-xp" id="railRankXP">0 XP</span>
        </div>
        <div class="rail-rank-track"><div class="rail-rank-fill" id="railRankFill" style="width: 4%"></div></div>
      </div>
    </aside>

    <!-- CENTER HTML5 CANVAS LIGHTBOX -->
    <main class="stage">
      <div class="mobile-system-strip" id="mobileSystemStrip"></div>

      <header class="stage-toolbar">
        <div class="plate-title-group">
          <button id="sidebarToggleBtn" class="sidebar-toggle-btn" title="Skrýt / zobrazit postranní panel ([)" aria-label="Skrýt nebo zobrazit postranní panel" aria-expanded="true">
            <svg width="16" height="16" viewBox="0 0 18 18" fill="none" aria-hidden="true">
              <rect x="2" y="3" width="14" height="12" rx="2.2" stroke="currentColor" stroke-width="1.5"/>
              <line x1="6.5" y1="3.5" x2="6.5" y2="14.5" stroke="currentColor" stroke-width="1.5"/>
              <line x1="3.8" y1="6.5" x2="5" y2="6.5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
              <line x1="3.8" y1="9" x2="5" y2="9" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
              <line x1="3.8" y1="11.5" x2="5" y2="11.5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
            </svg>
          </button>
          <h1 class="plate-title" id="plateTitle">Kostra – zepředu</h1>
          <span class="plate-meta-mono" id="plateMetaMono">1.0× · Anterior</span>
        </div>
        <div class="toolbar-controls">
          <select id="labelModeSelect" class="tool-select" aria-label="Popisky v atlasu">
            <option value="none">Bez popisků</option>
            <option value="cs">Popisky: ČJ</option>
            <option value="la">Popisky: LA</option>
            <option value="both" selected>Popisky: ČJ + LA</option>
          </select>
          <button id="knowledgeToggleBtn" class="tool-btn" title="Mapa znalostí">Znalosti</button>
          <button id="themeToggleBtn" class="tool-btn" title="Přepnout vzhled">Tmavý</button>
          <div class="segmented" aria-label="Náhled zařízení">
            <button data-vp="workbench" class="active">Plný</button>
            <button data-vp="ipad">iPad</button>
            <button data-vp="iphone">iPhone</button>
          </div>
        </div>
      </header>

      <div class="canvas-container" id="canvasContainer">
        <canvas id="anatomyCanvas"></canvas>

        <div class="canvas-hover-pill" id="hoverPill" aria-live="polite">
          <div class="hover-cs" id="hoverCs"></div>
          <div class="hover-la" id="hoverLa"></div>
          <div class="hover-side" id="hoverSide"></div>
        </div>

        <div class="knowledge-legend" id="knowledgeLegend">
          <span class="legend-item"><span class="legend-dot" style="background:#94A3B8"></span>Neprocvičeno</span>
          <span class="legend-item"><span class="legend-dot" style="background:#E67E22"></span>Seznamování</span>
          <span class="legend-item"><span class="legend-dot" style="background:#D4AC0D"></span>Procvičování</span>
          <span class="legend-item"><span class="legend-dot" style="background:#0EA5E9"></span>Zvládnuto</span>
          <span class="legend-item"><span class="legend-dot" style="background:#6366F1"></span>Výborně</span>
        </div>

        <div class="canvas-float-zoom" aria-label="Ovládání přiblížení">
          <button id="zoomInBtn" title="Přiblížit">+</button>
          <button id="zoomOutBtn" title="Oddálit">−</button>
          <button id="zoomResetBtn" title="Obnovit výchozí měřítko">1.0×</button>
        </div>
      </div>

      <div class="perspective-bar" id="perspectiveBar" aria-label="Pohledy a řezy"></div>
    </main>

    <!-- RIGHT CONTEXTUAL INSPECTOR / QUIZ / DICTIONARY / STATS -->
    <aside class="inspector" id="inspectorPanel" aria-label="Detail a ovládání"></aside>
  </div>
</div>

<script id="anatomorf-data" type="application/json">{embedded_data}</script>
<script>
(() => {{
  const DATA = JSON.parse(document.getElementById('anatomorf-data').textContent);
  const STRUCTURES = DATA.catalog;
  const STRUCTURES_BY_ID = Object.fromEntries(STRUCTURES.map(s => [s.id, s]));
  const PLATE_INDEX = DATA.index;
  const PLATES = DATA.plates;

  const MODULES = [
    {{ id: 'skeletal', cs: 'Kosterní soustava', la: 'Systema skeletale', accent: '#C9B68B', verb: 'kost' }},
    {{ id: 'organs', cs: 'Vnitřní orgány', la: 'Viscera', accent: '#8E2944', verb: 'orgán' }},
    {{ id: 'arteries', cs: 'Tepenná soustava', la: 'Systema arteriosum', accent: '#C83232', verb: 'tepnu' }},
    {{ id: 'brain', cs: 'Mozek', la: 'Encephalon', accent: '#6B46A3', verb: 'strukturu mozku' }},
    {{ id: 'muscles', cs: 'Svalová soustava', la: 'Systema musculare', accent: '#B65038', verb: 'sval' }},
    {{ id: 'nerves', cs: 'Nervová soustava', la: 'Systema nervosum', accent: '#C89412', verb: 'nerv' }},
    {{ id: 'veins', cs: 'Žilní soustava', la: 'Systema venosum', accent: '#1F63B0', verb: 'žílu' }},
    {{ id: 'lymphatic', cs: 'Lymfatická soustava', la: 'Systema lymphoideum', accent: '#2B7A54', verb: 'lymfatickou strukturu' }}
  ];
  const MODULE_MAP = Object.fromEntries(MODULES.map(m => [m.id, m]));

  const PERSPECTIVE_CS = {{
    anterior: 'Zepředu', posterior: 'Zezadu', lateral_left: 'Z boku', lateral_right: 'Pravý bok',
    superior: 'Shora', inferior: 'Zdola', sagittal_section: 'Sagittální řez',
    coronal_section: 'Frontální řez', horizontal_section: 'Příčný řez'
  }};
  const REGION_CS = {{
    whole_body: 'Celé tělo', head_neck: 'Hlava a krk', thorax: 'Hrudník', abdomen: 'Břicho',
    pelvis: 'Pánev', spine: 'Páteř', upper_limb: 'Horní končetiny', lower_limb: 'Dolní končetiny',
    hand: 'Ruka', foot: 'Chodidlo'
  }};
  const DIFF_CS = {{ easy: 'Lehká', medium: 'Střední', hard: 'Těžká' }};
  const RANKS = ['Začátečník','Student anatomie','Badatel','Znalec anatomie','Anatom','Pokročilý anatom','Specialista','Expert anatomie','Mistr anatomie','Velmistr anatomie'];
  const ROMAN = ['I','II','III','IV','V'];

  // Application State
  const state = {{
    tab: 'atlas', // atlas | quiz | dictionary | statistics
    moduleId: 'skeletal',
    plateId: 'skeleton_anterior',
    activeLayer: 'superficial',
    selectedStructureId: 'femur',
    hoveredElement: null,
    labelMode: 'both',
    showKnowledge: false,
    theme: 'light',
    viewport: 'workbench',
    zoom: 1.0,
    focusX: 0.5,
    focusY: 0.5,
    xp: 145,
    bestStreak: 6,
    streak: 0,
    bookmarks: new Set(['femur', 'scapula', 'cor', 'hippocampus', 'aorta']),
    progress: {{
      femur: {{ c: 4, w: 0, s: 4 }},
      cranium: {{ c: 3, w: 0, s: 3 }},
      clavicula: {{ c: 2, w: 1, s: 1 }},
      scapula: {{ c: 1, w: 2, s: 0 }},
      sternum: {{ c: 6, w: 0, s: 6 }},
      cor: {{ c: 4, w: 0, s: 4 }},
      hepar: {{ c: 2, w: 1, s: 1 }},
      aorta: {{ c: 3, w: 0, s: 3 }},
      lobus_frontalis: {{ c: 3, w: 0, s: 3 }},
      m_biceps_brachii: {{ c: 2, w: 0, s: 2 }},
      n_ischiadicus: {{ c: 1, w: 1, s: 0 }},
      v_cava_superior: {{ c: 2, w: 0, s: 2 }},
      ductus_thoracicus: {{ c: 1, w: 0, s: 1 }}
    }},
    dictQuery: '',
    quizConfig: {{ count: 10, difficulty: 'all', terminology: 'both' }},
    quiz: null
  }};

  // Precompile Path2D cache per plate for 60fps canvas rendering & exact hit testing
  const compiledPlateCache = new Map();
  function getCompiledPlate(plateId) {{
    if (compiledPlateCache.has(plateId)) return compiledPlateCache.get(plateId);
    const raw = PLATES[plateId];
    const compiled = {{
      raw,
      context: raw.contextPaths.map(c => ({{ ...c, path: new Path2D(c.svgPath) }})),
      elements: raw.elements
        .slice()
        .sort((a, b) => a.zIndex - b.zIndex)
        .map(el => ({{ ...el, path: new Path2D(el.svgPath) }}))
    }};
    compiledPlateCache.set(plateId, compiled);
    return compiled;
  }}

  function rankForXP(xp) {{
    let lvl = 1;
    for (let l = 2; l <= 100; l++) {{
      const req = 80 * (l - 1) + 18 * (l - 1) * (l - 1);
      if (xp >= req) lvl = l; else break;
    }}
    const minXP = lvl === 1 ? 0 : 80 * (lvl - 1) + 18 * (lvl - 1) * (lvl - 1);
    const nextXP = lvl < 100 ? 80 * lvl + 18 * lvl * lvl : minXP;
    const rankTitle = RANKS[Math.floor((lvl - 1) / 10)];
    const roman = ROMAN[Math.floor(((lvl - 1) % 10) / 2)];
    const frac = lvl < 100 ? Math.max(0.03, (xp - minXP) / Math.max(1, nextXP - minXP)) : 1;
    return {{ level: lvl, full: `${{rankTitle}} ${{roman}}`, frac, nextXP }};
  }}

  function masteryOf(sid) {{
    const p = state.progress[sid];
    if (!p || (p.c + p.w) === 0) return {{ id: 'unpracticed', cs: 'Neprocvičeno', color: '#94A3B8' }};
    const acc = p.c / (p.c + p.w);
    if (p.c >= 6 && p.s >= 4 && acc >= 0.88) return {{ id: 'expert', cs: 'Výborně zvládnuto', color: '#6366F1' }};
    if (p.c >= 3 && p.s >= 2 && acc >= 0.75) return {{ id: 'mastered', cs: 'Zvládnuto', color: '#0EA5E9' }};
    if (p.c >= 1) return {{ id: 'practicing', cs: 'Procvičování', color: '#D4AC0D' }};
    return {{ id: 'familiarizing', cs: 'Seznamování', color: '#E67E22' }};
  }}

  function normText(str) {{
    return str.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase().trim();
  }}

  // Canvas Setup & Coordinate Math
  const canvas = document.getElementById('anatomyCanvas');
  const ctx = canvas.getContext('2d');
  const container = document.getElementById('canvasContainer');

  function getCanvasTransform(plate) {{
    const rect = container.getBoundingClientRect();
    const w = Math.max(1, rect.width);
    const h = Math.max(1, rect.height);
    const vb = plate.viewBox;
    const pad = 28;
    const fitScale = Math.min((w - pad * 2) / vb.width, (h - pad * 2) / vb.height);
    const scale = fitScale * state.zoom;
    const fcx = vb.x + state.focusX * vb.width;
    const fcy = vb.y + state.focusY * vb.height;
    const tx = w * 0.5 - fcx * scale;
    const ty = h * 0.5 - fcy * scale;
    return {{ w, h, scale, tx, ty, vb }};
  }}

  function viewToCanvas(vx, vy, tf) {{
    return {{ x: (vx - tf.tx) / tf.scale, y: (vy - tf.ty) / tf.scale }};
  }}
  function canvasToView(cx, cy, tf) {{
    return {{ x: cx * tf.scale + tf.tx, y: cy * tf.scale + tf.ty }};
  }}

  // Fair Geometric Hit-Testing (never receives or biases toward quiz target)
  function hitTestAtView(vx, vy) {{
    const compiled = getCompiledPlate(state.plateId);
    const tf = getCanvasTransform(compiled.raw);
    const pt = viewToCanvas(vx, vy, tf);
    const dpr = window.devicePixelRatio || 1;

    ctx.save();
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.translate(tf.tx, tf.ty);
    ctx.scale(tf.scale, tf.scale);

    const hits = [];
    for (const el of compiled.elements) {{
      if (el.layer !== state.activeLayer) continue;
      const isLinear = el.kind === 'vessel_stroke' || el.kind === 'nerve_stroke';
      let directFill = false;
      let strokeHit = false;

      if (!isLinear) {{
        const rule = el.fillRule === 'even_odd' ? 'evenodd' : 'nonzero';
        if (ctx.isPointInPath(el.path, vx * dpr, vy * dpr, rule)) {{
          directFill = true;
        }}
      }}
      if (!directFill) {{
        const baseTol = Math.max(el.hitWidth || 0, isLinear ? 18 : 6);
        ctx.lineWidth = Math.max(el.strokeWidth + 4, baseTol / Math.sqrt(Math.max(0.6, state.zoom)));
        ctx.lineCap = 'round';
        ctx.lineJoin = 'round';
        if (ctx.isPointInStroke(el.path, vx * dpr, vy * dpr)) {{
          strokeHit = true;
        }}
      }}
      if (directFill || strokeHit) {{
        const dist = Math.hypot(pt.x - el.labelAnchor.x, pt.y - el.labelAnchor.y);
        const area = Math.max(1, el.boundingBox.width * el.boundingBox.height);
        hits.push({{ el, directFill, dist, area }});
      }}
    }}
    ctx.restore();

    if (!hits.length) return null;
    hits.sort((a, b) => {{
      if (a.directFill !== b.directFill && Math.abs(a.el.zIndex - b.el.zIndex) <= 2) {{
        return a.directFill ? -1 : 1;
      }}
      if (a.el.zIndex !== b.el.zIndex) return b.el.zIndex - a.el.zIndex;
      if (Math.abs(a.area - b.area) > 250) return a.area - b.area;
      return a.dist - b.dist;
    }});
    return hits[0].el;
  }}

  function visualStateForElement(el) {{
    if (state.tab === 'quiz' && state.quiz) {{
      const sub = state.quiz.submitted;
      if (sub) {{
        if (el.structureId === sub.targetId) return 'correct';
        if (!sub.isCorrect && el.structureId === sub.pickedId) return 'incorrect';
      }}
      if (state.hoveredElement && state.hoveredElement.id === el.id) return 'hover-quiz';
      return 'normal';
    }}
    if (el.structureId === state.selectedStructureId) return 'selected';
    if (state.hoveredElement && state.hoveredElement.structureId === el.structureId) return 'hover';
    if (state.showKnowledge) return 'knowledge';
    return 'normal';
  }}

  function drawCanvas() {{
    const compiled = getCompiledPlate(state.plateId);
    const tf = getCanvasTransform(compiled.raw);
    const dpr = window.devicePixelRatio || 1;
    if (canvas.width !== Math.round(tf.w * dpr) || canvas.height !== Math.round(tf.h * dpr)) {{
      canvas.width = Math.round(tf.w * dpr);
      canvas.height = Math.round(tf.h * dpr);
    }}

    const isDark = state.theme === 'dark';
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, tf.w, tf.h);

    // Subtle lightbox perimeter calibration ticks (surgical instrument precision, not noisy wallpaper)
    ctx.save();
    ctx.strokeStyle = isDark ? 'rgba(147, 167, 188, 0.14)' : 'rgba(15, 29, 43, 0.08)';
    ctx.lineWidth = 1;
    for (let x = 40; x < tf.w - 40; x += 40) {{
      const len = (x % 160 === 0) ? 8 : 4;
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, len); ctx.stroke();
    }}
    for (let y = 40; y < tf.h - 40; y += 40) {{
      const len = (y % 160 === 0) ? 8 : 4;
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(len, y); ctx.stroke();
    }}
    ctx.restore();

    // Transform into anatomical viewBox coordinates
    ctx.save();
    ctx.translate(tf.tx, tf.ty);
    ctx.scale(tf.scale, tf.scale);

    // 1. Subtle silhouette context paths
    for (const c of compiled.context) {{
      ctx.save();
      ctx.globalAlpha = isDark ? Math.min(0.4, c.opacity * 1.45) : c.opacity;
      if (c.fillHex) {{ ctx.fillStyle = c.fillHex; ctx.fill(c.path); }}
      if (c.strokeHex) {{
        ctx.strokeStyle = c.strokeHex;
        ctx.lineWidth = c.strokeWidth / Math.sqrt(Math.max(1, state.zoom));
        ctx.stroke(c.path);
      }}
      ctx.restore();
    }}

    // 2. Interactive anatomical structures on activeLayer
    const badgeQueue = [];
    for (const el of compiled.elements) {{
      if (el.layer !== state.activeLayer) continue;
      const vs = visualStateForElement(el);
      const isLinear = el.kind === 'vessel_stroke' || el.kind === 'nerve_stroke';
      const rule = el.fillRule === 'even_odd' ? 'evenodd' : 'nonzero';

      let fill = el.fillHex;
      let fillAlpha = isLinear ? 0 : 0.90;
      let stroke = el.strokeHex || (isDark ? '#DCE6F0' : '#263646');
      let strokeMult = 1.0;
      let dash = [];

      if (vs === 'selected') {{
        fill = '#1754A0'; fillAlpha = isLinear ? 0 : 0.42;
        stroke = isDark ? '#6BA5EC' : '#0E3C76'; strokeMult = 2.3;
      }} else if (vs === 'hover') {{
        fillAlpha = isLinear ? 0 : 0.98;
        stroke = isDark ? '#93C5FD' : '#1754A0'; strokeMult = 1.9;
      }} else if (vs === 'hover-quiz') {{
        stroke = isDark ? '#E2E8F0' : '#132232'; strokeMult = 1.8;
      }} else if (vs === 'correct') {{
        fill = '#1B7A4B'; fillAlpha = isLinear ? 0 : 0.78;
        stroke = isDark ? '#4ADE80' : '#0E5A35'; strokeMult = 2.6;
        badgeQueue.push({{ el, type: 'correct' }});
      }} else if (vs === 'incorrect') {{
        fill = '#C0292B'; fillAlpha = isLinear ? 0 : 0.75;
        stroke = isDark ? '#F87171' : '#8B1719'; strokeMult = 2.6;
        dash = [6 / Math.sqrt(state.zoom), 4 / Math.sqrt(state.zoom)];
        badgeQueue.push({{ el, type: 'incorrect' }});
      }} else if (vs === 'knowledge') {{
        const m = masteryOf(el.structureId);
        fill = m.color; fillAlpha = isLinear ? 0 : 0.56;
        stroke = m.color; strokeMult = 1.4;
      }}

      ctx.save();
      if (!isLinear && fill && fillAlpha > 0) {{
        ctx.globalAlpha = fillAlpha;
        ctx.fillStyle = fill;
        ctx.fill(el.path, rule);
      }}
      ctx.globalAlpha = 1;
      ctx.strokeStyle = stroke;
      ctx.lineWidth = Math.max(1.0, el.strokeWidth * strokeMult) / Math.pow(Math.max(1, state.zoom), 0.45);
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
      ctx.setLineDash(dash);
      ctx.stroke(el.path);
      ctx.restore();
    }}
    ctx.restore();

    // 3. Non-color feedback icons (drawn vector checkmark & cross in screen space)
    for (const b of badgeQueue) {{
      const p = canvasToView(b.el.labelAnchor.x, b.el.labelAnchor.y, tf);
      ctx.save();
      ctx.beginPath();
      ctx.arc(p.x, p.y, 11, 0, Math.PI * 2);
      ctx.fillStyle = b.type === 'correct' ? '#1B7A4B' : '#C0292B';
      ctx.fill();
      ctx.strokeStyle = '#FFFFFF';
      ctx.lineWidth = 2;
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
      ctx.beginPath();
      if (b.type === 'correct') {{
        ctx.moveTo(p.x - 4.5, p.y + 0.5); ctx.lineTo(p.x - 1.2, p.y + 3.8); ctx.lineTo(p.x + 5, p.y - 3.5);
      }} else {{
        ctx.moveTo(p.x - 3.8, p.y - 3.8); ctx.lineTo(p.x + 3.8, p.y + 3.8);
        ctx.moveTo(p.x + 3.8, p.y - 3.8); ctx.lineTo(p.x - 3.8, p.y + 3.8);
      }}
      ctx.stroke();
      ctx.restore();
    }}

    // 4. Collision-free Study Mode callout labels with leader lines directly on HTML5 Canvas
    if (state.tab !== 'quiz' && state.labelMode !== 'none') {{
      drawStudyLabels(compiled, tf, isDark);
    }}

    // Update top meta readout
    document.getElementById('plateTitle').textContent = compiled.raw.titleCs;
    document.getElementById('plateMetaMono').textContent = `${{state.zoom.toFixed(1)}}× · ${{PERSPECTIVE_CS[compiled.raw.perspective] || compiled.raw.perspective}}`;
    document.getElementById('zoomResetBtn').textContent = `${{state.zoom.toFixed(1)}}×`;
  }}

  function drawStudyLabels(compiled, tf, isDark) {{
    // Pick one representative element per structure
    const rep = new Map();
    for (const el of compiled.elements) {{
      if (el.layer !== state.activeLayer) continue;
      const area = el.boundingBox.width * el.boundingBox.height;
      const prev = rep.get(el.structureId);
      if (!prev || area > prev.area) rep.set(el.structureId, {{ el, area }});
    }}
    const diffRank = {{ easy: 0, medium: 1, hard: 2 }};
    const sorted = Array.from(rep.values()).sort((a, b) => {{
      if (a.el.structureId === state.selectedStructureId) return -1;
      if (b.el.structureId === state.selectedStructureId) return 1;
      const da = diffRank[STRUCTURES_BY_ID[a.el.structureId]?.difficulty || 'hard'];
      const db = diffRank[STRUCTURES_BY_ID[b.el.structureId]?.difficulty || 'hard'];
      if (da !== db) return da - db;
      return b.area - a.area;
    }});

    const maxLabels = state.zoom < 1.35 ? 10 : state.zoom < 2.1 ? 18 : 30;
    const occupied = [];
    let count = 0;

    for (const item of sorted) {{
      if (count >= maxLabels) break;
      const s = STRUCTURES_BY_ID[item.el.structureId];
      if (!s) continue;
      if (s.difficulty === 'hard' && state.zoom < 1.5 && s.id !== state.selectedStructureId) continue;

      const anchor = canvasToView(item.el.labelAnchor.x, item.el.labelAnchor.y, tf);
      if (anchor.x < 16 || anchor.x > tf.w - 16 || anchor.y < 16 || anchor.y > tf.h - 16) continue;

      const primary = state.labelMode === 'la' ? s.names.la : s.names.cs;
      const secondary = state.labelMode === 'both' ? s.names.la : null;

      ctx.font = '600 11.5px "Albert Sans", sans-serif';
      const w1 = ctx.measureText(primary).width;
      ctx.font = 'italic 10.5px "Source Serif 4", Georgia, serif';
      const w2 = secondary ? ctx.measureText(secondary).width : 0;
      const boxW = Math.min(182, Math.max(w1, w2) + 18);
      const boxH = secondary ? 34 : 22;

      const sideSign = anchor.x < tf.w * 0.5 ? -1 : 1;
      const offsets = [
        [sideSign * (boxW * 0.5 + 34), -4],
        [sideSign * (boxW * 0.5 + 34), 22],
        [sideSign * (boxW * 0.5 + 34), -28],
        [-sideSign * (boxW * 0.5 + 34), -4],
        [0, -boxH - 22]
      ];

      let placed = null;
      for (const [dx, dy] of offsets) {{
        const cx = anchor.x + dx;
        const cy = anchor.y + dy;
        const r = {{ x: cx - boxW * 0.5, y: cy - boxH * 0.5, w: boxW, h: boxH }};
        if (r.x < 10 || r.x + r.w > tf.w - 60 || r.y < 10 || r.y + r.h > tf.h - 12) continue;
        const collides = occupied.some(o => !(r.x + r.w + 5 < o.x || r.x > o.x + o.w + 5 || r.y + r.h + 5 < o.y || r.y > o.y + o.h + 5));
        if (!collides) {{ placed = {{ r, cx, cy }}; break; }}
      }}
      if (!placed) continue;
      occupied.push(placed.r);
      count++;

      const isSel = s.id === state.selectedStructureId;
      // Leader line
      ctx.save();
      ctx.strokeStyle = isSel ? '#1754A0' : (isDark ? 'rgba(200, 214, 229, 0.35)' : 'rgba(15, 29, 43, 0.25)');
      ctx.lineWidth = isSel ? 1.5 : 1;
      ctx.beginPath();
      ctx.moveTo(anchor.x, anchor.y);
      ctx.lineTo(placed.cx, placed.cy);
      ctx.stroke();

      ctx.fillStyle = isSel ? '#1754A0' : (isDark ? '#93A7BC' : '#4A5E73');
      ctx.beginPath();
      ctx.arc(anchor.x, anchor.y, 2.8, 0, Math.PI * 2);
      ctx.fill();

      // Label plate
      const {{ x, y, w, h }} = placed.r;
      ctx.fillStyle = isSel ? '#132232' : (isDark ? '#1A2634' : '#FFFFFF');
      ctx.strokeStyle = isSel ? '#132232' : (isDark ? '#32455A' : '#D4DCE4');
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.roundRect(x, y, w, h, 6);
      ctx.fill();
      ctx.stroke();

      ctx.textAlign = 'left';
      ctx.textBaseline = 'top';
      ctx.font = state.labelMode === 'la' ? 'italic 500 11.5px "Source Serif 4", serif' : '600 11.5px "Albert Sans", sans-serif';
      ctx.fillStyle = isSel ? '#FFFFFF' : (isDark ? '#EDF2F7' : '#0F1D2B');
      ctx.fillText(primary, x + 8, y + (secondary ? 4 : 5), w - 16);
      if (secondary) {{
        ctx.font = 'italic 10.5px "Source Serif 4", Georgia, serif';
        ctx.fillStyle = isSel ? '#B8CEE4' : (isDark ? '#93A7BC' : '#4A5E73');
        ctx.fillText(secondary, x + 8, y + 18, w - 16);
      }}
      ctx.restore();
    }}
  }}

  // Navigation & Plate Switching
  function selectModule(moduleId, resetPlate = true) {{
    state.moduleId = moduleId;
    if (resetPlate) {{
      const modPlates = PLATE_INDEX.filter(p => p.moduleId === moduleId);
      const preferred = modPlates.find(p => p.perspective === 'anterior') || modPlates[0];
      if (preferred) {{
        state.plateId = preferred.id;
        state.activeLayer = preferred.defaultLayer;
        state.zoom = 1.0; state.focusX = 0.5; state.focusY = 0.5;
        const firstEl = PLATES[preferred.id].elements.find(e => e.layer === preferred.defaultLayer);
        if (firstEl && state.tab !== 'quiz') state.selectedStructureId = firstEl.structureId;
      }}
    }}
    renderAll();
  }}

  function focusStructure(structureId) {{
    const s = STRUCTURES_BY_ID[structureId];
    if (!s) return;
    state.selectedStructureId = structureId;
    const prefMod = s.modules.includes(state.moduleId) ? state.moduleId : s.modules[0];
    const candidates = PLATE_INDEX.filter(p => p.structureIds.includes(structureId));
    candidates.sort((a, b) => {{
      const am = a.moduleId === prefMod ? 1 : 0;
      const bm = b.moduleId === prefMod ? 1 : 0;
      if (am !== bm) return bm - am;
      return a.structureIds.length - b.structureIds.length;
    }});
    if (candidates[0]) {{
      state.moduleId = candidates[0].moduleId;
      state.plateId = candidates[0].id;
      const el = PLATES[candidates[0].id].elements.find(e => e.structureId === structureId);
      if (el) {{
        state.activeLayer = el.layer;
        const vb = PLATES[candidates[0].id].viewBox;
        state.focusX = Math.max(0.12, Math.min(0.88, (el.labelAnchor.x - vb.x) / vb.width));
        state.focusY = Math.max(0.12, Math.min(0.88, (el.labelAnchor.y - vb.y) / vb.height));
        state.zoom = Math.max(1.5, Math.min(2.2, state.zoom));
      }}
    }}
    renderAll();
  }}

  // Quiz Engine (live in-canvas)
  function startQuizForCurrentModule() {{
    const pool = STRUCTURES.filter(s => {{
      if (!s.modules.includes(state.moduleId)) return false;
      if (state.quizConfig.difficulty !== 'all' && s.difficulty !== state.quizConfig.difficulty) return false;
      return s.representations && s.representations.length > 0;
    }});
    const shuffled = pool.slice().sort(() => Math.random() - 0.5);
    const queue = shuffled.slice(0, Math.min(state.quizConfig.count, shuffled.length));
    if (!queue.length) return;
    state.quiz = {{
      queue,
      index: 0,
      correct: 0,
      incorrect: 0,
      assisted: 0,
      hintStage: 0,
      submitted: null,
      finished: false
    }};
    state.tab = 'quiz';
    // Reset to anterior overview without spoiling exact target perspective
    const modPlates = PLATE_INDEX.filter(p => p.moduleId === state.moduleId);
    const overview = modPlates.find(p => p.perspective === 'anterior') || modPlates[0];
    if (overview) {{
      state.plateId = overview.id;
      state.activeLayer = overview.defaultLayer;
      state.zoom = 1.0; state.focusX = 0.5; state.focusY = 0.5;
    }}
    renderAll();
  }}

  function handleCanvasQuizTap(el) {{
    if (!state.quiz || state.quiz.finished || state.quiz.submitted) return;
    const target = state.quiz.queue[state.quiz.index];
    const isCorrect = el.structureId === target.id;
    const isAssisted = isCorrect && state.quiz.hintStage > 0;

    const prev = state.progress[target.id] || {{ c: 0, w: 0, s: 0 }};
    let earnedXP = 0;
    if (isCorrect) {{
      const base = target.difficulty === 'hard' ? 25 : target.difficulty === 'medium' ? 15 : 10;
      earnedXP = isAssisted ? Math.round(base * 0.4) : base;
      state.xp += earnedXP;
      if (isAssisted) {{
        state.quiz.assisted++;
        state.streak = 0;
      }} else {{
        state.quiz.correct++;
        state.streak++;
        state.bestStreak = Math.max(state.bestStreak, state.streak);
        prev.c++; prev.s++;
      }}
    }} else {{
      state.quiz.incorrect++;
      state.streak = 0;
      prev.w++; prev.s = 0;
    }}
    state.progress[target.id] = prev;
    state.quiz.submitted = {{
      targetId: target.id,
      pickedId: el.structureId,
      isCorrect,
      isAssisted,
      earnedXP
    }};
    renderAll();
  }}

  // Render UI Chrome
  function renderRail() {{
    const rank = rankForXP(state.xp);
    document.getElementById('railRankTitle').textContent = `Úroveň ${{rank.level}} · ${{rank.full}}`;
    document.getElementById('railRankXP').textContent = `${{state.xp}} XP`;
    document.getElementById('railRankFill').style.width = `${{Math.round(rank.frac * 100)}}%`;

    document.querySelectorAll('.nav-btn').forEach(btn => {{
      btn.classList.toggle('active', btn.dataset.tab === state.tab);
    }});

    const listEl = document.getElementById('systemIndexList');
    const mobileStrip = document.getElementById('mobileSystemStrip');
    listEl.innerHTML = '';
    mobileStrip.innerHTML = '';

    for (const mod of MODULES) {{
      const items = STRUCTURES.filter(s => s.modules.includes(mod.id));
      const mastered = items.filter(s => ['mastered', 'expert'].includes(masteryOf(s.id).id)).length;
      const pct = items.length ? Math.round((mastered / items.length) * 100) : 0;

      const btn = document.createElement('button');
      btn.className = 'sys-row' + (state.moduleId === mod.id ? ' active' : '');
      btn.innerHTML = `
        <span class="sys-dot" style="background:${{mod.accent}}"></span>
        <span class="sys-meta">
          <div class="sys-name">${{mod.cs}}</div>
          <div class="sys-latin">${{mod.la}}</div>
        </span>
        <span class="sys-count">${{items.length}}</span>
        <span class="sys-bar"><span class="sys-bar-fill" style="width:${{Math.max(pct, mastered > 0 ? 4 : 0)}}%;background:${{mod.accent}}"></span></span>
      `;
      btn.onclick = () => {{
        if (state.tab === 'quiz') state.quiz = null;
        selectModule(mod.id, true);
      }};
      listEl.appendChild(btn);

      const chip = document.createElement('button');
      chip.className = 'persp-chip' + (state.moduleId === mod.id ? ' active' : '');
      chip.textContent = mod.cs;
      chip.onclick = () => selectModule(mod.id, true);
      mobileStrip.appendChild(chip);
    }}
  }}

  function renderPerspectiveBar() {{
    const bar = document.getElementById('perspectiveBar');
    const modPlates = PLATE_INDEX.filter(p => p.moduleId === state.moduleId);
    bar.innerHTML = '';
    for (const p of modPlates) {{
      const btn = document.createElement('button');
      btn.className = 'persp-chip' + (p.id === state.plateId ? ' active' : '');
      const COMPACT_PLATE_LABEL = {{
        skeleton_skull_anterior: 'Lebka · Zepředu',
        skeleton_skull_lateral: 'Lebka · Z boku',
        skeleton_spine_lateral: 'Páteř',
        skeleton_hand_anterior: 'Ruka',
        skeleton_foot_superior: 'Chodidlo',
        skeleton_pelvis_anterior: 'Pánev',
        organs_heart_section: 'Srdce · Řez',
        organs_kidney_section: 'Ledvina · Řez',
        organs_digestive_section: 'Trávicí soustava',
        arteries_coronary: 'Věnčité tepny',
        arteries_cerebral: 'Willisův okruh',
        nerves_cranial: 'Hlavové nervy',
        nerves_plexuses: 'Nervové pleteně',
        veins_portal: 'Portální systém',
        lymphatic_thorax_detail: 'Hrudní mízovod'
      }};
      let label = COMPACT_PLATE_LABEL[p.id] || PERSPECTIVE_CS[p.perspective] || p.perspective;
      if (!COMPACT_PLATE_LABEL[p.id]) {{
        if (p.sexVariant === 'male') label = `Muž · ${{label}}`;
        else if (p.sexVariant === 'female') label = `Žena · ${{label}}`;
        else if (p.regionId !== 'whole_body') label = `${{REGION_CS[p.regionId] || p.regionId}} · ${{label}}`;
        else if (p.defaultLayer === 'deep') label = `${{label}} (hluboká)`;
      }}
      btn.textContent = label;
      btn.onclick = () => {{
        state.plateId = p.id;
        state.activeLayer = p.defaultLayer;
        state.zoom = 1.0; state.focusX = 0.5; state.focusY = 0.5;
        renderAll();
      }};
      bar.appendChild(btn);
    }}
    const activePlate = PLATES[state.plateId];
    if (activePlate && activePlate.availableLayers.length > 1) {{
      const sep = document.createElement('span');
      sep.style.cssText = 'width:1px;height:20px;background:var(--rule);margin:0 4px;flex-shrink:0;';
      bar.appendChild(sep);
      for (const layer of activePlate.availableLayers) {{
        const lbtn = document.createElement('button');
        lbtn.className = 'persp-chip' + (layer === state.activeLayer ? ' active' : '');
        lbtn.textContent = layer === 'deep' ? 'Hluboká vrstva' : 'Povrchová vrstva';
        lbtn.onclick = () => {{ state.activeLayer = layer; renderAll(); }};
        bar.appendChild(lbtn);
      }}
    }}
  }}

  function renderInspector() {{
    const panel = document.getElementById('inspectorPanel');
    if (state.tab === 'quiz') {{
      renderQuizInspector(panel);
    }} else if (state.tab === 'dictionary') {{
      renderDictionaryInspector(panel);
    }} else if (state.tab === 'statistics') {{
      renderStatisticsInspector(panel);
    }} else {{
      renderAtlasInspector(panel);
    }}
  }}

  function renderAtlasInspector(panel) {{
    const s = STRUCTURES_BY_ID[state.selectedStructureId] || STRUCTURES[0];
    const mod = MODULE_MAP[s.modules[0]];
    const m = masteryOf(s.id);
    const isBm = state.bookmarks.has(s.id);
    const rels = (s.relatedStructureIds || []).map(id => STRUCTURES_BY_ID[id]).filter(Boolean);
    const kids = (s.childStructureIds || []).map(id => STRUCTURES_BY_ID[id]).filter(Boolean);

    panel.innerHTML = `
      <div class="inspector-section">
        <div class="specimen-title">${{s.names.cs}}</div>
        <div class="specimen-latin">${{s.names.la}}</div>
        <div class="specimen-en">Anglicky: ${{s.names.en}}</div>
        <div class="meta-row">
          <span class="meta-tag"><span class="legend-dot" style="background:${{mod.accent}}"></span>${{mod.cs}}</span>
          <span class="meta-tag">${{REGION_CS[s.regionIds[0]] || s.regionIds[0]}}</span>
          <span class="meta-tag">${{DIFF_CS[s.difficulty]}}</span>
          <span class="meta-tag"><span class="legend-dot" style="background:${{m.color}}"></span>${{m.cs}}</span>
        </div>
        <div class="btn-row" style="margin-top:14px">
          <button class="btn-primary" id="startModuleQuizBtn">Spustit kvíz</button>
          <button class="btn-secondary" id="toggleBmBtn" style="width:auto;padding:0 12px" title="Uložit záložku">${{isBm ? 'Uloženo' : 'Uložit'}}</button>
        </div>
      </div>

      <div class="inspector-section">
        <div class="field-label">Popis</div>
        <p class="field-body">${{s.description.cs}}</p>
        <div class="field-label">Funkce</div>
        <p class="field-body">${{s.function.cs}}</p>
        <div class="field-label">Uložení</div>
        <p class="field-body">${{s.location.cs}}</p>
      </div>

      ${{kids.length ? `
      <div class="inspector-section">
        <div class="field-label">Podjednotky a části</div>
        <div class="rel-list">
          ${{kids.map(k => `<button class="rel-btn" data-jump="${{k.id}}"><span>${{k.names.cs}}</span><span class="la">${{k.names.la}}</span></button>`).join('')}}
        </div>
      </div>` : ''}}

      ${{rels.length ? `
      <div class="inspector-section">
        <div class="field-label">Související struktury</div>
        <div class="rel-list">
          ${{rels.map(r => `<button class="rel-btn" data-jump="${{r.id}}"><span>${{r.names.cs}}</span><span class="la">${{r.names.la}}</span></button>`).join('')}}
        </div>
      </div>` : ''}}
    `;

    panel.querySelector('#startModuleQuizBtn').onclick = () => startQuizForCurrentModule();
    panel.querySelector('#toggleBmBtn').onclick = () => {{
      if (state.bookmarks.has(s.id)) state.bookmarks.delete(s.id); else state.bookmarks.add(s.id);
      renderInspector();
    }};
    panel.querySelectorAll('[data-jump]').forEach(b => {{
      b.onclick = () => focusStructure(b.dataset.jump);
    }});
  }}

  function renderQuizInspector(panel) {{
    const mod = MODULE_MAP[state.moduleId];
    if (!state.quiz) {{
      panel.innerHTML = `
        <div class="inspector-section">
          <h2 class="specimen-title" style="font-size:20px">${{mod.cs}}</h2>
          <p class="field-body" style="margin-top:6px">Klepni na hledanou strukturu přímo na anatomické tabuli vlevo. Během otázky můžeš libovolně přepínat pohledy a přibližovat.</p>
          <div class="config-grid">
            <div class="config-field">
              <label for="cfgCount">Počet otázek</label>
              <select id="cfgCount">
                <option value="10" ${{state.quizConfig.count === 10 ? 'selected' : ''}}>10 otázek</option>
                <option value="20" ${{state.quizConfig.count === 20 ? 'selected' : ''}}>20 otázek</option>
                <option value="50" ${{state.quizConfig.count === 50 ? 'selected' : ''}}>Všechny (max 50)</option>
              </select>
            </div>
            <div class="config-field">
              <label for="cfgDiff">Obtížnost</label>
              <select id="cfgDiff">
                <option value="all" ${{state.quizConfig.difficulty === 'all' ? 'selected' : ''}}>Vše</option>
                <option value="easy" ${{state.quizConfig.difficulty === 'easy' ? 'selected' : ''}}>Lehká</option>
                <option value="medium" ${{state.quizConfig.difficulty === 'medium' ? 'selected' : ''}}>Střední</option>
                <option value="hard" ${{state.quizConfig.difficulty === 'hard' ? 'selected' : ''}}>Těžká</option>
              </select>
            </div>
            <div class="config-field" style="grid-column:span 2">
              <label for="cfgTerm">Názvosloví otázek</label>
              <select id="cfgTerm">
                <option value="both" ${{state.quizConfig.terminology === 'both' ? 'selected' : ''}}>České a latinské názvosloví</option>
                <option value="cs" ${{state.quizConfig.terminology === 'cs' ? 'selected' : ''}}>České názvosloví</option>
                <option value="la" ${{state.quizConfig.terminology === 'la' ? 'selected' : ''}}>Pouze latinské názvosloví</option>
                <option value="en" ${{state.quizConfig.terminology === 'en' ? 'selected' : ''}}>Anglické názvosloví</option>
              </select>
            </div>
          </div>
          <button class="btn-primary" id="launchQuizBtn">Spustit kvíz</button>
        </div>
      `;
      panel.querySelector('#cfgCount').onchange = e => state.quizConfig.count = Number(e.target.value);
      panel.querySelector('#cfgDiff').onchange = e => state.quizConfig.difficulty = e.target.value;
      panel.querySelector('#cfgTerm').onchange = e => state.quizConfig.terminology = e.target.value;
      panel.querySelector('#launchQuizBtn').onclick = startQuizForCurrentModule;
      return;
    }}

    const q = state.quiz;
    if (q.finished) {{
      const total = q.correct + q.incorrect + q.assisted;
      const acc = total ? Math.round((q.correct / total) * 100) : 0;
      panel.innerHTML = `
        <div class="inspector-section">
          <h2 class="specimen-title">Kvíz dokončen</h2>
          <div class="stats-ledger">
            <div class="stats-cell"><div class="stats-val">${{acc}} %</div><div class="stats-lbl">Úspěšnost (1. pokus)</div></div>
            <div class="stats-cell"><div class="stats-val">${{q.correct}}/${{total}}</div><div class="stats-lbl">Správně bez nápovědy</div></div>
            <div class="stats-cell"><div class="stats-val">${{q.incorrect}}</div><div class="stats-lbl">Chybných odpovědí</div></div>
            <div class="stats-cell"><div class="stats-val">${{q.assisted}}</div><div class="stats-lbl">S nápovědou</div></div>
          </div>
          <div class="btn-row" style="margin-top:16px">
            <button class="btn-primary" id="replayBtn">Hrát znovu</button>
            <button class="btn-secondary" id="backAtlasBtn">Do atlasu</button>
          </div>
        </div>
      `;
      panel.querySelector('#replayBtn').onclick = startQuizForCurrentModule;
      panel.querySelector('#backAtlasBtn').onclick = () => {{ state.quiz = null; state.tab = 'atlas'; renderAll(); }};
      return;
    }}

    const target = q.queue[q.index];
    const answered = q.correct + q.incorrect + q.assisted;
    const acc = answered ? Math.round((q.correct / answered) * 100) : 0;
    const term = state.quizConfig.terminology;
    const promptMain = term === 'la' ? target.names.la : term === 'en' ? target.names.en : target.names.cs;
    const promptSub = term === 'both' ? target.names.la : '';
    const isTargetOnActivePlate = PLATES[state.plateId].elements.some(e => e.structureId === target.id && e.layer === state.activeLayer);

    let feedbackHTML = '';
    if (q.submitted) {{
      const sub = q.submitted;
      const picked = STRUCTURES_BY_ID[sub.pickedId];
      feedbackHTML = `
        <div class="feedback-box ${{sub.isCorrect ? 'correct' : 'incorrect'}}">
          <div class="feedback-head">${{sub.isCorrect ? `Správně! +${{sub.earnedXP}} XP` : 'Nesprávná odpověď'}}</div>
          <div>Správná struktura: <strong>${{target.names.cs}}</strong> – <em>${{target.names.la}}</em></div>
          ${{!sub.isCorrect && picked ? `<div style="margin-top:3px;color:var(--ink-secondary)">Tvoje volba: ${{picked.names.cs}}</div>` : ''}}
          ${{!isTargetOnActivePlate ? `<button class="btn-secondary" id="showCorrectViewBtn" style="margin-top:10px">Zobrazit správnou odpověď</button>` : ''}}
          <button class="btn-primary" id="nextQBtn" style="margin-top:10px">${{q.index + 1 < q.queue.length ? 'Další otázka' : 'Zobrazit výsledky'}}</button>
        </div>
      `;
    }} else if (q.hintStage > 0) {{
      const bestPlate = PLATE_INDEX.find(p => p.structureIds.includes(target.id) && p.moduleId === state.moduleId) || PLATE_INDEX.find(p => p.structureIds.includes(target.id));
      const hintMsg = q.hintStage === 1
        ? `Zkus přepnout na pohled: ${{bestPlate ? bestPlate.titleCs : 'odpovídající pohled'}}.`
        : `Oblast: ${{REGION_CS[target.regionIds[0]] || ''}}. ${{target.location.cs}}`;
      feedbackHTML = `<div class="feedback-box hint"><div class="feedback-head">Nápověda ${{q.hintStage}}/2</div><div>${{hintMsg}}</div></div>`;
    }}

    panel.innerHTML = `
      <div class="inspector-section">
        <div class="quiz-progress-row">
          <span>Otázka ${{q.index + 1}}/${{q.queue.length}}</span>
          <span>Úspěšnost: ${{acc}} %</span>
        </div>
        <div class="quiz-bar"><div class="quiz-bar-fill" style="width:${{Math.round(((q.index + (q.submitted ? 1 : 0)) / q.queue.length) * 100)}}%"></div></div>
        <div class="quiz-prompt-verb">Najdi následující ${{mod.verb}}:</div>
        <div class="quiz-prompt-main" style="${{term === 'la' ? 'font-family:var(--font-latin);font-style:italic' : ''}}">${{promptMain}}</div>
        ${{promptSub ? `<div class="quiz-prompt-sub">${{promptSub}}</div>` : ''}}
        ${{feedbackHTML}}
        ${{!q.submitted ? `
        <div class="btn-row" style="margin-top:16px">
          <button class="btn-secondary" id="hintBtn">Nápověda</button>
          <button class="btn-secondary" id="skipBtn">Přeskočit</button>
        </div>` : ''}}
        <button class="btn-secondary" id="endQuizBtn" style="margin-top:10px">Ukončit kvíz</button>
      </div>
    `;

    if (panel.querySelector('#hintBtn')) {{
      panel.querySelector('#hintBtn').onclick = () => {{ q.hintStage = Math.min(2, q.hintStage + 1); renderInspector(); }};
    }}
    if (panel.querySelector('#skipBtn')) {{
      panel.querySelector('#skipBtn').onclick = () => {{
        q.incorrect++;
        q.submitted = {{ targetId: target.id, pickedId: null, isCorrect: false, isAssisted: false, earnedXP: 0 }};
        renderAll();
      }};
    }}
    if (panel.querySelector('#showCorrectViewBtn')) {{
      panel.querySelector('#showCorrectViewBtn').onclick = () => {{
        const best = PLATE_INDEX.find(p => p.structureIds.includes(target.id) && p.moduleId === state.moduleId) || PLATE_INDEX.find(p => p.structureIds.includes(target.id));
        if (best) {{
          state.plateId = best.id;
          const el = PLATES[best.id].elements.find(e => e.structureId === target.id);
          if (el) state.activeLayer = el.layer;
          renderAll();
        }}
      }};
    }}
    if (panel.querySelector('#nextQBtn')) {{
      panel.querySelector('#nextQBtn').onclick = () => {{
        q.submitted = null; q.hintStage = 0; q.index++;
        if (q.index >= q.queue.length) q.finished = true;
        renderAll();
      }};
    }}
    panel.querySelector('#endQuizBtn').onclick = () => {{ state.quiz = null; renderInspector(); drawCanvas(); }};
  }}

  function renderDictionaryInspector(panel) {{
    const q = normText(state.dictQuery);
    const matches = STRUCTURES.filter(s => {{
      if (!q) return true;
      const hay = normText(`${{s.names.cs}} ${{s.names.la}} ${{s.names.en}} ${{(s.aliases?.cs || []).join(' ')}} ${{(s.aliases?.la || []).join(' ')}}`);
      return q.split(' ').every(tok => hay.includes(tok));
    }}).slice(0, 60);

    panel.innerHTML = `
      <div class="inspector-section" style="padding-bottom:12px">
        <h2 class="specimen-title" style="font-size:19px;margin-bottom:10px">Anatomický slovník</h2>
        <input class="dict-input" id="dictSearchInput" type="search" value="${{state.dictQuery.replace(/"/g, '&quot;')}}" placeholder="Hledej česky, latinsky nebo anglicky…" />
        <div class="plate-meta-mono">Nalezeno ${{matches.length}}${{matches.length === 60 ? '+' : ''}} z ${{STRUCTURES.length}} struktur</div>
      </div>
      <div class="dict-list">
        ${{matches.map(s => `
          <button class="dict-row" data-dict-id="${{s.id}}">
            <div>
              <div class="dict-row-cs">${{s.names.cs}}</div>
              <div class="dict-row-la">${{s.names.la}}</div>
            </div>
            <span class="dict-row-mod">${{MODULE_MAP[s.modules[0]].cs.split(' ')[0]}}</span>
          </button>
        `).join('')}}
      </div>
    `;
    const inp = panel.querySelector('#dictSearchInput');
    inp.oninput = e => {{
      state.dictQuery = e.target.value;
      renderDictionaryInspector(panel);
      const nextInp = panel.querySelector('#dictSearchInput');
      if (nextInp) {{ nextInp.focus(); nextInp.setSelectionRange(state.dictQuery.length, state.dictQuery.length); }}
    }};
    panel.querySelectorAll('[data-dict-id]').forEach(btn => {{
      btn.onclick = () => {{ state.tab = 'atlas'; focusStructure(btn.dataset.dictId); }};
    }});
  }}

  function renderStatisticsInspector(panel) {{
    const practiced = Object.keys(state.progress).length;
    const mastered = STRUCTURES.filter(s => ['mastered', 'expert'].includes(masteryOf(s.id).id)).length;
    let tc = 0, tw = 0;
    Object.values(state.progress).forEach(p => {{ tc += p.c; tw += p.w; }});
    const acc = (tc + tw) ? Math.round((tc / (tc + tw)) * 100) : 0;
    const rank = rankForXP(state.xp);

    panel.innerHTML = `
      <div class="inspector-section">
        <h2 class="specimen-title" style="font-size:20px">Přehled znalostí</h2>
        <p class="field-body" style="margin-top:4px">Úroveň ${{rank.level}} · ${{rank.full}} (${{state.xp}} XP)</p>
        <div class="stats-ledger">
          <div class="stats-cell"><div class="stats-val">${{acc}} %</div><div class="stats-lbl">Úspěšnost (1. pokus)</div></div>
          <div class="stats-cell"><div class="stats-val">${{mastered}}/${{STRUCTURES.length}}</div><div class="stats-lbl">Zvládnuté struktury</div></div>
          <div class="stats-cell"><div class="stats-val">${{practiced}}</div><div class="stats-lbl">Procvičené struktury</div></div>
          <div class="stats-cell"><div class="stats-val">${{state.bestStreak}}</div><div class="stats-lbl">Nejlepší série</div></div>
        </div>
      </div>
      <div class="inspector-section">
        <div class="field-label">Pokrytí podle soustav (HTML5 Canvas)</div>
        <canvas id="statsChartCanvas"></canvas>
      </div>
    `;
    drawStatsChart();
  }}

  function drawStatsChart() {{
    const c = document.getElementById('statsChartCanvas');
    if (!c) return;
    const dpr = window.devicePixelRatio || 1;
    const w = c.clientWidth || 320;
    const h = 220;
    c.width = w * dpr; c.height = h * dpr;
    const g = c.getContext('2d');
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    const isDark = state.theme === 'dark';

    const rowH = 26;
    MODULES.forEach((mod, i) => {{
      const items = STRUCTURES.filter(s => s.modules.includes(mod.id));
      const prac = items.filter(s => state.progress[s.id]).length;
      const frac = items.length ? prac / items.length : 0;
      const y = 8 + i * rowH;

      g.font = '600 11.5px "Albert Sans", sans-serif';
      g.fillStyle = isDark ? '#EDF2F7' : '#0F1D2B';
      g.textAlign = 'left';
      g.textBaseline = 'middle';
      g.fillText(mod.cs.split(' ')[0], 0, y + 9);

      const barX = 88, barW = w - 132;
      g.fillStyle = isDark ? '#223142' : '#EDF1F5';
      g.beginPath(); g.roundRect(barX, y + 4, barW, 10, 5); g.fill();

      g.fillStyle = mod.accent;
      g.beginPath(); g.roundRect(barX, y + 4, Math.max(frac > 0 ? 8 : 0, barW * frac), 10, 5); g.fill();

      g.font = '500 11px "JetBrains Mono", monospace';
      g.fillStyle = isDark ? '#98ABC0' : '#4A5E73';
      g.textAlign = 'right';
      g.fillText(`${{prac}}/${{items.length}}`, w, y + 9);
    }});
  }}

  function renderAll() {{
    renderRail();
    renderPerspectiveBar();
    renderInspector();
    drawCanvas();
  }}

  // Interactive Canvas Pointer / Wheel Events
  let isDragging = false, dragMoved = false, startX = 0, startY = 0, startFX = 0.5, startFY = 0.5;
  const hoverPill = document.getElementById('hoverPill');

  canvas.addEventListener('pointerdown', e => {{
    isDragging = true; dragMoved = false;
    startX = e.clientX; startY = e.clientY;
    startFX = state.focusX; startFY = state.focusY;
    canvas.setPointerCapture(e.pointerId);
  }});

  canvas.addEventListener('pointermove', e => {{
    const rect = canvas.getBoundingClientRect();
    const vx = e.clientX - rect.left;
    const vy = e.clientY - rect.top;

    if (isDragging) {{
      const dx = e.clientX - startX;
      const dy = e.clientY - startY;
      if (Math.hypot(dx, dy) > 5) {{
        dragMoved = true;
        canvas.classList.add('dragging');
        const compiled = getCompiledPlate(state.plateId);
        const tf = getCanvasTransform(compiled.raw);
        state.focusX = Math.max(0.08, Math.min(0.92, startFX - (dx / tf.scale) / tf.vb.width));
        state.focusY = Math.max(0.08, Math.min(0.92, startFY - (dy / tf.scale) / tf.vb.height));
        drawCanvas();
      }}
      return;
    }}

    const hit = hitTestAtView(vx, vy);
    const prevId = state.hoveredElement?.id || null;
    if ((hit?.id || null) !== prevId) {{
      state.hoveredElement = hit;
      drawCanvas();
    }}
    if (hit && state.tab !== 'quiz') {{
      const s = STRUCTURES_BY_ID[hit.structureId];
      if (s) {{
        document.getElementById('hoverCs').textContent = s.names.cs;
        document.getElementById('hoverLa').textContent = s.names.la;
        document.getElementById('hoverSide').textContent = hit.side === 'midline' ? '' : (hit.side === 'left' ? 'Anatomicky vlevo (sinister)' : 'Anatomicky vpravo (dexter)');
        hoverPill.classList.add('visible');
      }}
    }} else {{
      hoverPill.classList.remove('visible');
    }}
  }});

  canvas.addEventListener('pointerup', e => {{
    const wasMoved = dragMoved;
    isDragging = false; dragMoved = false;
    canvas.classList.remove('dragging');
    if (wasMoved) return;

    const rect = canvas.getBoundingClientRect();
    const hit = hitTestAtView(e.clientX - rect.left, e.clientY - rect.top);
    if (!hit) return;

    if (state.tab === 'quiz' && state.quiz) {{
      handleCanvasQuizTap(hit);
    }} else {{
      state.selectedStructureId = hit.structureId;
      if (state.tab === 'dictionary' || state.tab === 'statistics') state.tab = 'atlas';
      renderAll();
    }}
  }});

  canvas.addEventListener('pointerleave', () => {{
    state.hoveredElement = null;
    hoverPill.classList.remove('visible');
    drawCanvas();
  }});

  canvas.addEventListener('wheel', e => {{
    e.preventDefault();
    const factor = e.deltaY < 0 ? 1.14 : 0.88;
    state.zoom = Math.max(1.0, Math.min(5.0, state.zoom * factor));
    if (state.zoom <= 1.02) {{ state.zoom = 1.0; state.focusX = 0.5; state.focusY = 0.5; }}
    drawCanvas();
  }}, {{ passive: false }});

  // Toolbar Bindings
  const sidebarToggleBtn = document.getElementById('sidebarToggleBtn');
  function toggleSidebar() {{
    const collapsed = document.documentElement.dataset.sidebar === 'collapsed';
    document.documentElement.dataset.sidebar = collapsed ? 'expanded' : 'collapsed';
    sidebarToggleBtn.setAttribute('aria-expanded', collapsed ? 'true' : 'false');
    setTimeout(drawCanvas, 230);
  }}
  sidebarToggleBtn.onclick = toggleSidebar;
  window.addEventListener('keydown', e => {{
    if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA' || e.target.tagName === 'SELECT')) return;
    if (e.key === '[' || ((e.metaKey || e.ctrlKey) && e.ctrlKey && e.key.toLowerCase() === 's')) {{
      e.preventDefault();
      toggleSidebar();
    }}
  }});

  document.getElementById('zoomInBtn').onclick = () => {{ state.zoom = Math.min(5.0, state.zoom * 1.35); drawCanvas(); }};
  document.getElementById('zoomOutBtn').onclick = () => {{
    state.zoom = Math.max(1.0, state.zoom / 1.35);
    if (state.zoom <= 1.02) {{ state.zoom = 1.0; state.focusX = 0.5; state.focusY = 0.5; }}
    drawCanvas();
  }};
  document.getElementById('zoomResetBtn').onclick = () => {{ state.zoom = 1.0; state.focusX = 0.5; state.focusY = 0.5; drawCanvas(); }};

  document.getElementById('labelModeSelect').onchange = e => {{ state.labelMode = e.target.value; drawCanvas(); }};
  document.getElementById('knowledgeToggleBtn').onclick = e => {{
    state.showKnowledge = !state.showKnowledge;
    e.currentTarget.classList.toggle('active', state.showKnowledge);
    document.getElementById('knowledgeLegend').classList.toggle('visible', state.showKnowledge);
    drawCanvas();
  }};
  document.getElementById('themeToggleBtn').onclick = e => {{
    state.theme = state.theme === 'light' ? 'dark' : 'light';
    document.documentElement.dataset.theme = state.theme;
    e.currentTarget.textContent = state.theme === 'light' ? 'Tmavý' : 'Světlý';
    renderAll();
  }};

  document.querySelectorAll('.nav-btn').forEach(btn => {{
    btn.onclick = () => {{
      state.tab = btn.dataset.tab;
      renderAll();
    }};
  }});

  document.querySelectorAll('[data-vp]').forEach(btn => {{
    btn.onclick = () => {{
      state.viewport = btn.dataset.vp;
      document.documentElement.dataset.viewport = state.viewport;
      document.querySelectorAll('[data-vp]').forEach(b => b.classList.toggle('active', b === btn));
      setTimeout(drawCanvas, 40);
    }};
  }});

  new ResizeObserver(() => drawCanvas()).observe(container);
  renderAll();
}})();
</script>
</body>
</html>
"""

    out_dir = REPO_ROOT / "Design"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "anatomorf-redesign.html"
    out_file.write_text(html, encoding="utf-8")
    print(f"Built {out_file} ({out_file.stat().st_size / 1024:.1f} KB) with {len(catalog['structures'])} structures and {len(plates)} live canvas plates.")


if __name__ == "__main__":
    build()
