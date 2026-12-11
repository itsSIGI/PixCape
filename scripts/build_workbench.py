#!/usr/bin/env python3
"""
Builds the redesigned PixCape (披风指针) Interactive Desktop Playground & Native Switcher UI:
- index.html (GitHub Pages Live Interactive Desktop Showcase)
- ui-dist/index.html (Tauri v2 Frontend Dist)
- PixCape-披风指针主题中心.html (Local Chinese alias)

Self-contained compiler: reads directly from `sprites/manifest.json` and `sprites/<id>/*_strip_2x.png`.
"""

from __future__ import annotations
import base64
import io
import json
from pathlib import Path
from PIL import Image

ROOT_DIR = Path(__file__).resolve().parent.parent
SPRITE_DIR = ROOT_DIR / "sprites"


def png_to_data_url(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_cursor_pack_data_js() -> str:
    manifest = json.loads((SPRITE_DIR / "manifest.json").read_text(encoding="utf-8"))
    states = manifest["states"]
    mascots = manifest["mascots"]
    frames2x: dict[str, dict[str, list[str]]] = {}

    for m in mascots:
        mid = m["id"]
        frames2x[mid] = {}
        mdir = SPRITE_DIR / mid
        for st in states:
            sid = st["id"]
            strip = Image.open(mdir / f"{sid}_strip_2x.png").convert("RGBA")
            frames2x[mid][sid] = [
                png_to_data_url(strip.crop((i * 64, 0, (i + 1) * 64, 64)))
                for i in range(4)
            ]

    bundle = {
        "packs": manifest.get("packs", []),
        "groups": manifest["groups"],
        "mascots": mascots,
        "states": states,
        "frames2x": frames2x,
    }
    return "window.CURSOR_PACK_DATA = " + json.dumps(bundle, ensure_ascii=False) + ";\n"


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>PixCape 披风指针 · 跨平台动态鼠标指针游乐场与像素工坊</title>
  <style>
    :root {
      color-scheme: light;
      --bg-rail: #f4f6fa;
      --bg-rail-elev: #ffffff;
      --bg-rail-hover: #e8edf5;
      --bg-mat: #dce3ef;
      --mat-cross: rgba(25, 35, 56, 0.14);
      --bg-menubar: rgba(245, 247, 251, 0.94);
      --bg-win: #ffffff;
      --bg-win-head: #f1f4f9;
      --bg-win-subtle: #ebeef5;
      --bg-code: #161a23;
      --text-code: #eef2f7;
      --border: #d5dce8;
      --border-strong: #b9c4d6;
      --text-primary: #131720;
      --text-secondary: #3f4756;
      --text-muted: #4d5668;
      --accent: #b8472a;
      --accent-soft: rgba(184, 71, 42, 0.12);
      --accent-ink: #ffffff;
      --focus-ring: #2563eb;
      --ok: #15803d;
      --danger: #b91c1c;
      --win-shadow: 0 18px 42px -12px rgba(18, 24, 38, 0.16), 0 3px 10px -2px rgba(18, 24, 38, 0.07);
      --win-shadow-active: 0 24px 54px -12px rgba(18, 24, 38, 0.23), 0 4px 14px -2px rgba(18, 24, 38, 0.09);
      --pop-shadow: 0 16px 36px -8px rgba(18, 24, 38, 0.18), 0 2px 8px rgba(18, 24, 38, 0.08);
      --font-sans: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Segoe UI", sans-serif;
      --font-mono: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
    }

    html.dark {
      color-scheme: dark;
      --bg-rail: #131720;
      --bg-rail-elev: #1b202c;
      --bg-rail-hover: #232938;
      --bg-mat: #0c0f15;
      --mat-cross: rgba(203, 213, 225, 0.11);
      --bg-menubar: rgba(20, 24, 33, 0.94);
      --bg-win: #191e29;
      --bg-win-head: #202634;
      --bg-win-subtle: #141822;
      --bg-code: #0f1219;
      --text-code: #e6edf5;
      --border: #283040;
      --border-strong: #394459;
      --text-primary: #f1f5f9;
      --text-secondary: #b4bfd0;
      --text-muted: #9aa6ba;
      --accent: #e07655;
      --accent-soft: rgba(224, 118, 85, 0.16);
      --accent-ink: #ffffff;
      --focus-ring: #60a5fa;
      --ok: #22c55e;
      --danger: #f43f5e;
      --win-shadow: 0 20px 46px -12px rgba(0, 0, 0, 0.55), 0 4px 12px rgba(0, 0, 0, 0.35);
      --win-shadow-active: 0 28px 60px -12px rgba(0, 0, 0, 0.68), 0 6px 16px rgba(0, 0, 0, 0.42);
      --pop-shadow: 0 18px 42px -8px rgba(0, 0, 0, 0.62), 0 3px 10px rgba(0, 0, 0, 0.4);
    }

    * { box-sizing: border-box; }
    ::selection { background: var(--accent); color: #ffffff; }

    html, body {
      margin: 0;
      padding: 0;
      height: 100%;
      background: var(--bg-mat);
      color: var(--text-primary);
      font-family: var(--font-sans);
      font-size: 13px;
      line-height: 1.45;
      -webkit-font-smoothing: antialiased;
      caret-color: var(--accent);
    }

    *::-webkit-scrollbar { width: 6px; height: 6px; }
    *::-webkit-scrollbar-track { background: transparent; }
    *::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 3px; }

    button, input, textarea {
      font-family: inherit;
      font-size: inherit;
      color: inherit;
    }

    button {
      -webkit-appearance: none;
      appearance: none;
      touch-action: manipulation;
    }

    :focus-visible {
      outline: 2px solid var(--focus-ring);
      outline-offset: 2px;
    }

    .tabular { font-variant-numeric: tabular-nums; }
    .pixelated {
      image-rendering: -moz-crisp-edges;
      image-rendering: pixelated;
    }

    /* Main 2-Column Studio Shell */
    .studio-layout {
      display: grid;
      grid-template-columns: 312px minmax(0, 1fr);
      height: 100vh;
      overflow: hidden;
    }

    /* Left Theme Drawer Rail */
    .cape-rail {
      background: var(--bg-rail);
      border-right: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      min-height: 0;
      position: relative;
      z-index: 40;
    }

    .rail-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 14px 16px 12px;
      border-bottom: 1px solid var(--border);
    }

    .brand-lockup {
      display: flex;
      align-items: center;
      gap: 9px;
      min-width: 0;
    }

    .brand-mark {
      width: 26px;
      height: 26px;
      border-radius: 7px;
      background: var(--text-primary);
      color: var(--bg-rail);
      display: grid;
      place-items: center;
      flex-shrink: 0;
    }

    .brand-name {
      margin: 0;
      font-size: 15px;
      font-weight: 680;
      letter-spacing: -0.02em;
      line-height: 1.15;
    }

    .brand-sub {
      display: block;
      font-size: 11.5px;
      color: var(--text-secondary);
      font-weight: 450;
    }

    .rail-icon-actions {
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .icon-btn {
      width: 30px;
      height: 30px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--bg-rail-elev);
      color: var(--text-secondary);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      transition: background-color 140ms ease, color 140ms ease, border-color 140ms ease;
    }
    .icon-btn:hover {
      background: var(--bg-rail-hover);
      color: var(--text-primary);
      border-color: var(--border-strong);
    }
    .icon-btn[aria-expanded="true"] {
      background: var(--accent-soft);
      border-color: var(--accent);
      color: var(--text-primary);
    }

    /* Pack Picker & Segmented Series Filter */
    .rail-filters {
      padding: 12px 14px 10px;
      display: flex;
      flex-direction: column;
      gap: 9px;
      border-bottom: 1px solid var(--border);
    }

    .pack-trigger {
      width: 100%;
      height: 32px;
      padding: 0 10px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--bg-rail-elev);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      font-size: 12.5px;
      font-weight: 560;
      cursor: pointer;
      transition: border-color 140ms ease, background-color 140ms ease;
    }
    .pack-trigger:hover {
      border-color: var(--border-strong);
    }

    .segmented {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      padding: 3px;
      border-radius: 9px;
      background: var(--bg-rail-hover);
      border: 1px solid var(--border);
      gap: 2px;
    }

    .seg-btn {
      height: 25px;
      border: none;
      border-radius: 6px;
      background: transparent;
      color: var(--text-secondary);
      font-size: 11.5px;
      font-weight: 550;
      cursor: pointer;
      transition: background-color 140ms ease, color 140ms ease;
    }
    .seg-btn:hover { color: var(--text-primary); }
    .seg-btn[aria-selected="true"] {
      background: var(--bg-rail-elev);
      color: var(--text-primary);
      font-weight: 620;
    }

    /* Scrollable 2-Column Theme Roster */
    .theme-scroll {
      flex: 1;
      overflow-y: auto;
      padding: 10px 12px;
    }

    .theme-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 7px;
    }

    .theme-card {
      position: relative;
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 8px 9px;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: var(--bg-rail-elev);
      text-align: left;
      cursor: pointer;
      min-width: 0;
      transition: background-color 130ms ease, border-color 130ms ease, transform 140ms cubic-bezier(0.22, 1, 0.36, 1);
    }
    .theme-card:hover {
      border-color: var(--border-strong);
      background: var(--bg-rail-hover);
    }
    .theme-card[aria-selected="true"] {
      border-color: var(--accent);
      background: var(--accent-soft);
    }

    .theme-sprite-box {
      width: 32px;
      height: 32px;
      border-radius: 8px;
      background: var(--bg-rail);
      border: 1px solid var(--border);
      display: grid;
      place-items: center;
      flex-shrink: 0;
    }

    .theme-text {
      display: flex;
      flex-direction: column;
      min-width: 0;
    }
    .theme-title {
      font-size: 12px;
      font-weight: 630;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      line-height: 1.25;
    }
    .theme-caption {
      font-size: 11.5px;
      color: var(--text-secondary);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .os-live-dot {
      position: absolute;
      top: 6px;
      right: 6px;
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: var(--ok);
    }

    /* Context-Aware Rail Footer (Web vs Native Desktop App) */
    .rail-footer {
      padding: 12px 14px 14px;
      border-top: 1px solid var(--border);
      background: var(--bg-rail);
      display: flex;
      flex-direction: column;
      gap: 8px;
    }

    .selected-summary {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      font-size: 11.5px;
      color: var(--text-secondary);
    }
    .selected-summary strong {
      color: var(--text-primary);
      font-weight: 640;
    }

    .cta-row {
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 7px;
    }

    .btn-primary {
      height: 34px;
      padding: 0 13px;
      border-radius: 9px;
      border: 1px solid transparent;
      background: var(--text-primary);
      color: var(--bg-rail);
      font-size: 12.5px;
      font-weight: 620;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      cursor: pointer;
      transition: opacity 140ms ease, transform 120ms ease;
    }
    .btn-primary:hover { opacity: 0.9; }
    .btn-primary:active { transform: scale(0.985); }

    .btn-secondary {
      height: 34px;
      padding: 0 11px;
      border-radius: 9px;
      border: 1px solid var(--border-strong);
      background: var(--bg-rail-elev);
      color: var(--text-primary);
      font-size: 12px;
      font-weight: 560;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 5px;
      cursor: pointer;
      transition: background-color 140ms ease, border-color 140ms ease;
    }
    .btn-secondary:hover {
      background: var(--bg-rail-hover);
    }

    /* Dismissible Popovers (Preferences & Pack Switcher) */
    .popover {
      position: absolute;
      background: var(--bg-win);
      box-shadow: var(--pop-shadow);
      border-radius: 12px;
      padding: 12px;
      z-index: 120;
      display: none;
    }
    .popover.open { display: block; }

    #prefsPopover {
      top: 52px;
      left: 36px;
      width: 262px;
    }

    #packPopover {
      top: 98px;
      left: 14px;
      right: 14px;
    }

    .pop-title {
      font-size: 12px;
      font-weight: 640;
      margin: 0 0 10px;
      color: var(--text-primary);
    }

    .pref-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 6px 0;
      font-size: 12px;
      color: var(--text-secondary);
    }

    .toggle-pill {
      height: 24px;
      padding: 0 9px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--bg-win-subtle);
      color: var(--text-secondary);
      font-size: 11.5px;
      font-weight: 560;
      cursor: pointer;
    }
    .toggle-pill[aria-pressed="true"] {
      background: var(--accent-soft);
      border-color: var(--accent);
      color: var(--text-primary);
    }

    .pack-option {
      width: 100%;
      padding: 8px 10px;
      border-radius: 8px;
      border: none;
      background: transparent;
      text-align: left;
      display: flex;
      flex-direction: column;
      gap: 2px;
      cursor: pointer;
    }
    .pack-option:hover { background: var(--bg-win-subtle); }
    .pack-option[aria-selected="true"] { background: var(--accent-soft); }
    .pack-opt-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 12.5px;
      font-weight: 600;
      color: var(--text-primary);
    }
    .pack-opt-desc {
      font-size: 11px;
      color: var(--text-secondary);
    }

    /* Right Side: Simulated OS Desktop Playground */
    .desktop-shell {
      display: flex;
      flex-direction: column;
      min-width: 0;
      min-height: 0;
      position: relative;
      background-color: var(--bg-mat);
      background-image: radial-gradient(var(--mat-cross) 1px, transparent 1px);
      background-size: 22px 22px;
    }

    /* Simulated Desktop Top Menu Bar */
    .os-menubar {
      height: 40px;
      padding: 0 16px;
      background: var(--bg-menubar);
      backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      z-index: 30;
      user-select: none;
    }

    .menubar-left, .menubar-right {
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .menubar-active-ip {
      font-weight: 650;
      font-size: 12.5px;
      padding-right: 8px;
      margin-right: 4px;
      border-right: 1px solid var(--border);
      white-space: nowrap;
    }

    .menubar-item {
      height: 26px;
      padding: 0 8px;
      border-radius: 5px;
      border: none;
      background: transparent;
      color: var(--text-secondary);
      font-size: 12px;
      font-weight: 520;
      white-space: nowrap;
      cursor: pointer;
    }
    .menubar-item:hover {
      background: var(--bg-rail-hover);
      color: var(--text-primary);
    }

    .telemetry-chip {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 5px 11px;
      border-radius: 7px;
      background: var(--bg-win-subtle);
      border: 1px solid var(--border);
      font-size: 12px;
      color: var(--text-secondary);
    }
    .telemetry-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: var(--accent);
    }

    /* Interactive Custom-Cursor Desktop Stage */
    .desktop-stage {
      flex: 1;
      position: relative;
      overflow: hidden;
      user-select: none;
    }
    .desktop-stage.custom-cursor-active,
    .desktop-stage.custom-cursor-active * {
      cursor: none !important;
    }

    /* Desktop Shortcut Icons */
    .desktop-icons {
      position: absolute;
      top: 18px;
      left: 18px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      z-index: 5;
    }

    .desk-icon {
      width: 76px;
      padding: 8px 4px 6px;
      border-radius: 10px;
      border: 1px solid transparent;
      background: transparent;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 5px;
      text-align: center;
    }
    .desk-icon:hover {
      background: rgba(128, 134, 148, 0.12);
    }
    .desk-icon-glyph {
      width: 38px;
      height: 38px;
      border-radius: 10px;
      background: var(--bg-win);
      box-shadow: 0 4px 12px rgba(20, 23, 30, 0.10);
      display: grid;
      place-items: center;
      color: var(--text-primary);
    }
    .desk-icon-label {
      font-size: 11px;
      font-weight: 540;
      color: var(--text-primary);
      line-height: 1.2;
    }

    /* Realistic Floating OS Windows (Shadow elevation only — no ghost border!) */
    .os-window {
      position: absolute;
      background: var(--bg-win);
      border-radius: 13px;
      box-shadow: var(--win-shadow);
      display: flex;
      flex-direction: column;
      overflow: hidden;
      transition: box-shadow 160ms ease;
    }
    .os-window.focused {
      box-shadow: var(--win-shadow-active);
    }

    .win-titlebar {
      height: 36px;
      padding: 0 12px;
      background: var(--bg-win-head);
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-shrink: 0;
    }

    .win-dots {
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .win-dot {
      width: 10px;
      height: 10px;
      border-radius: 50%;
      border: none;
      padding: 0;
    }
    .win-dot.close { background: #ef4444; }
    .win-dot.min { background: #f59e0b; }
    .win-dot.max { background: #22c55e; }

    .win-title {
      font-size: 12px;
      font-weight: 600;
      color: var(--text-primary);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .win-badge {
      font-family: var(--font-mono);
      font-size: 11.5px;
      color: var(--text-muted);
    }

    /* Window 1: Code & Terminal Workspace */
    #winEditor {
      top: 22px;
      left: 112px;
      width: 524px;
      height: 328px;
      z-index: 12;
    }

    .editor-tabs {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 6px 10px 0;
      background: var(--bg-win-subtle);
      border-bottom: 1px solid var(--border);
    }

    .tab-strip {
      display: flex;
      align-items: center;
      gap: 4px;
    }

    .ed-tab {
      height: 27px;
      padding: 0 10px;
      border-radius: 7px 7px 0 0;
      border: 1px solid transparent;
      border-bottom: none;
      background: transparent;
      color: var(--text-secondary);
      font-size: 11.5px;
      font-weight: 540;
      display: inline-flex;
      align-items: center;
      gap: 5px;
    }
    .ed-tab.active {
      background: var(--bg-win);
      border-color: var(--border);
      color: var(--text-primary);
      font-weight: 610;
    }
    .ed-tab.locked {
      color: var(--text-muted);
    }

    .help-chip {
      width: 22px;
      height: 22px;
      border-radius: 50%;
      border: 1px solid var(--border);
      background: var(--bg-win);
      color: var(--text-secondary);
      font-size: 11px;
      font-weight: 650;
      display: inline-grid;
      place-items: center;
      margin-bottom: 4px;
    }

    .editor-body {
      flex: 1;
      display: flex;
      flex-direction: column;
      padding: 12px;
      gap: 10px;
      min-height: 0;
    }

    .code-area {
      flex: 1;
      width: 100%;
      resize: none;
      border-radius: 9px;
      border: 1px solid var(--border);
      background: var(--bg-code);
      color: var(--text-code);
      font-family: var(--font-mono);
      font-size: 12px;
      line-height: 1.55;
      padding: 10px 12px;
      user-select: text;
    }

    .editor-toolbar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }

    .sim-actions {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px;
    }

    .mini-btn {
      height: 28px;
      padding: 0 10px;
      border-radius: 7px;
      border: 1px solid var(--border);
      background: var(--bg-win-subtle);
      color: var(--text-primary);
      font-size: 12px;
      font-weight: 560;
      white-space: nowrap;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      text-decoration: none;
    }
    .mini-btn:hover { background: var(--bg-rail-hover); border-color: var(--border-strong); }

    /* Window Resize Handles (All Edges & Corners) */
    .rz-e { position: absolute; top: 36px; right: 0; width: 7px; bottom: 12px; }
    .rz-s { position: absolute; left: 12px; right: 12px; bottom: 0; height: 7px; }
    .rz-se { position: absolute; right: 0; bottom: 0; width: 14px; height: 14px; }
    .rz-sw { position: absolute; left: 0; bottom: 0; width: 14px; height: 14px; }

    /* Window 2: Color Swatch Picker & Vector Pan Pad */
    #winCanvas {
      top: 368px;
      left: 112px;
      width: 524px;
      z-index: 11;
    }

    .canvas-body {
      padding: 11px 12px;
      display: grid;
      grid-template-columns: 1.05fr 1fr;
      gap: 10px;
      align-items: stretch;
    }

    .swatch-zone {
      display: flex;
      flex-direction: column;
      gap: 7px;
    }

    .zone-caption {
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 11px;
      color: var(--text-secondary);
    }

    .swatch-strip {
      height: 54px;
      border-radius: 8px;
      overflow: hidden;
      display: grid;
      grid-template-columns: repeat(6, 1fr);
      border: 1px solid var(--border);
    }

    .pan-pad {
      border-radius: 8px;
      border: 1px solid var(--border);
      background-color: var(--bg-win-subtle);
      position: relative;
      overflow: hidden;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 8px 12px;
      height: 54px;
      font-size: 12px;
      color: var(--text-secondary);
    }
    #panCanvas {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
    }

    /* Window 3: 8x Pixel Loupe Microscope */
    #winLoupe {
      top: 22px;
      right: 22px;
      width: 318px;
      z-index: 13;
    }

    .loupe-body {
      padding: 12px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .loupe-top {
      display: grid;
      grid-template-columns: 144px minmax(0, 1fr);
      gap: 11px;
      align-items: center;
    }

    .loupe-stage {
      width: 144px;
      height: 144px;
      border-radius: 10px;
      border: 1px solid var(--border);
      display: grid;
      place-items: center;
      overflow: hidden;
    }
    .loupe-stage.bg-checker {
      background-color: #1b202b;
      background-image:
        linear-gradient(45deg, #262d3d 25%, transparent 25%),
        linear-gradient(-45deg, #262d3d 25%, transparent 25%),
        linear-gradient(45deg, transparent 75%, #262d3d 75%),
        linear-gradient(-45deg, transparent 75%, #262d3d 75%);
      background-size: 14px 14px;
      background-position: 0 0, 0 7px, 7px -7px, -7px 0;
    }
    .loupe-stage.bg-dark { background: #0a0c10; }
    .loupe-stage.bg-light { background: #f8fafc; }

    .loupe-meta {
      display: flex;
      flex-direction: column;
      gap: 7px;
      min-width: 0;
    }

    .loupe-state-name {
      font-size: 13.5px;
      font-weight: 650;
      line-height: 1.2;
    }
    .loupe-state-desc {
      font-size: 11.5px;
      color: var(--text-secondary);
    }

    .loupe-specs {
      display: flex;
      flex-wrap: wrap;
      gap: 5px;
      font-family: var(--font-mono);
      font-size: 11px;
      color: var(--text-secondary);
    }
    .spec-tag {
      padding: 4px 8px;
      border-radius: 6px;
      background: var(--bg-win-subtle);
      border: 1px solid var(--border);
    }

    .frame-row {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 5px;
    }
    .frame-cell {
      padding: 5px 4px;
      border-radius: 7px;
      border: 1px solid var(--border);
      background: var(--bg-win-subtle);
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 2px;
      font-size: 11.5px;
      color: var(--text-secondary);
    }
    .frame-cell.active {
      border-color: var(--accent);
      background: var(--accent-soft);
      color: var(--text-primary);
    }

    .loupe-controls {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
    }

    /* Bottom 16-State Quick Dock */
    .state-dock {
      padding: 8px 14px 10px;
      background: var(--bg-menubar);
      backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
      border-top: 1px solid var(--border);
      display: flex;
      align-items: center;
      gap: 6px;
      overflow-x: auto;
      z-index: 25;
    }

    .dock-item {
      flex: 0 0 auto;
      min-width: 62px;
      padding: 5px 6px;
      border-radius: 9px;
      border: 1px solid transparent;
      background: transparent;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 3px;
      cursor: pointer;
      transition: background-color 130ms ease, border-color 130ms ease, transform 130ms ease;
    }
    .dock-item:hover {
      background: var(--bg-rail-hover);
      transform: translateY(-2px);
    }
    .dock-item.selected {
      background: var(--accent-soft);
      border-color: var(--accent);
    }
    .dock-item-label {
      font-size: 11.5px;
      font-weight: 540;
      color: var(--text-secondary);
      white-space: nowrap;
    }
    .dock-item.selected .dock-item-label {
      color: var(--text-primary);
      font-weight: 620;
    }

    /* Simulated Custom Cursor Actor & Particle Canvas */
    #trailCanvas {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
      z-index: 60;
    }

    #cursorActor {
      position: absolute;
      top: 0;
      left: 0;
      pointer-events: none;
      z-index: 70;
      display: none;
      will-change: transform;
    }
    #cursorSprite {
      display: block;
      filter: drop-shadow(0 4px 8px rgba(15, 23, 42, 0.24));
    }
    #hotspotCross {
      position: absolute;
      width: 9px;
      height: 9px;
      margin-left: -4.5px;
      margin-top: -4.5px;
      pointer-events: none;
    }
    #hotspotCross::before, #hotspotCross::after {
      content: "";
      position: absolute;
      background: #ef4444;
    }
    #hotspotCross::before { left: 4px; top: 0; width: 1px; height: 9px; }
    #hotspotCross::after { top: 4px; left: 0; height: 1px; width: 9px; }

    /* Clean Modal Sheets (Install Guide & Custom PNG Pixel Workshop) */
    .sheet-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(15, 18, 24, 0.42);
      backdrop-filter: blur(3px);
      -webkit-backdrop-filter: blur(3px);
      z-index: 200;
      display: none;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }
    .sheet-backdrop.open { display: flex; }

    .sheet-dialog {
      width: 100%;
      max-width: 560px;
      background: var(--bg-win);
      border-radius: 15px;
      box-shadow: var(--win-shadow-active);
      overflow: hidden;
    }

    .sheet-head {
      padding: 14px 18px;
      background: var(--bg-win-head);
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    .sheet-title {
      margin: 0;
      font-size: 14.5px;
      font-weight: 660;
    }

    .sheet-body {
      padding: 18px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }

    .os-switch {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 6px;
    }

    .cmd-block {
      padding: 11px 12px;
      border-radius: 10px;
      background: var(--bg-code);
      color: var(--text-code);
      font-family: var(--font-mono);
      font-size: 12px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      overflow-x: auto;
    }

    .workshop-grid {
      display: grid;
      grid-template-columns: 164px minmax(0, 1fr);
      gap: 16px;
      align-items: start;
    }

    .calib-pad {
      width: 160px;
      height: 160px;
      border-radius: 10px;
      border: 1px solid var(--border);
      cursor: crosshair;
      overflow: hidden;
    }

    /* Toast Notice */
    .toast {
      position: fixed;
      bottom: 82px;
      left: 50%;
      transform: translateX(-50%) translateY(8px);
      padding: 8px 14px;
      border-radius: 9px;
      background: var(--text-primary);
      color: var(--bg-rail);
      font-size: 12px;
      font-weight: 560;
      box-shadow: var(--pop-shadow);
      opacity: 0;
      pointer-events: none;
      transition: opacity 160ms ease, transform 160ms ease;
      z-index: 260;
    }
    .toast.visible {
      opacity: 1;
      transform: translateX(-50%) translateY(0);
    }

    @media (max-width: 960px) {
      .studio-layout {
        grid-template-columns: 1fr;
        height: auto;
        min-height: 100vh;
        overflow: visible;
      }
      .cape-rail {
        border-right: none;
        border-bottom: 1px solid var(--border);
        max-height: 380px;
      }
      .os-menubar {
        height: auto;
        min-height: 40px;
        padding: 8px 12px;
        flex-wrap: wrap;
        gap: 8px;
      }
      .menubar-left {
        flex-wrap: wrap;
      }
      #focusEditorMenuBtn, #focusCanvasMenuBtn, #focusLoupeMenuBtn {
        display: none;
      }
      .desktop-stage {
        min-height: 0;
        padding: 12px;
        display: flex;
        flex-direction: column;
        gap: 14px;
      }
      .os-window, #winEditor, #winCanvas, #winLoupe {
        position: relative !important;
        left: auto !important;
        right: auto !important;
        top: auto !important;
        width: 100% !important;
        height: auto !important;
      }
      .code-area {
        min-height: 132px;
      }
      .canvas-body {
        grid-template-columns: 1fr;
      }
      .desktop-icons, .rz-e, .rz-s, .rz-se, .rz-sw { display: none; }
      .workshop-grid { grid-template-columns: 1fr; }
      .os-switch { grid-template-columns: repeat(2, 1fr); }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        transition-duration: 0.01ms !important;
        animation-duration: 0.01ms !important;
      }
    }
  </style>
</head>
<body>
  <div class="studio-layout">
    <!-- Left Rail: Theme Pack & Roster Drawer -->
    <aside class="cape-rail" aria-label="指针主题抽屉">
      <div class="rail-top">
        <div class="brand-lockup">
          <span class="brand-mark" aria-hidden="true">
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
              <path d="M3 2.5L12.5 7.2L8.2 8.8L6.6 13.2L3 2.5Z" />
              <path d="M9.5 9.5L13 13" />
            </svg>
          </span>
          <div>
            <h1 class="brand-name">PixCape</h1>
            <span class="brand-sub" id="runtimeBadge">披风指针 · 在线游乐场</span>
          </div>
        </div>

        <div class="rail-icon-actions">
          <button id="themeToggleBtn" type="button" class="icon-btn" aria-label="切换亮色与暗夜桌面主题" title="切换亮色 / 暗夜主题">
            <svg id="themeIconSvg" width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M13.5 10.2A5.8 5.8 0 0 1 5.8 2.5a5.8 5.8 0 1 0 7.7 7.7Z" />
            </svg>
          </button>
          <button id="prefsTriggerBtn" type="button" class="icon-btn" aria-label="打开试玩偏好调校菜单" aria-expanded="false" aria-controls="prefsPopover" title="指针尺寸与物理手感调校">
            <svg width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <line x1="2.5" y1="4.5" x2="13.5" y2="4.5" />
              <circle cx="6" cy="4.5" r="1.6" fill="var(--bg-rail-elev)" />
              <line x1="2.5" y1="11.5" x2="13.5" y2="11.5" />
              <circle cx="10.5" cy="11.5" r="1.6" fill="var(--bg-rail-elev)" />
            </svg>
          </button>
        </div>
      </div>

      <!-- Dismissible Preferences Popover -->
      <div id="prefsPopover" class="popover" role="dialog" aria-label="试玩手感与尺寸设置">
        <p class="pop-title">指针尺寸与靶场手感</p>
        <div class="pref-row">
          <span>指针渲染尺寸</span>
          <button id="sizeCycleBtn" type="button" class="toggle-pill tabular" aria-pressed="true">1.25× (40pt)</button>
        </div>
        <div class="pref-row">
          <span>移动惯性物理倾角</span>
          <button id="tiltToggleBtn" type="button" class="toggle-pill" aria-pressed="true">已开启</button>
        </div>
        <div class="pref-row">
          <span>红十字 Hotspot 靶心</span>
          <button id="hotspotToggleBtn" type="button" class="toggle-pill" aria-pressed="false">已隐藏</button>
        </div>
        <div class="pref-row">
          <span>0.35× 逐帧慢动作</span>
          <button id="slowToggleBtn" type="button" class="toggle-pill" aria-pressed="false">正常速度</button>
        </div>
        <div class="pref-row">
          <span>点击微拟音反馈</span>
          <button id="soundToggleBtn" type="button" class="toggle-pill" aria-pressed="true">已开启</button>
        </div>
        <div style="margin-top:8px;padding-top:8px;border-top:1px solid var(--border);display:flex;justify-content:space-between;align-items:center;">
          <span style="font-size:12px;color:var(--text-muted);">快捷键 [ / ] 切换角色</span>
          <button id="exportSheetBtn" type="button" class="toggle-pill">导出 PNG 图集</button>
        </div>
      </div>

      <!-- Pack Dropdown & 3-Way Series Segmented Control -->
      <div class="rail-filters">
        <button id="packTriggerBtn" type="button" class="pack-trigger" aria-expanded="false" aria-controls="packPopover">
          <span id="currentPackLabel">AI &amp; Agents 首发包 (22)</span>
          <svg width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <polyline points="4 6 8 10 12 6" />
          </svg>
        </button>

        <div class="segmented" role="tablist" aria-label="按形象系列筛选">
          <button type="button" class="seg-btn" role="tab" data-series="all" aria-selected="true">全部 22</button>
          <button type="button" class="seg-btn" role="tab" data-series="mascot" aria-selected="false">萌宠 IP 14</button>
          <button type="button" class="seg-btn" role="tab" data-series="symbol" aria-selected="false">品牌几何 8</button>
        </div>
      </div>

      <!-- Custom Pack Selector Menu Popover -->
      <div id="packPopover" class="popover" role="listbox" aria-label="选择指针主题包"></div>

      <!-- 2-Column Scrollable Theme Roster -->
      <div class="theme-scroll">
        <div id="themeGrid" class="theme-grid" role="listbox" aria-label="指针主题列表"></div>
      </div>

      <!-- Context-Aware Footer: Web Download/Install vs Native OS Apply -->
      <div class="rail-footer">
        <div class="selected-summary">
          <span>当前选中：<strong id="footerMascotName">Clawd</strong></span>
          <span id="footerMascotProduct" class="tabular">Claude Code</span>
        </div>

        <!-- Shown on Web (GitHub Pages) -->
        <div id="webFooterActions" class="cta-row">
          <button id="openInstallSheetBtn" type="button" class="btn-primary">
            <svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M8 2.5v7.5" />
              <polyline points="4.8 7.2 8 10.4 11.2 7.2" />
              <path d="M3 13h10" />
            </svg>
            <span>安装此主题</span>
          </button>
          <button id="openWorkshopBtnWeb" type="button" class="btn-secondary">像素工坊</button>
        </div>

        <!-- Shown ONLY inside Native Desktop Client (PixCape.app / Tauri) -->
        <div id="nativeFooterActions" style="display:none;flex-direction:column;gap:6px;">
          <button id="nativeApplyBtn" type="button" class="btn-primary" style="width:100%;">一键应用到当前系统</button>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;">
            <button id="nativeRestoreBtn" type="button" class="btn-secondary">恢复原厂默认</button>
            <button id="openWorkshopBtnNative" type="button" class="btn-secondary">像素工坊</button>
          </div>
        </div>
      </div>
    </aside>

    <!-- Right Area: Authentic Simulated OS Desktop Playground -->
    <main class="desktop-shell" aria-label="拟真桌面交互游乐场">
      <!-- Simulated Top OS Menu Bar -->
      <header class="os-menubar">
        <div class="menubar-left">
          <span class="menubar-active-ip" id="menubarIpTitle">Clawd · 终端像素蟹</span>
          <button id="focusEditorMenuBtn" type="button" class="menubar-item">代码终端</button>
          <button id="focusCanvasMenuBtn" type="button" class="menubar-item">取色画板</button>
          <button id="focusLoupeMenuBtn" type="button" class="menubar-item">像素显微镜</button>
          <button id="triggerSleepMenuBtn" type="button" class="menubar-item">触发休眠彩蛋</button>
        </div>

        <div class="menubar-right tabular">
          <span id="lockIndicator" style="display:none;color:var(--danger);font-size:11.5px;font-weight:600;margin-right:4px;">已锁定单态 (Esc 解除)</span>
          <span class="telemetry-chip">
            <span class="telemetry-dot"></span>
            <span id="liveRoleReadout">常规指向 · default</span>
          </span>
          <span class="telemetry-chip" id="liveCoordReadout">HS (2, 2)</span>
        </div>
      </header>

      <!-- Interactive Desktop Stage (All 16 States Trigger Naturally Here) -->
      <div id="desktopStage" class="desktop-stage" data-cursor="default">
        <!-- Draggable Desktop Icons -->
        <div class="desktop-icons">
          <button type="button" class="desk-icon" data-desk-open="winEditor" data-cursor="pointer">
            <span class="desk-icon-glyph" aria-hidden="true">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                <rect x="2.5" y="3.5" width="15" height="13" rx="2.5" />
                <polyline points="6.5 8 9 10 6.5 12" />
                <line x1="10.5" y1="12" x2="13.5" y2="12" />
              </svg>
            </span>
            <span class="desk-icon-label">quickstart.sh</span>
          </button>

          <button type="button" class="desk-icon" data-desk-open="winCanvas" data-cursor="pointer">
            <span class="desk-icon-glyph" aria-hidden="true">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="10" cy="10" r="7" />
                <circle cx="7.5" cy="8.5" r="1" fill="currentColor" />
                <circle cx="12.5" cy="8.5" r="1" fill="currentColor" />
                <circle cx="10" cy="12.5" r="1" fill="currentColor" />
              </svg>
            </span>
            <span class="desk-icon-label">调色画板.px</span>
          </button>

          <button type="button" class="desk-icon" id="deskWorkshopIcon" data-cursor="pointer">
            <span class="desk-icon-glyph" aria-hidden="true">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                <path d="M10 3.5v13M3.5 10h13" />
              </svg>
            </span>
            <span class="desk-icon-label">导入PNG.cape</span>
          </button>
        </div>

        <!-- Window 1: Draggable & 4-Direction Resizable Code/Terminal Window -->
        <section id="winEditor" class="os-window focused" aria-label="代码与终端试玩窗口">
          <div class="win-titlebar" data-drag-win="winEditor" data-cursor="grab">
            <div class="win-dots">
              <span class="win-dot close"></span>
              <span class="win-dot min"></span>
              <span class="win-dot max"></span>
            </div>
            <span class="win-title">quickstart.sh · 拖拽标题栏移动，拉动右/底边缘缩放窗口</span>
            <span class="win-badge tabular" id="winEditorSizeBadge">524 × 328</span>
          </div>

          <div class="editor-tabs">
            <div class="tab-strip">
              <button type="button" class="ed-tab active" data-cursor="pointer">install.sh</button>
              <button type="button" id="lockedFileTab" class="ed-tab locked" data-cursor="not_allowed" title="只读锁定文件：悬停体验禁用态指针">
                <svg width="11" height="11" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">
                  <rect x="3.5" y="7.5" width="9" height="6" rx="1.5" />
                  <path d="M5.5 7.5V5a2.5 2.5 0 0 1 5 0v2.5" />
                </svg>
                <span>prod.lock (只读)</span>
              </button>
            </div>
            <span class="help-chip" data-cursor="help" title="悬停此处体验帮助问号指针 (help)">?</span>
          </div>

          <div class="editor-body">
            <textarea id="playgroundCodeArea" class="code-area" data-cursor="text" autocomplete="off" spellcheck="false"># 移入编辑器体验 I-Beam 文本工字梁指针 (text)
git clone https://github.com/itsSIGI/PixCape.git
cd PixCape && open ./PixCape.app

# 或通过内置 CLI 秒切任意角色与尺寸：
./PixCape.app/Contents/MacOS/pixcape-cli apply clawd 40</textarea>

            <div class="editor-toolbar">
              <div class="sim-actions">
                <button id="simProgressBtn" type="button" class="mini-btn" data-cursor="pointer">模拟编译 (后台思考)</button>
                <button id="simWaitBtn" type="button" class="mini-btn" data-cursor="pointer">模拟推理 (全局繁忙)</button>
                <button id="comboSparkBtn" type="button" class="mini-btn tabular" data-cursor="pointer">连击火花 (0/5)</button>
              </div>
              <a href="https://github.com/itsSIGI/PixCape" target="_blank" rel="noopener noreferrer" class="mini-btn" data-cursor="pointer">GitHub ↗</a>
            </div>
          </div>

          <!-- Real Edge & Corner Resize Handles -->
          <div class="rz-e" data-resize-win="winEditor" data-resize-dir="ew" data-cursor="ew_resize"></div>
          <div class="rz-s" data-resize-win="winEditor" data-resize-dir="ns" data-cursor="ns_resize"></div>
          <div class="rz-se" data-resize-win="winEditor" data-resize-dir="nwse" data-cursor="nwse_resize"></div>
          <div class="rz-sw" data-resize-win="winEditor" data-resize-dir="nesw" data-cursor="nesw_resize"></div>
        </section>

        <!-- Window 2: Color Swatch Picker (crosshair) & Infinite Pan Pad (move) -->
        <section id="winCanvas" class="os-window" aria-label="像素取色与四向平移画板窗口">
          <div class="win-titlebar" data-drag-win="winCanvas" data-cursor="grab">
            <div class="win-dots">
              <span class="win-dot close"></span>
              <span class="win-dot min"></span>
              <span class="win-dot max"></span>
            </div>
            <span class="win-title">palette.px · 1px 净空取色准星与画布平移</span>
            <span class="win-badge tabular" id="sampledHexBadge">#DA7758</span>
          </div>

          <div class="canvas-body">
            <div class="swatch-zone">
              <div class="zone-caption">
                <span>移入色卡体验精准准星</span>
                <span class="tabular">crosshair</span>
              </div>
              <div id="swatchStrip" class="swatch-strip" data-cursor="crosshair"></div>
            </div>

            <div class="swatch-zone">
              <div class="zone-caption">
                <span>按住拖动体验四向平移</span>
                <span class="tabular" id="panCoordLabel">move (0, 0)</span>
              </div>
              <div id="panPad" class="pan-pad" data-cursor="move">
                <canvas id="panCanvas" width="210" height="54"></canvas>
                <span style="position:relative;z-index:1;">按住拖动坐标画板</span>
              </div>
            </div>
          </div>
        </section>

        <!-- Window 3: 8x Pixel Grid Loupe & Frame Stepper -->
        <section id="winLoupe" class="os-window" aria-label="8倍像素网格显微镜窗口">
          <div class="win-titlebar" data-drag-win="winLoupe" data-cursor="grab">
            <div class="win-dots">
              <span class="win-dot close"></span>
              <span class="win-dot min"></span>
              <span class="win-dot max"></span>
            </div>
            <span class="win-title">8× 像素网格显微镜</span>
            <button id="loupeBgBtn" type="button" class="menubar-item" data-cursor="pointer" style="height:22px;font-size:11px;">棋盘底</button>
          </div>

          <div class="loupe-body">
            <div class="loupe-top">
              <div id="loupeStage" class="loupe-stage bg-checker">
                <canvas id="loupeCanvas" width="144" height="144" class="pixelated"></canvas>
              </div>
              <div class="loupe-meta">
                <div class="loupe-state-name" id="loupeStateTitle">常规指向</div>
                <div class="loupe-state-desc" id="loupeStateDesc">尖端零漂移，副体微呼吸待机</div>
                <div class="loupe-specs tabular">
                  <span class="spec-tag" id="loupeRoleTag">default</span>
                  <span class="spec-tag" id="loupeHsTag">HS (2,2)</span>
                  <span class="spec-tag" id="loupeFpsTag">4 FPS</span>
                </div>
                <div class="loupe-controls">
                  <button id="loupePlayBtn" type="button" class="mini-btn" data-cursor="pointer" style="height:24px;padding:0 8px;font-size:11px;">循环中</button>
                  <button id="loupeLockBtn" type="button" class="mini-btn" data-cursor="pointer" style="height:24px;padding:0 8px;font-size:11px;">锁定此态</button>
                </div>
              </div>
            </div>

            <div id="frameRow" class="frame-row" role="group" aria-label="4 帧动画序列拆解"></div>
            <div id="loupeMascotNote" style="font-size:12.5px;color:var(--text-secondary);line-height:1.45;"></div>
          </div>
        </section>

        <!-- Particle Layer & Live Custom Cursor Actor -->
        <canvas id="trailCanvas"></canvas>
        <div id="cursorActor">
          <img id="cursorSprite" src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAAC0lEQVQI12NgAAIAAAUAAeImBZsAAAAASUVORK5CYII=" width="40" height="40" class="pixelated" alt="" />
          <div id="hotspotCross" style="display:none;"></div>
        </div>
      </div>

      <!-- Bottom 16-State Quick Dock -->
      <nav id="stateDock" class="state-dock" aria-label="16 种指针交互状态快捷检视坞"></nav>
    </main>
  </div>

  <!-- Modal Sheet 1: Clean Cross-Platform Install & Download Guide -->
  <div id="installSheet" class="sheet-backdrop" role="dialog" aria-modal="true" aria-labelledby="installSheetTitle">
    <div class="sheet-dialog">
      <div class="sheet-head">
        <h2 class="sheet-title" id="installSheetTitle">安装当前主题到你的电脑</h2>
        <button type="button" class="icon-btn" data-close-sheet="installSheet" aria-label="关闭安装指南">
          <svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M4 4l8 8M12 4l-8 8"/></svg>
        </button>
      </div>
      <div class="sheet-body">
        <div class="os-switch" id="osSwitchTabs" role="tablist" aria-label="选择目标操作系统">
          <button type="button" class="btn-secondary" data-os="macos" aria-selected="true">macOS</button>
          <button type="button" class="btn-secondary" data-os="windows" aria-selected="false">Windows 10/11</button>
          <button type="button" class="btn-secondary" data-os="linux" aria-selected="false">Linux Xcursor</button>
          <button type="button" class="btn-secondary" data-os="web" aria-selected="false">Web CSS</button>
        </div>

        <div id="osGuideHint" style="font-size:12.5px;color:var(--text-secondary);line-height:1.5;"></div>

        <div class="cmd-block tabular">
          <code id="installCmdCode" style="white-space:nowrap;">open ./PixCape.app</code>
          <button id="copyInstallCmdBtn" type="button" class="toggle-pill" style="flex-shrink:0;background:#2a303c;color:#f8fafc;border-color:#3b4354;">复制命令</button>
        </div>

        <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;padding-top:4px;">
          <span style="font-size:12.5px;color:var(--text-muted);">全部 22 款四端预编译包均开源在仓库 dist/ 目录</span>
          <a href="https://github.com/itsSIGI/PixCape" target="_blank" rel="noopener noreferrer" class="btn-primary" style="text-decoration:none;height:32px;">前往 GitHub 下载仓库 ↗</a>
        </div>
      </div>
    </div>
  </div>

  <!-- Modal Sheet 2: Custom PNG Importer & Dual-Outline Hotspot Workshop -->
  <div id="workshopSheet" class="sheet-backdrop" role="dialog" aria-modal="true" aria-labelledby="workshopSheetTitle">
    <div class="sheet-dialog">
      <div class="sheet-head">
        <h2 class="sheet-title" id="workshopSheetTitle">PixCape 像素工坊 · 自定义 PNG 描边与热点校准</h2>
        <button type="button" class="icon-btn" data-close-sheet="workshopSheet" aria-label="关闭像素工坊">
          <svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M4 4l8 8M12 4l-8 8"/></svg>
        </button>
      </div>
      <div class="sheet-body">
        <div class="workshop-grid">
          <div>
            <div id="calibPad" class="calib-pad loupe-stage bg-checker" title="点击网格任意像素直接设定红色 Hotspot 点击靶心">
              <canvas id="calibCanvas" width="160" height="160" class="pixelated"></canvas>
            </div>
            <div id="calibCoordText" class="tabular" style="font-size:12.5px;color:var(--text-secondary);margin-top:6px;text-align:center;">
              点击靶心: (2, 2) px
            </div>
          </div>

          <div style="display:flex;flex-direction:column;gap:11px;">
            <p style="margin:0;font-size:13.5px;color:var(--text-secondary);line-height:1.55;">
              上传任意透明背景 PNG（游戏、动漫、潮玩或自绘角色），自动补齐 <strong>1px 深墨线 + 1px 亮白反差环</strong>，在黑底终端与白底文档均不吞边。
            </p>

            <div style="display:flex;gap:8px;align-items:center;">
              <label class="btn-secondary" style="cursor:pointer;height:32px;">
                <span>选择本地 PNG...</span>
                <input id="customPngInput" type="file" accept="image/png,image/webp,image/gif" style="display:none;" />
              </label>
              <input id="customNameField" type="text" value="MyCape" maxlength="20" aria-label="自定义指针主题名称" autocomplete="off" spellcheck="false" style="flex:1;height:32px;padding:0 10px;border-radius:8px;border:1px solid var(--border-strong);background:var(--bg-win-subtle);" />
            </div>

            <div class="pref-row" style="padding:2px 0;">
              <span>自动双层反差护边 (1px 墨 + 1px 白)</span>
              <button id="outlineSwitchBtn" type="button" class="toggle-pill" aria-pressed="true">已开启</button>
            </div>

            <div style="display:flex;gap:8px;padding-top:4px;">
              <button id="addCustomToDrawerBtn" type="button" class="btn-primary" style="flex:1;">加入抽屉并在桌面试玩</button>
              <button id="applyCustomNativeBtn" type="button" class="btn-secondary" style="display:none;">直接应用到系统</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div id="toastNotice" class="toast" role="status" aria-live="polite"></div>

  <script>
  __CURSOR_PACK_DATA__
  </script>
  <script>
  (() => {
    const DATA = window.CURSOR_PACK_DATA;
    const packs = DATA.packs || [];
    const mascots = DATA.mascots;
    const states = DATA.states;
    const stateMap = Object.fromEntries(states.map(s => [s.id, s]));

    // -----------------------------------------------------------------------
    // Native Runtime Bridge (Tauri v2 / macOS WKWebView / Pure Web)
    // -----------------------------------------------------------------------
    const Bridge = {
      mode: "web",
      callbacks: {},
      seq: 1,
      detect() {
        if (window.__TAURI__ && window.__TAURI__.core && window.__TAURI__.core.invoke) {
          this.mode = "tauri";
        } else if (window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.pixCape) {
          this.mode = "macos-wk";
        } else {
          this.mode = "web";
        }
        return this.mode;
      },
      callMacWK(action, payload = {}) {
        return new Promise((resolve) => {
          const id = "cb_" + (this.seq++);
          this.callbacks[id] = resolve;
          window.webkit.messageHandlers.pixCape.postMessage({ id, action, ...payload });
          setTimeout(() => {
            if (this.callbacks[id]) {
              delete this.callbacks[id];
              resolve({ ok: false, message: "原生调用超时" });
            }
          }, 5000);
        });
      },
      async getStatus() {
        this.detect();
        if (this.mode === "tauri") return await window.__TAURI__.core.invoke("get_system_status");
        if (this.mode === "macos-wk") return await this.callMacWK("get_system_status");
        return { platform: "web", activeTheme: null, cursorSize: 40, nativeSupported: false };
      },
      async applyTheme(themeId, cursorSize) {
        this.detect();
        if (this.mode === "tauri") return await window.__TAURI__.core.invoke("apply_cursor_theme", { themeId, cursorSize });
        if (this.mode === "macos-wk") return await this.callMacWK("apply_cursor_theme", { themeId, cursorSize });
        return { ok: false, webOnly: true };
      },
      async applyCustom(name, pngDataUrl, hotX, hotY, cursorSize) {
        this.detect();
        if (this.mode === "tauri") return await window.__TAURI__.core.invoke("apply_custom_cursor", { name, pngDataUrl, hotX, hotY, cursorSize });
        if (this.mode === "macos-wk") return await this.callMacWK("apply_custom_cursor", { name, pngDataUrl, hotX, hotY, cursorSize });
        return { ok: false, webOnly: true };
      },
      async restoreDefaults() {
        this.detect();
        if (this.mode === "tauri") return await window.__TAURI__.core.invoke("restore_default_cursors");
        if (this.mode === "macos-wk") return await this.callMacWK("restore_default_cursors");
        return { ok: false, webOnly: true };
      },
    };

    window.__onPixCapeNativeReply = (id, payload) => {
      const fn = Bridge.callbacks[id];
      if (fn) { delete Bridge.callbacks[id]; fn(payload); }
    };
    window.__onPixCapeMenuChanged = (st) => syncNativeRuntimeUI(st);

    // Preload all 64x64 sprite frames
    const preloaded = {};
    function preloadMascot(m) {
      preloaded[m.id] = {};
      for (const s of states) {
        preloaded[m.id][s.id] = DATA.frames2x[m.id][s.id].map(url => {
          const img = new Image();
          img.src = url;
          return img;
        });
      }
    }
    mascots.forEach(preloadMascot);

    const state = {
      packKey: "all",
      seriesKey: "all",
      mascotId: "clawd",
      appliedTheme: null,
      nativeMode: false,
      osTab: "macos",
      dark: false,
      inspectedStateId: "default",
      lockedStateId: null,
      hoverStateId: "default",
      timedState: null,
      timedUntil: 0,
      clicking: false,
      clickAt: 0,
      sleeping: false,
      lastMoveAt: performance.now(),
      scaleIdx: 1,
      scales: [
        { mult: 1, px: 32, label: "1× (32pt)" },
        { mult: 1.25, px: 40, label: "1.25× (40pt)" },
        { mult: 1.5, px: 48, label: "1.5× (48pt)" },
      ],
      tilt: true,
      showHotspot: false,
      slowMo: false,
      sound: true,
      loupePlaying: true,
      manualFrame: 0,
      loupeBgIdx: 0,
      inStage: false,
      mx: 260,
      my: 190,
      vx: 0,
      tiltDeg: 0,
      particles: [],
      combo: 0,
      lastComboAt: 0,
      topZ: 20,
      // Custom Workshop
      customImg: null,
      customDataUrl: null,
      customHx: 2,
      customHy: 2,
      customOutline: true,
    };

    let toastTimer = null;
    function toast(msg) {
      const el = document.getElementById("toastNotice");
      el.textContent = msg;
      el.classList.add("visible");
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => el.classList.remove("visible"), 2800);
    }

    // Sound synthesizer
    let audioCtx = null;
    function playTone(kind) {
      if (!state.sound) return;
      try {
        if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        if (audioCtx.state === "suspended") audioCtx.resume();
        const t = audioCtx.currentTime;
        const osc = audioCtx.createOscillator();
        const g = audioCtx.createGain();
        if (kind === "error") {
          osc.type = "sawtooth";
          osc.frequency.setValueAtTime(175, t);
          osc.frequency.linearRampToValueAtTime(125, t + 0.08);
          g.gain.setValueAtTime(0.045, t);
          g.gain.exponentialRampToValueAtTime(0.001, t + 0.09);
        } else {
          const idx = Math.max(0, mascots.findIndex(m => m.id === state.mascotId));
          const base = 460 + (idx % 7) * 48;
          osc.type = "triangle";
          osc.frequency.setValueAtTime(base, t);
          osc.frequency.exponentialRampToValueAtTime(base * 1.28, t + 0.04);
          g.gain.setValueAtTime(0.045, t);
          g.gain.exponentialRampToValueAtTime(0.001, t + 0.05);
        }
        osc.connect(g).connect(audioCtx.destination);
        osc.start(t);
        osc.stop(t + 0.095);
      } catch (_) {}
    }

    // -----------------------------------------------------------------------
    // Unified Popover & Modal Dismissal System (Outside click / Esc / Blur)
    // -----------------------------------------------------------------------
    const prefsPopover = document.getElementById("prefsPopover");
    const prefsTriggerBtn = document.getElementById("prefsTriggerBtn");
    const packPopover = document.getElementById("packPopover");
    const packTriggerBtn = document.getElementById("packTriggerBtn");
    const installSheet = document.getElementById("installSheet");
    const workshopSheet = document.getElementById("workshopSheet");

    function closeAllPopovers() {
      prefsPopover.classList.remove("open");
      prefsTriggerBtn.setAttribute("aria-expanded", "false");
      packPopover.classList.remove("open");
      packTriggerBtn.setAttribute("aria-expanded", "false");
    }

    function closeAllSheets() {
      installSheet.classList.remove("open");
      workshopSheet.classList.remove("open");
    }

    prefsTriggerBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      const willOpen = !prefsPopover.classList.contains("open");
      closeAllPopovers();
      if (willOpen) {
        prefsPopover.classList.add("open");
        prefsTriggerBtn.setAttribute("aria-expanded", "true");
      }
    });

    packTriggerBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      const willOpen = !packPopover.classList.contains("open");
      closeAllPopovers();
      if (willOpen) {
        renderPackMenu();
        packPopover.classList.add("open");
        packTriggerBtn.setAttribute("aria-expanded", "true");
      }
    });

    document.addEventListener("pointerdown", (e) => {
      if (prefsPopover.classList.contains("open") && !prefsPopover.contains(e.target) && !prefsTriggerBtn.contains(e.target)) {
        closeAllPopovers();
      }
      if (packPopover.classList.contains("open") && !packPopover.contains(e.target) && !packTriggerBtn.contains(e.target)) {
        closeAllPopovers();
      }
    });

    [installSheet, workshopSheet].forEach(backdrop => {
      backdrop.addEventListener("pointerdown", (e) => {
        if (e.target === backdrop) backdrop.classList.remove("open");
      });
    });

    document.querySelectorAll("[data-close-sheet]").forEach(btn => {
      btn.addEventListener("click", () => {
        document.getElementById(btn.getAttribute("data-close-sheet")).classList.remove("open");
      });
    });

    window.addEventListener("blur", () => closeAllPopovers());

    // -----------------------------------------------------------------------
    // Theme Drawer, Pack Switcher & 16-State Dock Rendering
    // -----------------------------------------------------------------------
    function currentMascot() {
      return mascots.find(m => m.id === state.mascotId) || mascots[0];
    }

    function syncNativeRuntimeUI(st) {
      state.nativeMode = Boolean(st && st.nativeSupported);
      state.appliedTheme = (st && st.activeTheme) || null;
      document.getElementById("webFooterActions").style.display = state.nativeMode ? "none" : "grid";
      document.getElementById("nativeFooterActions").style.display = state.nativeMode ? "flex" : "none";
      document.getElementById("applyCustomNativeBtn").style.display = state.nativeMode ? "inline-flex" : "none";

      const badge = document.getElementById("runtimeBadge");
      if (state.nativeMode) {
        const activeM = mascots.find(m => m.id === state.appliedTheme);
        badge.textContent = activeM ? `系统已生效: ${activeM.name}` : "客户端就绪 · 原厂默认指针";
      } else {
        badge.textContent = "披风指针 · 桌面交互游乐场";
      }
      renderThemeGrid();
    }

    function renderPackMenu() {
      packPopover.innerHTML = "";
      const aiCount = mascots.filter(m => (m.pack || "ai_icons") === "ai_icons").length;
      const customCount = mascots.filter(m => m.pack === "custom_local").length;
      const options = [
        { key: "all", title: `全部已装主题包 (${mascots.length})`, desc: "浏览当前已安装的官方与自定义指针主题", action: "filter" },
        { key: "ai_icons", title: `AI & Agents 首发包 (${aiCount})`, desc: "14 款官方萌宠 IP + 8 款 2026 极简品牌几何动态符号", action: "filter" },
        { key: "custom_local", title: `我的自定义披风 (${customCount})`, desc: "本地通过像素工坊导入校准的个人专属主题", action: customCount > 0 ? "filter" : "workshop" },
        ...packs.filter(p => p.status === "slot").map(p => ({
          key: p.id,
          title: `+ ${p.name} (扩展主题槽)`,
          desc: p.desc,
          action: "workshop",
        })),
      ];

      options.forEach(opt => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.role = "option";
        btn.className = "pack-option";
        btn.setAttribute("aria-selected", String(opt.action === "filter" && state.packKey === opt.key));
        btn.innerHTML = `
          <span class="pack-opt-head"><span>${opt.title}</span></span>
          <span class="pack-opt-desc">${opt.desc}</span>
        `;
        btn.addEventListener("click", () => {
          closeAllPopovers();
          if (opt.action === "workshop") {
            openWorkshop();
            toast("上传任意游戏、动漫或自绘透明 PNG 即可创建你的新主题包");
            return;
          }
          state.packKey = opt.key;
          document.getElementById("currentPackLabel").textContent = opt.title;
          renderSeriesCounts();
          renderThemeGrid();
        });
        packPopover.appendChild(btn);
      });
    }

    function scopedMascotsByPack() {
      return mascots.filter(m => state.packKey === "all" || (m.pack || "ai_icons") === state.packKey);
    }

    function renderSeriesCounts() {
      const list = scopedMascotsByPack();
      const mCnt = list.filter(m => m.series === "mascot").length;
      const sCnt = list.filter(m => m.series === "symbol").length;
      const labels = { all: `全部 ${list.length}`, mascot: `萌宠 IP ${mCnt}`, symbol: `品牌几何 ${sCnt}` };
      document.querySelectorAll(".seg-btn[data-series]").forEach(btn => {
        const k = btn.getAttribute("data-series");
        btn.textContent = labels[k];
        btn.setAttribute("aria-selected", String(state.seriesKey === k));
      });
    }

    document.querySelectorAll(".seg-btn[data-series]").forEach(btn => {
      btn.addEventListener("click", () => {
        state.seriesKey = btn.getAttribute("data-series");
        renderSeriesCounts();
        renderThemeGrid();
      });
    });

    function renderThemeGrid() {
      const grid = document.getElementById("themeGrid");
      grid.innerHTML = "";
      const list = scopedMascotsByPack().filter(m => state.seriesKey === "all" || m.series === state.seriesKey);
      list.forEach(m => {
        const card = document.createElement("button");
        card.type = "button";
        card.role = "option";
        card.className = "theme-card";
        card.setAttribute("aria-selected", String(m.id === state.mascotId));
        const isLive = state.appliedTheme === m.id;
        card.innerHTML = `
          ${isLive ? '<span class="os-live-dot" title="当前系统已激活"></span>' : ""}
          <span class="theme-sprite-box">
            <img src="${DATA.frames2x[m.id].default[0]}" width="26" height="26" class="pixelated" alt="" />
          </span>
          <span class="theme-text">
            <span class="theme-title">${m.name}</span>
            <span class="theme-caption">${m.cn_name}</span>
          </span>
        `;
        card.addEventListener("click", () => selectMascot(m.id));
        card.addEventListener("dblclick", () => {
          if (state.nativeMode) triggerNativeApply();
          else openInstallSheet();
        });
        grid.appendChild(card);
      });
    }

    function renderSwatches(m) {
      const strip = document.getElementById("swatchStrip");
      strip.innerHTML = "";
      const colors = [...(m.palette || []), "#181B22", "#F8FAFC"].slice(0, 6);
      document.getElementById("sampledHexBadge").textContent = colors[0];
      colors.forEach(hex => {
        const cell = document.createElement("button");
        cell.type = "button";
        cell.style.background = hex;
        cell.style.border = "none";
        cell.style.padding = "0";
        cell.setAttribute("aria-label", `吸取颜色 ${hex}`);
        cell.setAttribute("data-cursor", "crosshair");
        cell.addEventListener("click", () => {
          document.getElementById("sampledHexBadge").textContent = hex.toUpperCase();
          navigator.clipboard && navigator.clipboard.writeText(hex.toUpperCase()).catch(() => {});
          toast(`准星已取色 ${hex.toUpperCase()}`);
        });
        strip.appendChild(cell);
      });
    }

    function renderStateDock() {
      const dock = document.getElementById("stateDock");
      dock.innerHTML = "";
      states.forEach(s => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "dock-item" + (s.id === state.inspectedStateId ? " selected" : "");
        btn.setAttribute("data-cursor", "pointer");
        btn.title = `点击在显微镜检视「${s.name} (${s.css})」，再次点击可全局锁定此状态`;
        btn.innerHTML = `
          <img src="${DATA.frames2x[state.mascotId][s.id][0]}" width="28" height="28" class="pixelated" alt="" />
          <span class="dock-item-label">${s.name}</span>
        `;
        btn.addEventListener("click", () => {
          if (state.inspectedStateId === s.id) {
            state.lockedStateId = state.lockedStateId === s.id ? null : s.id;
            syncLockUI();
          } else {
            state.inspectedStateId = s.id;
            if (state.lockedStateId) state.lockedStateId = s.id;
          }
          syncLoupeMeta();
          renderStateDock();
        });
        dock.appendChild(btn);
      });
    }

    function renderFrameRow() {
      const row = document.getElementById("frameRow");
      row.innerHTML = "";
      const frames = DATA.frames2x[state.mascotId][state.inspectedStateId];
      for (let i = 0; i < 4; i++) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "frame-cell tabular" + (!state.loupePlaying && state.manualFrame === i ? " active" : "");
        btn.setAttribute("data-cursor", "pointer");
        btn.innerHTML = `
          <img src="${frames[i]}" width="24" height="24" class="pixelated" alt="" />
          <span>F${i + 1}</span>
        `;
        btn.addEventListener("click", () => {
          state.loupePlaying = false;
          state.manualFrame = i;
          document.getElementById("loupePlayBtn").textContent = "单步中";
          renderFrameRow();
        });
        row.appendChild(btn);
      }
    }

    function syncLoupeMeta() {
      const s = stateMap[state.inspectedStateId] || stateMap.default;
      const m = currentMascot();
      const hs = state.mascotId.startsWith("custom_") ? [state.customHx, state.customHy] : s.hotspot;
      document.getElementById("loupeStateTitle").textContent = s.name;
      document.getElementById("loupeStateDesc").textContent = s.desc;
      document.getElementById("loupeRoleTag").textContent = s.css;
      document.getElementById("loupeHsTag").textContent = `HS (${hs[0]},${hs[1]})`;
      document.getElementById("loupeFpsTag").textContent = `${s.fps} FPS`;
      document.getElementById("loupeMascotNote").textContent = `${m.name}（${m.product} · ${m.kind}）：${m.tagline}`;
      renderFrameRow();
    }

    function syncInstallGuide() {
      const id = state.mascotId;
      const m = currentMascot();
      const pt = state.scales[state.scaleIdx].px;
      document.getElementById("installSheetTitle").textContent = `安装「${m.name} · ${m.cn_name}」到你的系统`;
      const guides = {
        macos: {
          hint: "macOS 推荐直接打开仓库内置的零依赖原生桌面端 PixCape.app 一键应用并支持顶部状态栏秒切与无损原厂还原：",
          cmd: `./PixCape.app/Contents/MacOS/pixcape-cli apply ${id} ${pt}`,
        },
        windows: {
          hint: "Windows 10/11 可右键 dist/windows/PixCape-" + id + "/install.inf 选择「安装」，或运行一行 PowerShell 即时热刷新：",
          cmd: `powershell -ExecutionPolicy Bypass -File .\\scripts\\install-windows.ps1 -Mascot ${id}`,
        },
        linux: {
          hint: "Linux (GNOME / KDE / Hyprland) 内置 32px 与 64px HiDPI 双倍率原生 Xcur 二进制动画包：",
          cmd: `./scripts/install-linux.sh ${id}`,
        },
        web: {
          hint: "在你的网页或博客中引入 dist/web/pixcape.css，并在 body 挂载 data-pixcape 属性即可全自动绑定精确热点：",
          cmd: `<link rel="stylesheet" href="pixcape.css" /><body data-pixcape="${id}">`,
        },
      };
      const cur = guides[state.osTab];
      document.getElementById("osGuideHint").textContent = cur.hint;
      document.getElementById("installCmdCode").textContent = cur.cmd;
      document.querySelectorAll("#osSwitchTabs [data-os]").forEach(b => {
        const active = b.getAttribute("data-os") === state.osTab;
        b.setAttribute("aria-selected", String(active));
        b.style.borderColor = active ? "var(--accent)" : "var(--border-strong)";
        b.style.background = active ? "var(--accent-soft)" : "var(--bg-rail-elev)";
      });
    }

    function selectMascot(id) {
      state.mascotId = id;
      const m = currentMascot();
      const accent = state.dark ? m.accent : (m.ui_light_accent || m.accent);
      document.documentElement.style.setProperty("--accent", accent);
      document.documentElement.style.setProperty("--accent-soft", accent + "22");

      document.getElementById("footerMascotName").textContent = m.name;
      document.getElementById("footerMascotProduct").textContent = m.product;
      document.getElementById("menubarIpTitle").textContent = `${m.name} · ${m.cn_name}`;

      const pt = state.scales[state.scaleIdx].px;
      document.getElementById("playgroundCodeArea").value =
        `# 移入此处编辑文字，体验「${m.name}」的 I-Beam 文本工字梁指针\n` +
        `git clone https://github.com/itsSIGI/PixCape.git\n` +
        `cd PixCape && open ./PixCape.app\n\n` +
        `# 命令行一键全局切换（支持随时 restore 无损还原原厂默认）：\n` +
        `./PixCape.app/Contents/MacOS/pixcape-cli apply ${m.id} ${pt}`;

      renderThemeGrid();
      renderSwatches(m);
      syncLoupeMeta();
      renderStateDock();
      syncInstallGuide();
    }

    // -----------------------------------------------------------------------
    // Simulated OS Desktop Window Dragging, Z-Focus, Resizing & Canvas Pan
    // -----------------------------------------------------------------------
    function focusWindow(winEl) {
      document.querySelectorAll(".os-window").forEach(w => w.classList.remove("focused"));
      winEl.classList.add("focused");
      winEl.style.zIndex = String(++state.topZ);
    }

    document.querySelectorAll(".os-window").forEach(w => {
      w.addEventListener("pointerdown", () => focusWindow(w));
    });

    const dragWin = { active: false, el: null, ox: 0, oy: 0 };
    document.querySelectorAll("[data-drag-win]").forEach(bar => {
      bar.addEventListener("pointerdown", (e) => {
        if (e.target.closest("button")) return;
        const winEl = document.getElementById(bar.getAttribute("data-drag-win"));
        focusWindow(winEl);
        const stageRect = desktopStage.getBoundingClientRect();
        const winRect = winEl.getBoundingClientRect();
        winEl.style.right = "auto";
        winEl.style.left = `${winRect.left - stageRect.left}px`;
        winEl.style.top = `${winRect.top - stageRect.top}px`;
        dragWin.active = true;
        dragWin.el = winEl;
        dragWin.ox = e.clientX - winRect.left;
        dragWin.oy = e.clientY - winRect.top;
        state.inspectedStateId = "grabbing";
        syncLoupeMeta();
        renderStateDock();
        playTone("click");
      });
    });

    const rzWin = { active: false, el: null, dir: "ew", sx: 0, sy: 0, sw: 0, sh: 0, sl: 0 };
    document.querySelectorAll("[data-resize-win]").forEach(handle => {
      handle.addEventListener("pointerdown", (e) => {
        e.stopPropagation();
        const winEl = document.getElementById(handle.getAttribute("data-resize-win"));
        focusWindow(winEl);
        const stageRect = desktopStage.getBoundingClientRect();
        const winRect = winEl.getBoundingClientRect();
        rzWin.active = true;
        rzWin.el = winEl;
        rzWin.dir = handle.getAttribute("data-resize-dir");
        rzWin.sx = e.clientX;
        rzWin.sy = e.clientY;
        rzWin.sw = winRect.width;
        rzWin.sh = winRect.height;
        rzWin.sl = winRect.left - stageRect.left;
        state.inspectedStateId = (rzWin.dir === "nesw" ? "nwse" : rzWin.dir) + "_resize";
        syncLoupeMeta();
        renderStateDock();
      });
    });

    const panPad = document.getElementById("panPad");
    const panCanvas = document.getElementById("panCanvas");
    const panCtx = panCanvas.getContext("2d");
    const panDrag = { active: false, sx: 0, sy: 0, px: 0, py: 0 };

    function drawPanTicks() {
      panCtx.clearRect(0, 0, 210, 54);
      panCtx.fillStyle = state.dark ? "rgba(180,191,208,0.22)" : "rgba(63,71,86,0.20)";
      const ox = ((panDrag.px % 18) + 18) % 18;
      const oy = ((panDrag.py % 18) + 18) % 18;
      for (let y = oy; y < 54; y += 18) {
        for (let x = ox; x < 210; x += 18) {
          panCtx.fillRect(x, y, 2, 2);
        }
      }
    }
    drawPanTicks();

    panPad.addEventListener("pointerdown", (e) => {
      e.stopPropagation();
      panDrag.active = true;
      panDrag.sx = e.clientX - panDrag.px;
      panDrag.sy = e.clientY - panDrag.py;
      state.inspectedStateId = "move";
      syncLoupeMeta();
      renderStateDock();
    });

    window.addEventListener("pointermove", (e) => {
      if (dragWin.active && dragWin.el) {
        const sr = desktopStage.getBoundingClientRect();
        const nx = Math.max(8, Math.min(sr.width - 120, e.clientX - sr.left - dragWin.ox));
        const ny = Math.max(6, Math.min(sr.height - 48, e.clientY - sr.top - dragWin.oy));
        dragWin.el.style.left = `${Math.round(nx)}px`;
        dragWin.el.style.top = `${Math.round(ny)}px`;
      }
      if (rzWin.active && rzWin.el) {
        const dx = e.clientX - rzWin.sx;
        const dy = e.clientY - rzWin.sy;
        if (rzWin.dir === "ew" || rzWin.dir === "nwse") {
          rzWin.el.style.width = `${Math.round(Math.max(330, Math.min(680, rzWin.sw + dx)))}px`;
        }
        if (rzWin.dir === "nesw") {
          const nw = Math.round(Math.max(330, Math.min(680, rzWin.sw - dx)));
          rzWin.el.style.width = `${nw}px`;
          rzWin.el.style.left = `${Math.round(rzWin.sl + (rzWin.sw - nw))}px`;
        }
        if (rzWin.dir === "ns" || rzWin.dir === "nwse" || rzWin.dir === "nesw") {
          rzWin.el.style.height = `${Math.round(Math.max(250, Math.min(470, rzWin.sh + dy)))}px`;
        }
        document.getElementById("winEditorSizeBadge").textContent = `${rzWin.el.offsetWidth} × ${rzWin.el.offsetHeight}`;
      }
      if (panDrag.active) {
        panDrag.px = Math.round(e.clientX - panDrag.sx);
        panDrag.py = Math.round(e.clientY - panDrag.sy);
        drawPanTicks();
        document.getElementById("panCoordLabel").textContent = `move (${panDrag.px}, ${panDrag.py})`;
      }
    });

    window.addEventListener("pointerup", () => {
      dragWin.active = false;
      rzWin.active = false;
      panDrag.active = false;
    });

    // Desktop icons & menu bar shortcuts
    document.querySelectorAll("[data-desk-open]").forEach(btn => {
      btn.addEventListener("click", () => {
        const w = document.getElementById(btn.getAttribute("data-desk-open"));
        if (w) focusWindow(w);
      });
    });
    document.getElementById("focusEditorMenuBtn").addEventListener("click", () => focusWindow(document.getElementById("winEditor")));
    document.getElementById("focusCanvasMenuBtn").addEventListener("click", () => focusWindow(document.getElementById("winCanvas")));
    document.getElementById("focusLoupeMenuBtn").addEventListener("click", () => focusWindow(document.getElementById("winLoupe")));
    document.getElementById("triggerSleepMenuBtn").addEventListener("click", () => {
      state.sleeping = true;
      state.lastMoveAt = performance.now() - 5000;
      state.inspectedStateId = "sleep";
      syncLoupeMeta();
      renderStateDock();
      toast("已触发静止打盹彩蛋（移动鼠标即刻唤醒）");
    });

    document.getElementById("lockedFileTab").addEventListener("click", () => {
      playTone("error");
      toast("只读保护文件：触发禁用阻断指针 (not-allowed)");
    });

    document.getElementById("simProgressBtn").addEventListener("click", () => {
      state.timedState = "progress";
      state.timedUntil = performance.now() + 2600;
      state.inspectedStateId = "progress";
      syncLoupeMeta();
      renderStateDock();
    });
    document.getElementById("simWaitBtn").addEventListener("click", () => {
      state.timedState = "wait";
      state.timedUntil = performance.now() + 2600;
      state.inspectedStateId = "wait";
      syncLoupeMeta();
      renderStateDock();
    });

    document.getElementById("comboSparkBtn").addEventListener("click", (e) => {
      const now = performance.now();
      state.combo = (now - state.lastComboAt < 650) ? state.combo + 1 : 1;
      state.lastComboAt = now;
      const burst = state.combo >= 5;
      e.currentTarget.textContent = burst ? `过热星火 (${state.combo} 连击!)` : `连击火花 (${state.combo}/5)`;
      spawnSparks(state.mx, state.my, burst ? 18 : 6);
    });

    // -----------------------------------------------------------------------
    // Custom Cursor Stage Tracking & Particles
    // -----------------------------------------------------------------------
    const desktopStage = document.getElementById("desktopStage");
    const cursorActor = document.getElementById("cursorActor");
    const cursorSprite = document.getElementById("cursorSprite");
    const hotspotCross = document.getElementById("hotspotCross");
    const trailCanvas = document.getElementById("trailCanvas");
    const trailCtx = trailCanvas.getContext("2d");
    const loupeCanvas = document.getElementById("loupeCanvas");
    const loupeCtx = loupeCanvas.getContext("2d");

    function resizeTrailCanvas() {
      const r = desktopStage.getBoundingClientRect();
      trailCanvas.width = Math.max(1, Math.floor(r.width));
      trailCanvas.height = Math.max(1, Math.floor(r.height));
    }
    window.addEventListener("resize", resizeTrailCanvas);
    setTimeout(resizeTrailCanvas, 40);

    function spawnSparks(x, y, count) {
      const pal = currentMascot().palette || ["#DA7758", "#FBBF24"];
      for (let i = 0; i < count; i++) {
        const a = (Math.PI * 2 * i) / count + Math.random() * 0.4;
        const sp = 1.4 + Math.random() * 2.6;
        state.particles.push({
          x, y,
          vx: Math.cos(a) * sp,
          vy: Math.sin(a) * sp - 0.5,
          life: 1,
          color: pal[i % pal.length],
          sz: Math.random() > 0.4 ? 4 : 3,
        });
      }
    }

    function detectHoverRole(target) {
      const el = target && target.closest ? target.closest("[data-cursor]") : null;
      if (!el) return "default";
      const role = el.getAttribute("data-cursor");
      if (role === "nesw_resize") return "nwse_resize";
      return stateMap[role] ? role : "default";
    }

    desktopStage.addEventListener("pointerenter", (e) => {
      if (e.pointerType === "touch") return;
      state.inStage = true;
      desktopStage.classList.add("custom-cursor-active");
      cursorActor.style.display = "block";
      resizeTrailCanvas();
    });

    desktopStage.addEventListener("pointerleave", () => {
      state.inStage = false;
      desktopStage.classList.remove("custom-cursor-active");
      cursorActor.style.display = "none";
    });

    desktopStage.addEventListener("pointermove", (e) => {
      if (e.pointerType === "touch") return;
      if (!state.inStage) {
        state.inStage = true;
        desktopStage.classList.add("custom-cursor-active");
        cursorActor.style.display = "block";
      }
      const r = desktopStage.getBoundingClientRect();
      const nx = e.clientX - r.left;
      const ny = e.clientY - r.top;
      state.vx = nx - state.mx;
      state.mx = nx;
      state.my = ny;
      state.lastMoveAt = performance.now();
      state.sleeping = false;
      state.hoverStateId = detectHoverRole(e.target);
    });

    desktopStage.addEventListener("pointerdown", (e) => {
      state.lastMoveAt = performance.now();
      state.sleeping = false;
      const role = detectHoverRole(e.target);
      if (role !== "not_allowed") {
        state.clicking = true;
        state.clickAt = performance.now();
        playTone("click");
        spawnSparks(state.mx, state.my, 5);
      }
    });

    function resolveActiveState(now) {
      if (state.lockedStateId) return state.lockedStateId;
      if (dragWin.active) return "grabbing";
      if (rzWin.active) return (rzWin.dir === "nesw" ? "nwse" : rzWin.dir) + "_resize";
      if (panDrag.active) return "move";
      if (state.timedState && now < state.timedUntil) return state.timedState;
      if (state.timedState && now >= state.timedUntil) state.timedState = null;
      if (state.clicking && now - state.clickAt < 220) return "click";
      if (state.sleeping) return "sleep";
      return state.hoverStateId || "default";
    }

    // -----------------------------------------------------------------------
    // Preferences, Theme Mode, Native Actions & Custom PNG Workshop
    // -----------------------------------------------------------------------
    document.getElementById("themeToggleBtn").addEventListener("click", () => {
      state.dark = !state.dark;
      document.documentElement.classList.toggle("dark", state.dark);
      drawPanTicks();
      selectMascot(state.mascotId);
    });

    document.getElementById("sizeCycleBtn").addEventListener("click", (e) => {
      state.scaleIdx = (state.scaleIdx + 1) % state.scales.length;
      const sc = state.scales[state.scaleIdx];
      e.currentTarget.textContent = sc.label;
      cursorSprite.width = sc.px;
      cursorSprite.height = sc.px;
      selectMascot(state.mascotId);
    });

    document.getElementById("tiltToggleBtn").addEventListener("click", (e) => {
      state.tilt = !state.tilt;
      e.currentTarget.setAttribute("aria-pressed", String(state.tilt));
      e.currentTarget.textContent = state.tilt ? "已开启" : "已关闭";
    });

    document.getElementById("hotspotToggleBtn").addEventListener("click", (e) => {
      state.showHotspot = !state.showHotspot;
      e.currentTarget.setAttribute("aria-pressed", String(state.showHotspot));
      e.currentTarget.textContent = state.showHotspot ? "显示中" : "已隐藏";
      hotspotCross.style.display = state.showHotspot ? "block" : "none";
    });

    document.getElementById("slowToggleBtn").addEventListener("click", (e) => {
      state.slowMo = !state.slowMo;
      e.currentTarget.setAttribute("aria-pressed", String(state.slowMo));
      e.currentTarget.textContent = state.slowMo ? "0.35× 慢镜" : "正常速度";
    });

    document.getElementById("soundToggleBtn").addEventListener("click", (e) => {
      state.sound = !state.sound;
      e.currentTarget.setAttribute("aria-pressed", String(state.sound));
      e.currentTarget.textContent = state.sound ? "已开启" : "静音";
    });

    document.getElementById("exportSheetBtn").addEventListener("click", () => {
      closeAllPopovers();
      const c = document.createElement("canvas");
      c.width = 64 * 4;
      c.height = 64 * states.length;
      const ctx = c.getContext("2d");
      ctx.imageSmoothingEnabled = false;
      states.forEach((s, r) => {
        preloaded[state.mascotId][s.id].forEach((im, col) => ctx.drawImage(im, col * 64, r * 64, 64, 64));
      });
      const a = document.createElement("a");
      a.download = `PixCape-${state.mascotId}-64x64.png`;
      a.href = c.toDataURL("image/png");
      a.click();
    });

    // Loupe buttons
    document.getElementById("loupeBgBtn").addEventListener("click", (e) => {
      state.loupeBgIdx = (state.loupeBgIdx + 1) % 3;
      const box = document.getElementById("loupeStage");
      box.classList.remove("bg-checker", "bg-dark", "bg-light");
      const modes = [["bg-checker", "棋盘底"], ["bg-dark", "纯黑底"], ["bg-light", "纯白底"]];
      box.classList.add(modes[state.loupeBgIdx][0]);
      e.currentTarget.textContent = modes[state.loupeBgIdx][1];
    });

    document.getElementById("loupePlayBtn").addEventListener("click", (e) => {
      state.loupePlaying = !state.loupePlaying;
      e.currentTarget.textContent = state.loupePlaying ? "循环中" : "单步中";
      renderFrameRow();
    });

    function syncLockUI() {
      const locked = Boolean(state.lockedStateId);
      document.getElementById("loupeLockBtn").textContent = locked ? "解除锁定" : "锁定此态";
      document.getElementById("lockIndicator").style.display = locked ? "inline" : "none";
    }
    document.getElementById("loupeLockBtn").addEventListener("click", () => {
      state.lockedStateId = state.lockedStateId ? null : state.inspectedStateId;
      syncLockUI();
    });

    // Install Sheet
    function openInstallSheet() {
      closeAllPopovers();
      workshopSheet.classList.remove("open");
      syncInstallGuide();
      installSheet.classList.add("open");
    }
    document.getElementById("openInstallSheetBtn").addEventListener("click", openInstallSheet);

    document.querySelectorAll("#osSwitchTabs [data-os]").forEach(btn => {
      btn.addEventListener("click", () => {
        state.osTab = btn.getAttribute("data-os");
        syncInstallGuide();
      });
    });

    document.getElementById("copyInstallCmdBtn").addEventListener("click", () => {
      const txt = document.getElementById("installCmdCode").textContent;
      navigator.clipboard && navigator.clipboard.writeText(txt);
      toast("已复制安装命令");
    });

    // Native Desktop Apply / Restore
    async function triggerNativeApply() {
      const pt = state.scales[state.scaleIdx].px;
      const res = await Bridge.applyTheme(state.mascotId, pt);
      if (res && res.ok) {
        state.appliedTheme = state.mascotId;
        syncNativeRuntimeUI({ nativeSupported: true, activeTheme: state.mascotId });
      }
      if (res && res.message) toast(res.message);
    }
    document.getElementById("nativeApplyBtn").addEventListener("click", triggerNativeApply);

    document.getElementById("nativeRestoreBtn").addEventListener("click", async () => {
      const res = await Bridge.restoreDefaults();
      if (res && res.ok) {
        state.appliedTheme = null;
        syncNativeRuntimeUI({ nativeSupported: true, activeTheme: null });
      }
      if (res && res.message) toast(res.message);
    });

    // Custom PNG Pixel Workshop
    const calibCanvas = document.getElementById("calibCanvas");
    const calibCtx = calibCanvas.getContext("2d");

    function renderCustomCalibrator() {
      const work = document.createElement("canvas");
      work.width = 32;
      work.height = 32;
      const wctx = work.getContext("2d");
      wctx.clearRect(0, 0, 32, 32);

      if (state.customImg) {
        const pad = state.customOutline ? 2 : 0;
        wctx.drawImage(state.customImg, pad, pad, 32 - pad * 2, 32 - pad * 2);
      } else {
        // Starter pixel cape emblem
        wctx.fillStyle = "#f97316";
        wctx.fillRect(3, 3, 6, 6);
        wctx.fillStyle = "#6366f1";
        wctx.fillRect(10, 10, 14, 14);
        wctx.fillStyle = "#ffffff";
        wctx.fillRect(13, 14, 2, 3);
        wctx.fillRect(19, 14, 2, 3);
      }

      if (state.customOutline) {
        const imgData = wctx.getImageData(0, 0, 32, 32);
        const d = imgData.data;
        const aAt = (arr, x, y) => (x >= 0 && x < 32 && y >= 0 && y < 32) ? arr[(y * 32 + x) * 4 + 3] : 0;
        const p1 = new Uint8ClampedArray(d);
        for (let y = 0; y < 32; y++) {
          for (let x = 0; x < 32; x++) {
            const i = (y * 32 + x) * 4;
            if (d[i + 3] > 20) continue;
            if (aAt(d, x - 1, y) > 20 || aAt(d, x + 1, y) > 20 || aAt(d, x, y - 1) > 20 || aAt(d, x, y + 1) > 20) {
              p1[i] = 18; p1[i + 1] = 21; p1[i + 2] = 28; p1[i + 3] = 255;
            }
          }
        }
        const p2 = new Uint8ClampedArray(p1);
        for (let y = 0; y < 32; y++) {
          for (let x = 0; x < 32; x++) {
            const i = (y * 32 + x) * 4;
            if (p1[i + 3] > 20) continue;
            if (aAt(p1, x - 1, y) > 20 || aAt(p1, x + 1, y) > 20 || aAt(p1, x, y - 1) > 20 || aAt(p1, x, y + 1) > 20) {
              p2[i] = 255; p2[i + 1] = 255; p2[i + 2] = 255; p2[i + 3] = 240;
            }
          }
        }
        wctx.putImageData(new ImageData(p2, 32, 32), 0, 0);
      }

      const out64 = document.createElement("canvas");
      out64.width = 64;
      out64.height = 64;
      const octx = out64.getContext("2d");
      octx.imageSmoothingEnabled = false;
      octx.drawImage(work, 0, 0, 64, 64);
      state.customDataUrl = out64.toDataURL("image/png");

      calibCtx.clearRect(0, 0, 160, 160);
      calibCtx.imageSmoothingEnabled = false;
      calibCtx.drawImage(work, 0, 0, 160, 160);
      calibCtx.strokeStyle = "rgba(255,255,255,0.12)";
      calibCtx.lineWidth = 1;
      calibCtx.beginPath();
      for (let i = 0; i <= 32; i++) {
        calibCtx.moveTo(i * 5 + 0.5, 0); calibCtx.lineTo(i * 5 + 0.5, 160);
        calibCtx.moveTo(0, i * 5 + 0.5); calibCtx.lineTo(160, i * 5 + 0.5);
      }
      calibCtx.stroke();

      const hx = state.customHx * 5 + 2.5;
      const hy = state.customHy * 5 + 2.5;
      calibCtx.strokeStyle = "#ef4444";
      calibCtx.lineWidth = 2;
      calibCtx.beginPath();
      calibCtx.moveTo(hx - 8, hy); calibCtx.lineTo(hx + 8, hy);
      calibCtx.moveTo(hx, hy - 8); calibCtx.lineTo(hx, hy + 8);
      calibCtx.stroke();

      document.getElementById("calibCoordText").textContent = `点击靶心: (${state.customHx}, ${state.customHy}) px`;
    }

    function openWorkshop() {
      closeAllPopovers();
      installSheet.classList.remove("open");
      renderCustomCalibrator();
      workshopSheet.classList.add("open");
    }

    document.getElementById("openWorkshopBtnWeb").addEventListener("click", openWorkshop);
    document.getElementById("openWorkshopBtnNative").addEventListener("click", openWorkshop);
    document.getElementById("deskWorkshopIcon").addEventListener("click", openWorkshop);

    document.getElementById("calibPad").addEventListener("pointerdown", (e) => {
      const r = calibCanvas.getBoundingClientRect();
      state.customHx = Math.max(0, Math.min(31, Math.floor((e.clientX - r.left) / 5)));
      state.customHy = Math.max(0, Math.min(31, Math.floor((e.clientY - r.top) / 5)));
      renderCustomCalibrator();
    });

    document.getElementById("outlineSwitchBtn").addEventListener("click", (e) => {
      state.customOutline = !state.customOutline;
      e.currentTarget.setAttribute("aria-pressed", String(state.customOutline));
      e.currentTarget.textContent = state.customOutline ? "已开启" : "已关闭";
      renderCustomCalibrator();
    });

    document.getElementById("customPngInput").addEventListener("change", (e) => {
      const f = e.target.files && e.target.files[0];
      if (!f) return;
      const reader = new FileReader();
      reader.onload = () => {
        const im = new Image();
        im.onload = () => { state.customImg = im; renderCustomCalibrator(); };
        im.src = reader.result;
      };
      reader.readAsDataURL(f);
    });

    function saveCustomCape() {
      if (!state.customDataUrl) renderCustomCalibrator();
      const raw = (document.getElementById("customNameField").value || "MyCape").trim();
      const cid = "custom_" + raw.toLowerCase().replace(/[^a-z0-9]/g, "_");
      let item = mascots.find(m => m.id === cid);
      if (!item) {
        item = {
          id: cid,
          pack: "custom_local",
          series: "mascot",
          group: "coding",
          kind: "自定义导入",
          name: raw,
          cn_name: "自定义披风",
          product: "PixCape Workshop",
          accent: "#6366F1",
          ui_light_accent: "#4F46E5",
          palette: ["#6366F1", "#F97316", "#0EA5E9", "#10B981"],
          tagline: `由像素工坊自定义生成，点击靶心 (${state.customHx}, ${state.customHy})。`,
        };
        mascots.unshift(item);
      }
      DATA.frames2x[cid] = {};
      states.forEach(s => {
        DATA.frames2x[cid][s.id] = [state.customDataUrl, state.customDataUrl, state.customDataUrl, state.customDataUrl];
      });
      preloadMascot(item);
      state.packKey = "all";
      state.seriesKey = "all";
      document.getElementById("currentPackLabel").textContent = `全部已装主题包 (${mascots.length})`;
      renderSeriesCounts();
      selectMascot(cid);
      return raw;
    }

    document.getElementById("addCustomToDrawerBtn").addEventListener("click", () => {
      const name = saveCustomCape();
      workshopSheet.classList.remove("open");
      toast(`已将「${name}」加入左侧抽屉并在桌面激活试玩`);
    });

    document.getElementById("applyCustomNativeBtn").addEventListener("click", async () => {
      const name = saveCustomCape();
      const pt = state.scales[state.scaleIdx].px;
      const res = await Bridge.applyCustom(name, state.customDataUrl, state.customHx, state.customHy, pt);
      workshopSheet.classList.remove("open");
      if (res && res.message) toast(res.message);
    });

    // Global Keyboard Shortcuts
    window.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        closeAllPopovers();
        closeAllSheets();
        if (state.lockedStateId) {
          state.lockedStateId = null;
          syncLockUI();
        }
        return;
      }
      const tag = (e.target && e.target.tagName) || "";
      if (tag === "TEXTAREA" || tag === "INPUT") return;
      if (e.key === "[" || e.key === "]") {
        const idx = mascots.findIndex(m => m.id === state.mascotId);
        const next = (idx + (e.key === "]" ? 1 : -1) + mascots.length) % mascots.length;
        selectMascot(mascots[next].id);
      }
    });

    // -----------------------------------------------------------------------
    // 60fps Loupe & Simulated Cursor Render Loop
    // -----------------------------------------------------------------------
    function drawLoupe(frameIdx) {
      const s = stateMap[state.inspectedStateId] || stateMap.default;
      const img = preloaded[state.mascotId][s.id][frameIdx];
      loupeCtx.clearRect(0, 0, 144, 144);
      if (!img || !img.complete) return;
      const ox = 8, oy = 8, cell = 4; // 32 * 4 = 128px inside 144px canvas
      loupeCtx.imageSmoothingEnabled = false;
      loupeCtx.drawImage(img, ox, oy, 128, 128);

      loupeCtx.strokeStyle = state.loupeBgIdx === 2 ? "rgba(15,23,42,0.08)" : "rgba(255,255,255,0.09)";
      loupeCtx.lineWidth = 1;
      loupeCtx.beginPath();
      for (let i = 0; i <= 32; i++) {
        const p = ox + i * cell + 0.5;
        loupeCtx.moveTo(p, oy); loupeCtx.lineTo(p, oy + 128);
        loupeCtx.moveTo(ox, oy + i * cell + 0.5); loupeCtx.lineTo(ox + 128, oy + i * cell + 0.5);
      }
      loupeCtx.stroke();

      const hs = state.mascotId.startsWith("custom_") ? [state.customHx, state.customHy] : s.hotspot;
      const hx = ox + hs[0] * cell + cell / 2;
      const hy = oy + hs[1] * cell + cell / 2;
      loupeCtx.strokeStyle = "#ef4444";
      loupeCtx.lineWidth = 1.8;
      loupeCtx.beginPath();
      loupeCtx.moveTo(hx - 7, hy); loupeCtx.lineTo(hx + 7, hy);
      loupeCtx.moveTo(hx, hy - 7); loupeCtx.lineTo(hx, hy + 7);
      loupeCtx.stroke();
    }

    function frameLoop(now) {
      if (state.clicking && now - state.clickAt >= 220) state.clicking = false;
      if (state.inStage && !state.sleeping && !dragWin.active && !rzWin.active && now - state.lastMoveAt > 3600) {
        state.sleeping = true;
      }

      const speed = state.slowMo ? 0.35 : 1;
      const liveSid = resolveActiveState(now);
      const liveSpec = stateMap[liveSid] || stateMap.default;
      const liveFrame = Math.floor((now / 1000) * liveSpec.fps * speed) % 4;

      if (state.inStage) {
        const sc = state.scales[state.scaleIdx];
        const rawHs = state.mascotId.startsWith("custom_") ? [state.customHx, state.customHy] : liveSpec.hotspot;
        const hx = rawHs[0] * sc.mult;
        const hy = rawHs[1] * sc.mult;

        state.vx *= 0.85;
        const targetTilt = state.tilt ? Math.max(-14, Math.min(14, state.vx * 0.55)) : 0;
        state.tiltDeg += (targetTilt - state.tiltDeg) * 0.25;

        const url = DATA.frames2x[state.mascotId][liveSid][liveFrame];
        if (cursorSprite.getAttribute("src") !== url) cursorSprite.setAttribute("src", url);
        cursorSprite.style.transformOrigin = `${hx}px ${hy}px`;
        cursorSprite.style.transform = `rotate(${state.tiltDeg.toFixed(2)}deg)`;
        cursorActor.style.transform = `translate3d(${(state.mx - hx).toFixed(1)}px, ${(state.my - hy).toFixed(1)}px, 0)`;
        hotspotCross.style.left = `${hx}px`;
        hotspotCross.style.top = `${hy}px`;

        document.getElementById("liveRoleReadout").textContent = `${liveSpec.name} · ${liveSpec.css}`;
        document.getElementById("liveCoordReadout").textContent = `HS (${rawHs[0]}, ${rawHs[1]})`;
      }

      if (trailCanvas.width > 0) {
        trailCtx.clearRect(0, 0, trailCanvas.width, trailCanvas.height);
        for (let i = state.particles.length - 1; i >= 0; i--) {
          const p = state.particles[i];
          p.x += p.vx;
          p.y += p.vy;
          p.life -= 0.05;
          if (p.life <= 0) { state.particles.splice(i, 1); continue; }
          trailCtx.globalAlpha = Math.max(0, p.life);
          trailCtx.fillStyle = p.color;
          trailCtx.fillRect(Math.round(p.x), Math.round(p.y), p.sz, p.sz);
        }
        trailCtx.globalAlpha = 1;
      }

      const inspSpec = stateMap[state.inspectedStateId] || stateMap.default;
      const inspFrame = state.loupePlaying ? Math.floor((now / 1000) * inspSpec.fps * speed) % 4 : state.manualFrame;
      drawLoupe(inspFrame);
      if (state.loupePlaying) {
        document.querySelectorAll("#frameRow .frame-cell").forEach((c, idx) => c.classList.toggle("active", idx === inspFrame));
      }

      requestAnimationFrame(frameLoop);
    }

    renderSeriesCounts();
    selectMascot("clawd");
    Bridge.getStatus().then(syncNativeRuntimeUI);
    requestAnimationFrame(frameLoop);
  })();
  </script>
</body>
</html>
"""


def main():
    data_js = build_cursor_pack_data_js()
    final_html = HTML_TEMPLATE.replace("__CURSOR_PACK_DATA__", data_js)
    (ROOT_DIR / "index.html").write_text(final_html, encoding="utf-8")
    (ROOT_DIR / "PixCape-披风指针主题中心.html").write_text(final_html, encoding="utf-8")
    ui_dist = ROOT_DIR / "ui-dist"
    ui_dist.mkdir(parents=True, exist_ok=True)
    (ui_dist / "index.html").write_text(final_html, encoding="utf-8")
    print("Built redesigned PixCape Interactive Desktop Playground:", ROOT_DIR / "index.html", f"({len(final_html)//1024} KB)")


if __name__ == "__main__":
    main()
