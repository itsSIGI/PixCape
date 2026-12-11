#!/usr/bin/env python3
"""
Builds the PixCape Pixel Collectible Gallery & Specimen Studio UI:
- index.html (GitHub Pages Live Showcase)
- ui-dist/index.html (Tauri v2 & macOS Native Client Frontend)

Design Architecture:
- Tactile Pixel Hardware & Collectible Specimen Gallery (Teenage Engineering / Playdate / Raycast Store precision)
- Left 56%: 4-Column Collectible Pixel Character Cards (52x52 pixel pedestal, live hover animation, 3-chip brand palette, 1-click/double-click OS apply)
- Right 44%: 4x Pixel Grid Microscope + F1..F4 Filmstrip + 4x4 Live Animated 16-State Specimen Matrix + Integrated Tactile Feel Test Dock
"""

from __future__ import annotations
import base64
import hashlib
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
    manifest_path = SPRITE_DIR / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    states = manifest["states"]
    extra_states = manifest.get("extraOsStates", [])
    mascots = manifest["mascots"]
    frames2x: dict[str, dict[str, list[str]]] = {}
    pack_hasher = hashlib.sha256()

    for m in mascots:
        mid = m["id"]
        frames2x[mid] = {}
        mdir = SPRITE_DIR / mid
        m_hasher = hashlib.sha256()
        m_hasher.update(f"{mid}:{m.get('renderStyle', 'pixel')}:{m.get('name', '')}".encode("utf-8"))

        for st in states + extra_states:
            sid = st["id"]
            sp = mdir / f"{sid}_strip_2x.png"
            if sp.exists():
                m_hasher.update(sp.read_bytes())

        m["sha256"] = m_hasher.hexdigest()[:16]
        pack_hasher.update(f"{mid}:{m['sha256']};".encode("utf-8"))

        for st in states:
            sid = st["id"]
            strip = Image.open(mdir / f"{sid}_strip_2x.png").convert("RGBA")
            cell_w = strip.width // 4
            cell_h = strip.height
            frames2x[mid][sid] = [
                png_to_data_url(strip.crop((i * cell_w, 0, (i + 1) * cell_w, cell_h)))
                for i in range(4)
            ]

    manifest["contentHash"] = pack_hasher.hexdigest()[:16]
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    bundle = {
        "packs": manifest.get("packs", []),
        "groups": manifest["groups"],
        "mascots": mascots,
        "states": states,
        "frames2x": frames2x,
    }
    return "window.CURSOR_PACK_DATA = " + json.dumps(bundle, ensure_ascii=False) + ";\n"


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN" class="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>PixCape · Cross-Platform Pixel Cursor Studio</title>
  <link rel="icon" type="image/png" href="__APP_ICON_DATA_URL__" />
  <style>
    :root {
      color-scheme: light;
      --bg-chassis: #f1f4f9;
      --bg-surface: #ffffff;
      --bg-recessed: #e7ecf4;
      --bg-pedestal: #eef2f8;
      --bg-hover: #e2e8f2;
      --bg-code: #141822;
      --text-code: #eef2f8;
      --border: #d3dbe8;
      --border-strong: #b6c2d6;
      --text-primary: #11151f;
      --text-secondary: #3d4657;
      --text-muted: #4b5568;
      --accent: #c24129;
      --accent-soft: rgba(194, 65, 41, 0.11);
      --btn-primary-bg: #11151f;
      --btn-primary-fg: #ffffff;
      --focus-ring: #2563eb;
      --ok: #15803d;
      --ok-soft: rgba(21, 128, 61, 0.12);
      --danger: #b91c1c;
      --pop-shadow: 0 18px 40px -10px rgba(15, 21, 34, 0.18), 0 3px 10px rgba(15, 21, 34, 0.08);
      --font-sans: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Segoe UI", sans-serif;
      --font-mono: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
    }

    html.dark {
      color-scheme: dark;
      --bg-chassis: #0d1017;
      --bg-surface: #151a24;
      --bg-recessed: #0a0d13;
      --bg-pedestal: #10141d;
      --bg-hover: #1c2331;
      --bg-code: #0a0d13;
      --text-code: #e6edf6;
      --border: #232b3b;
      --border-strong: #354158;
      --text-primary: #f2f5fa;
      --text-secondary: #b4bfd2;
      --text-muted: #98a5bc;
      --accent: #ea6a47;
      --accent-soft: rgba(234, 106, 71, 0.15);
      --btn-primary-bg: #f2f5fa;
      --btn-primary-fg: #0d1017;
      --focus-ring: #60a5fa;
      --ok: #22c55e;
      --ok-soft: rgba(34, 197, 94, 0.15);
      --danger: #f43f5e;
      --pop-shadow: 0 22px 48px -10px rgba(0, 0, 0, 0.65), 0 4px 12px rgba(0, 0, 0, 0.42);
    }

    * { box-sizing: border-box; }
    ::selection { background: var(--accent); color: #ffffff; }

    html, body {
      margin: 0;
      padding: 0;
      height: 100%;
      background: var(--bg-chassis);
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

    button, input {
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

    /* App Shell */
    .studio-app {
      display: flex;
      flex-direction: column;
      height: 100vh;
      overflow: hidden;
    }

    /* Top Precision Studio Header */
    .studio-topbar {
      min-height: 54px;
      padding: 8px 18px;
      background: var(--bg-surface);
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-shrink: 0;
      position: relative;
      z-index: 50;
    }

    .topbar-left {
      display: flex;
      align-items: center;
      gap: 14px;
      flex: 1 1 auto;
      min-width: 0;
      overflow: hidden;
    }

    .brand-cluster {
      display: flex;
      align-items: center;
      gap: 10px;
      padding-right: 14px;
      border-right: 1px solid var(--border);
      flex-shrink: 0;
    }

    .brand-icon {
      width: 28px;
      height: 28px;
      display: block;
      flex-shrink: 0;
    }

    .brand-wordmark {
      margin: 0;
      font-size: 16px;
      font-weight: 720;
      letter-spacing: -0.025em;
    }

    .series-tabs {
      display: inline-flex;
      padding: 3px;
      border-radius: 9px;
      background: var(--bg-recessed);
      border: 1px solid var(--border);
      gap: 2px;
      max-width: 100%;
      overflow-x: auto;
      scrollbar-width: none;
    }
    .series-tabs::-webkit-scrollbar {
      display: none;
    }

    .series-tab {
      height: 26px;
      padding: 0 11px;
      border: none;
      border-radius: 6px;
      background: transparent;
      color: var(--text-secondary);
      font-size: 12px;
      font-weight: 560;
      white-space: nowrap;
      flex-shrink: 0;
      cursor: pointer;
      transition: background-color 130ms ease, color 130ms ease;
    }
    .series-tab:hover { color: var(--text-primary); }
    .series-tab[aria-selected="true"] {
      background: var(--bg-surface);
      color: var(--text-primary);
      font-weight: 650;
    }

    .topbar-right {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-shrink: 0;
    }

    .ctrl-btn {
      height: 32px;
      padding: 0 12px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--bg-surface);
      color: var(--text-primary);
      font-size: 12.5px;
      font-weight: 580;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      white-space: nowrap;
      text-decoration: none;
      cursor: pointer;
      transition: background-color 140ms ease, border-color 140ms ease;
    }
    .ctrl-btn:hover {
      background: var(--bg-hover);
      border-color: var(--border-strong);
    }
    .ctrl-btn.has-update {
      border-color: var(--ok);
      background: var(--ok-soft);
      color: var(--text-primary);
      font-weight: 640;
    }

    .icon-sq-btn {
      width: 32px;
      height: 32px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--bg-surface);
      color: var(--text-secondary);
      display: inline-grid;
      place-items: center;
      cursor: pointer;
      transition: background-color 140ms ease, color 140ms ease, border-color 140ms ease;
    }
    .icon-sq-btn:hover {
      background: var(--bg-hover);
      color: var(--text-primary);
      border-color: var(--border-strong);
    }

    /* Main 2-Zone Architectural Workspace */
    .studio-body {
      flex: 1;
      display: grid;
      grid-template-columns: minmax(0, 1.22fr) minmax(430px, 0.98fr);
      min-height: 0;
    }

    /* Zone 1: Collectible Pixel Character Gallery */
    .gallery-pane {
      overflow-y: auto;
      padding: 18px;
      border-right: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      gap: 14px;
    }

    .gallery-meta-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }

    .gallery-heading {
      margin: 0;
      font-size: 14px;
      font-weight: 660;
      letter-spacing: -0.01em;
    }

    .gallery-hint {
      font-size: 12px;
      color: var(--text-secondary);
    }

    .collectible-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(168px, 1fr));
      gap: 10px;
    }

    /* Tactile Cartridge / Specimen Card */
    .specimen-card {
      position: relative;
      padding: 12px;
      border-radius: 13px;
      border: 1px solid var(--border);
      background: var(--bg-surface);
      display: flex;
      flex-direction: column;
      gap: 10px;
      text-align: left;
      cursor: pointer;
      transition: border-color 140ms ease, background-color 140ms ease, transform 150ms cubic-bezier(0.22, 1, 0.36, 1);
    }
    .specimen-card:hover {
      border-color: var(--border-strong);
      background: var(--bg-hover);
      transform: translateY(-1px);
    }
    .specimen-card[aria-selected="true"] {
      border-color: var(--accent);
      background: var(--accent-soft);
    }

    .card-top-row {
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 8px;
    }

    /* Recessed Pixel Pedestal with Architectural Corner Ticks */
    .pixel-pedestal {
      width: 56px;
      height: 56px;
      border-radius: 10px;
      background: var(--bg-pedestal);
      border: 1px solid var(--border);
      display: grid;
      place-items: center;
      position: relative;
      flex-shrink: 0;
    }

    .palette-chips {
      display: flex;
      align-items: center;
      gap: 3px;
      padding-top: 2px;
    }
    .p-chip {
      width: 8px;
      height: 8px;
      border-radius: 2px;
      box-shadow: inset 0 0 0 1px rgba(128, 138, 158, 0.38);
    }

    .card-active-pill {
      padding: 2px 7px;
      border-radius: 5px;
      background: var(--ok-soft);
      border: 1px solid var(--ok);
      color: var(--text-primary);
      font-size: 11px;
      font-weight: 620;
    }

    .card-meta {
      display: flex;
      flex-direction: column;
      gap: 3px;
      min-width: 0;
    }
    .card-name {
      font-size: 13.5px;
      font-weight: 680;
      letter-spacing: -0.01em;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      line-height: 1.2;
    }
    .card-subline {
      font-size: 11.5px;
      color: var(--text-secondary);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    /* Zone 2: Character Specimen Poster & Live Feel Stage */
    .inspector-pane {
      background: var(--bg-surface);
      display: flex;
      flex-direction: column;
      min-height: 0;
      overflow-y: auto;
    }

    /* Section A: Hero Specimen Header */
    .hero-specimen {
      padding: 18px 20px 16px;
      border-bottom: 1px solid var(--border);
      display: grid;
      grid-template-columns: 148px minmax(0, 1fr);
      gap: 16px;
      align-items: start;
    }

    .loupe-column {
      display: flex;
      flex-direction: column;
      gap: 7px;
      width: 148px;
      min-width: 0;
    }

    .loupe-frame {
      width: 148px;
      height: 148px;
      border-radius: 12px;
      border: 1px solid var(--border);
      position: relative;
      display: grid;
      place-items: center;
      overflow: hidden;
    }
    .loupe-frame.bg-checker {
      background-color: #161b26;
      background-image:
        linear-gradient(45deg, #212838 25%, transparent 25%),
        linear-gradient(-45deg, #212838 25%, transparent 25%),
        linear-gradient(45deg, transparent 75%, #212838 75%),
        linear-gradient(-45deg, transparent 75%, #212838 75%);
      background-size: 14px 14px;
      background-position: 0 0, 0 7px, 7px -7px, -7px 0;
    }
    .loupe-frame.bg-dark { background: #090c12; }
    .loupe-frame.bg-light { background: #f8fafc; }

    .surface-cycle-btn {
      position: absolute;
      right: 6px;
      bottom: 6px;
      height: 22px;
      padding: 0 7px;
      border-radius: 5px;
      border: 1px solid rgba(148, 163, 184, 0.35);
      background: rgba(15, 20, 30, 0.78);
      color: #f1f5f9;
      font-size: 11px;
      font-weight: 560;
      cursor: pointer;
    }

    .filmstrip {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 4px;
      width: 148px;
    }
    .film-cell {
      height: 28px;
      padding: 0 2px;
      min-width: 0;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--bg-recessed);
      font-family: var(--font-mono);
      font-size: 10.5px;
      color: var(--text-secondary);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 2px;
      cursor: pointer;
    }
    .film-cell.active {
      border-color: var(--accent);
      background: var(--accent-soft);
      color: var(--text-primary);
      font-weight: 650;
    }

    .hero-info {
      display: flex;
      flex-direction: column;
      gap: 10px;
      min-width: 0;
    }

    .hero-title-line {
      display: flex;
      align-items: baseline;
      flex-wrap: wrap;
      gap: 8px;
    }
    .hero-name {
      margin: 0;
      font-size: 20px;
      font-weight: 740;
      letter-spacing: -0.025em;
      line-height: 1.15;
    }
    .hero-cn {
      font-size: 13.5px;
      font-weight: 560;
      color: var(--text-secondary);
    }

    .hero-meta-tags {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px;
      font-size: 12px;
      color: var(--text-secondary);
    }
    .meta-pill {
      padding: 3px 8px;
      border-radius: 6px;
      background: var(--bg-recessed);
      border: 1px solid var(--border);
      font-family: var(--font-mono);
      font-size: 11.5px;
    }

    .hero-desc {
      margin: 0;
      font-size: 13px;
      color: var(--text-secondary);
      line-height: 1.5;
    }

    .apply-bar {
      display: flex;
      align-items: center;
      gap: 8px;
      padding-top: 2px;
    }

    .size-seg {
      display: inline-flex;
      padding: 2px;
      border-radius: 8px;
      background: var(--bg-recessed);
      border: 1px solid var(--border);
    }
    .size-opt {
      height: 30px;
      padding: 0 9px;
      border: none;
      border-radius: 6px;
      background: transparent;
      color: var(--text-secondary);
      font-size: 11.5px;
      font-weight: 580;
      cursor: pointer;
    }
    .size-opt[aria-checked="true"] {
      background: var(--bg-surface);
      color: var(--text-primary);
      font-weight: 660;
    }

    .primary-action-btn {
      flex: 1;
      height: 34px;
      padding: 0 14px;
      border-radius: 9px;
      border: none;
      background: var(--btn-primary-bg);
      color: var(--btn-primary-fg);
      font-size: 13px;
      font-weight: 660;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 7px;
      white-space: nowrap;
      cursor: pointer;
      transition: opacity 140ms ease, transform 120ms ease;
    }
    .primary-action-btn:hover { opacity: 0.92; }
    .primary-action-btn:active { transform: scale(0.985); }

    /* Section B: 4x4 Live Animated 16-State Specimen Matrix */
    .matrix-section {
      padding: 14px 20px;
      border-bottom: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .section-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }
    .section-title {
      margin: 0;
      font-size: 13px;
      font-weight: 660;
    }

    .state-matrix {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 6px;
    }

    .matrix-cell {
      padding: 7px 6px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--bg-recessed);
      display: flex;
      align-items: center;
      gap: 7px;
      text-align: left;
      cursor: pointer;
      min-width: 0;
      transition: border-color 130ms ease, background-color 130ms ease;
    }
    .matrix-cell:hover {
      border-color: var(--border-strong);
      background: var(--bg-hover);
    }
    .matrix-cell.selected {
      border-color: var(--accent);
      background: var(--accent-soft);
    }

    .matrix-cell-text {
      display: flex;
      flex-direction: column;
      min-width: 0;
    }
    .m-state-cn {
      font-size: 12px;
      font-weight: 600;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      line-height: 1.2;
    }
    .m-state-id {
      font-family: var(--font-mono);
      font-size: 11px;
      color: var(--text-muted);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    /* Section C: Integrated Tactile Feel Test Pad */
    .feel-pad-section {
      flex: 1;
      padding: 14px 20px 18px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      position: relative;
    }

    .feel-stage {
      flex: 1;
      min-height: 138px;
      padding: 12px;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: var(--bg-recessed);
      position: relative;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 10px;
    }
    .feel-stage.custom-cursor-active,
    .feel-stage.custom-cursor-active * {
      cursor: url("data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=") 0 0, none !important;
    }

    .feel-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
    }

    .feel-widget {
      height: 32px;
      padding: 0 11px;
      border-radius: 8px;
      border: 1px solid var(--border-strong);
      background: var(--bg-surface);
      font-size: 12px;
      font-weight: 560;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      white-space: nowrap;
    }

    .feel-input {
      flex: 1;
      min-width: 150px;
      height: 32px;
      padding: 0 11px;
      border-radius: 8px;
      border: 1px solid var(--border-strong);
      background: var(--bg-surface);
      font-size: 12px;
    }

    .feel-track-hint {
      text-align: center;
      font-size: 12px;
      color: var(--text-muted);
      pointer-events: none;
      user-select: none;
    }

    .swatch-mini-bar {
      height: 32px;
      border-radius: 8px;
      overflow: hidden;
      border: 1px solid var(--border-strong);
      display: inline-grid;
      grid-template-columns: repeat(4, 18px);
    }

    .resize-pill-group {
      display: inline-flex;
      border-radius: 8px;
      border: 1px solid var(--border-strong);
      background: var(--bg-surface);
      overflow: hidden;
    }
    .rz-zone {
      padding: 7px 8px;
      display: inline-flex;
      align-items: center;
      font-size: 11.5px;
      font-weight: 560;
      border-right: 1px solid var(--border);
    }
    .rz-zone:last-child { border-right: none; }

    /* Custom Cursor Overlay inside Feel Stage */
    #trailCanvas {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
      z-index: 30;
    }
    #cursorActor {
      position: absolute;
      top: 0;
      left: 0;
      pointer-events: none;
      z-index: 40;
      display: none;
      will-change: transform;
    }
    #cursorSprite {
      display: block;
      filter: drop-shadow(0 3px 6px rgba(0, 0, 0, 0.28));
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

    /* Popovers & Modal Sheets */
    .popover {
      position: absolute;
      background: var(--bg-surface);
      border: 1px solid var(--border-strong);
      box-shadow: var(--pop-shadow);
      border-radius: 12px;
      padding: 12px;
      z-index: 150;
      display: none;
    }
    .popover.open { display: block; }

    #prefsPopover {
      top: 52px;
      right: 18px;
      width: 256px;
    }

    .pref-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 6px 0;
      font-size: 12.5px;
      color: var(--text-secondary);
    }
    .toggle-pill {
      height: 25px;
      padding: 0 9px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--bg-recessed);
      color: var(--text-secondary);
      font-size: 11.5px;
      font-weight: 580;
      cursor: pointer;
    }
    .toggle-pill[aria-pressed="true"] {
      border-color: var(--accent);
      background: var(--accent-soft);
      color: var(--text-primary);
    }

    .pack-item {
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
    .pack-item:hover { background: var(--bg-hover); }
    .pack-item[aria-selected="true"] { background: var(--accent-soft); }

    .sheet-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(8, 11, 18, 0.54);
      backdrop-filter: blur(3px);
      -webkit-backdrop-filter: blur(3px);
      z-index: 220;
      display: none;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }
    .sheet-backdrop.open { display: flex; }

    .sheet-dialog {
      width: 100%;
      max-width: 560px;
      background: var(--bg-surface);
      border: 1px solid var(--border-strong);
      border-radius: 15px;
      box-shadow: var(--pop-shadow);
      overflow: hidden;
    }
    .sheet-head {
      padding: 14px 18px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    .sheet-title { margin: 0; font-size: 15px; font-weight: 680; }
    .sheet-body { padding: 18px; display: flex; flex-direction: column; gap: 14px; }

    .os-tabs { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; }
    .cmd-box {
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

    .workshop-layout {
      display: grid;
      grid-template-columns: 164px minmax(0, 1fr);
      gap: 16px;
      align-items: start;
    }

    .toast {
      position: fixed;
      bottom: 20px;
      left: 50%;
      transform: translateX(-50%) translateY(8px);
      padding: 9px 15px;
      border-radius: 9px;
      background: var(--text-primary);
      color: var(--bg-surface);
      font-size: 12.5px;
      font-weight: 600;
      box-shadow: var(--pop-shadow);
      opacity: 0;
      pointer-events: none;
      transition: opacity 150ms ease, transform 150ms ease;
      z-index: 300;
    }
    .toast.visible { opacity: 1; transform: translateX(-50%) translateY(0); }

    @media (max-width: 1040px) {
      .studio-topbar { flex-wrap: wrap; padding: 10px 16px; }
      .topbar-left { flex-basis: 100%; }
    }

    @media (max-width: 980px) {
      .studio-app { height: auto; min-height: 100vh; overflow: visible; }
      .studio-topbar { height: auto; padding: 10px 14px; flex-wrap: wrap; }
      .topbar-left { flex-wrap: wrap; }
      .studio-body { grid-template-columns: 1fr; }
      .gallery-pane { border-right: none; border-bottom: 1px solid var(--border); max-height: 430px; }
      .hero-specimen { grid-template-columns: 1fr; }
      .state-matrix { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .workshop-layout { grid-template-columns: 1fr; }
      .os-tabs { grid-template-columns: repeat(2, 1fr); }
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
  <div class="studio-app">
    <!-- Top Studio Bar -->
    <header class="studio-topbar">
      <div class="topbar-left">
        <div class="brand-cluster">
          <img src="__APP_ICON_DATA_URL__" width="28" height="28" class="brand-icon pixelated" alt="" />
          <h1 class="brand-wordmark">PixCape</h1>
        </div>

        <div id="seriesTabsBar" class="series-tabs" role="tablist" aria-label="按主题分组筛选"></div>
      </div>

      <div class="topbar-right">
        <button id="nativeLiveFxBtn" type="button" class="ctrl-btn" aria-pressed="true" style="display:none;" title="开启或关闭全桌面左键点击爆点形变与 4 秒静止自动打盹">全局特效: 开</button>
        <button id="nativeUpdateBtn" type="button" class="ctrl-btn tabular" style="display:none;" title="检查云端新主题包热更新与客户端新版本">检查更新</button>
        <button id="nativeRestoreTopBtn" type="button" class="ctrl-btn" style="display:none;">恢复原厂</button>
        <button id="openWorkshopTopBtn" type="button" class="ctrl-btn">
          <svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true">
            <path d="M8 3v10M3 8h10" />
          </svg>
          <span>像素工坊</span>
        </button>
        <a id="webDownloadClientLink" href="https://github.com/itsSIGI/PixCape/releases" target="_blank" rel="noopener noreferrer" class="ctrl-btn">下载客户端 ↗</a>

        <button id="themeModeBtn" type="button" class="icon-sq-btn" aria-label="切换深色与浅色工作台" title="切换深色 / 浅色工作台">
          <svg width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <circle cx="8" cy="8" r="3.2" />
            <path d="M8 1.8v1.5M8 12.7v1.5M1.8 8h1.5M12.7 8h1.5M3.6 3.6l1.1 1.1M11.3 11.3l1.1 1.1M12.4 3.6l-1.1 1.1M4.7 11.3l-1.1 1.1" />
          </svg>
        </button>
        <button id="prefsTriggerBtn" type="button" class="icon-sq-btn" aria-label="打开试玩与导出调校面板" aria-expanded="false" aria-controls="prefsPopover" title="手感调校与图集导出">
          <svg width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true">
            <line x1="2.5" y1="4.5" x2="13.5" y2="4.5" />
            <circle cx="6" cy="4.5" r="1.6" fill="var(--bg-surface)" />
            <line x1="2.5" y1="11.5" x2="13.5" y2="11.5" />
            <circle cx="10.5" cy="11.5" r="1.6" fill="var(--bg-surface)" />
          </svg>
        </button>
      </div>

      <!-- Preferences Popover -->
      <div id="prefsPopover" class="popover" role="dialog" aria-label="手感调校与图集导出">
        <div style="font-size:12.5px;font-weight:660;margin-bottom:8px;">试玩参数与精灵导出</div>
        <div class="pref-row">
          <span>移动物理倾角</span>
          <button id="tiltBtn" type="button" class="toggle-pill" aria-pressed="true">已开启</button>
        </div>
        <div class="pref-row">
          <span>试玩靶心红十字</span>
          <button id="reticleBtn" type="button" class="toggle-pill" aria-pressed="false">已隐藏</button>
        </div>
        <div class="pref-row">
          <span>0.35× 逐帧慢镜</span>
          <button id="slowMoBtn" type="button" class="toggle-pill" aria-pressed="false">正常速度</button>
        </div>
        <div class="pref-row">
          <span>点击微拟音</span>
          <button id="soundBtn" type="button" class="toggle-pill" aria-pressed="true">已开启</button>
        </div>
        <div style="margin-top:8px;padding-top:8px;border-top:1px solid var(--border);display:flex;justify-content:space-between;align-items:center;">
          <span style="font-size:12px;color:var(--text-muted);">按 [ / ] 快速切换角色</span>
          <button id="exportPngBtn" type="button" class="toggle-pill">导出 PNG 图集</button>
        </div>
      </div>
    </header>

    <!-- Main 2-Zone Studio Body -->
    <main class="studio-body">
      <!-- Left: Collectible Pixel Character Gallery -->
      <section class="gallery-pane" aria-label="像素角色陈列馆">
        <div class="gallery-meta-bar">
          <h2 class="gallery-heading tabular" id="gallerySectionTitle">全部主题 (42)</h2>
          <span class="gallery-hint" id="galleryActionHint">悬停卡片预览动态，点击检视全套 16 态动作</span>
        </div>

        <div id="collectibleGrid" class="collectible-grid" role="listbox" aria-label="主题角色列表"></div>
      </section>

      <!-- Right: Specimen Inspector, 4x4 Live Matrix & Tactile Feel Dock -->
      <aside class="inspector-pane" aria-label="角色逐帧显微镜与全状态图鉴">
        <!-- Section A: Hero Specimen Stage -->
        <div class="hero-specimen">
          <div class="loupe-column">
            <div id="loupeFrame" class="loupe-frame bg-checker">
              <canvas id="loupeCanvas" width="140" height="140" class="pixelated"></canvas>
              <button id="surfaceCycleBtn" type="button" class="surface-cycle-btn">棋盘底</button>
            </div>
            <div id="filmstrip" class="filmstrip" role="group" aria-label="4 帧动画单步切换"></div>
          </div>

          <div class="hero-info">
            <div class="hero-title-line">
              <h2 class="hero-name" id="heroName">Clawd</h2>
              <span class="hero-cn" id="heroCn">终端像素蟹</span>
            </div>

            <div class="hero-meta-tags tabular">
              <span class="meta-pill" id="heroProduct">Claude Code</span>
              <span class="meta-pill" id="heroRoleBadge">default · HS(2,2)</span>
              <span class="meta-pill" id="heroFpsBadge">4 FPS</span>
            </div>

            <p class="hero-desc" id="heroDesc"></p>

            <div class="apply-bar">
              <div class="size-seg tabular" role="radiogroup" aria-label="指针应用尺寸">
                <button type="button" class="size-opt" role="radio" data-pt="32" aria-checked="false">32pt</button>
                <button type="button" class="size-opt" role="radio" data-pt="40" aria-checked="true">40pt</button>
                <button type="button" class="size-opt" role="radio" data-pt="48" aria-checked="false">48pt</button>
              </div>

              <button id="primaryActionBtn" type="button" class="primary-action-btn">安装此主题</button>
            </div>
          </div>
        </div>

        <!-- Section B: 4x4 Live Animated 16-State Specimen Matrix -->
        <div class="matrix-section">
          <div class="section-bar">
            <h3 class="section-title">16 态实时动态指针图鉴（点击任一格放大检视）</h3>
            <div style="display:flex;gap:6px;">
              <button id="playToggleBtn" type="button" class="toggle-pill" aria-pressed="true">全部动态播放中</button>
              <button id="lockRoleBtn" type="button" class="toggle-pill" aria-pressed="false">锁定试玩态</button>
            </div>
          </div>

          <div id="stateMatrix" class="state-matrix" role="listbox" aria-label="16 种系统光标状态矩阵"></div>
        </div>

        <!-- Section C: Integrated Tactile Feel Test Dock & Real OS Self-Test Strip -->
        <div class="feel-pad-section">
          <div class="section-bar">
            <div style="display:flex;align-items:center;gap:6px;">
              <button id="stageModeSimBtn" type="button" class="toggle-pill" aria-pressed="true">试玩触控板</button>
              <button id="stageModeRealBtn" type="button" class="toggle-pill" aria-pressed="false">真机光标自检</button>
            </div>
            <span id="liveFeelReadout" class="tabular" style="font-size:12px;color:var(--text-secondary);">常规指向 · default</span>
          </div>

          <!-- Tab 1: Simulated Preview Trackpad (Tests any selected theme before applying) -->
          <div id="feelStage" class="feel-stage" data-cursor="default">
            <div class="feel-row">
              <button id="sparkTestBtn" type="button" class="feel-widget tabular" data-cursor="pointer">连击脉冲 (0/5)</button>
              <input type="text" class="feel-input" data-cursor="text" value="移入此处体验 I-Beam 工字梁输入..." aria-label="测试文本输入光标" autocomplete="off" spellcheck="false" />
              <button id="grabTestChip" type="button" class="feel-widget" data-cursor="grab">按住抓握 (grab)</button>
            </div>

            <div class="feel-track-hint">在此触控板区域自由滑动鼠标体验物理倾角，或停驻 3.5 秒触发静止打盹</div>

            <div class="feel-row" style="justify-content:space-between;">
              <div class="resize-pill-group">
                <span class="rz-zone" data-cursor="ew_resize">↔ 横向</span>
                <span class="rz-zone" data-cursor="ns_resize">↕ 纵向</span>
                <span class="rz-zone" data-cursor="nwse_resize">↖↘ 对角</span>
                <span class="rz-zone" data-cursor="move">✥ 平移</span>
              </div>

              <div id="miniSwatchBar" class="swatch-mini-bar" data-cursor="crosshair" title="1px 净空准星取色"></div>

              <button id="denyTestBtn" type="button" class="feel-widget" data-cursor="not_allowed" style="color:var(--text-muted);padding:0 9px;">禁区</button>
              <button id="sleepTestBtn" type="button" class="feel-widget" data-cursor="help" style="padding:0 9px;">打盹 Zzz</button>
            </div>

            <canvas id="trailCanvas"></canvas>
            <div id="cursorActor">
              <img id="cursorSprite" src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAAC0lEQVQI12NgAAIAAAUAAeImBZsAAAAASUVORK5CYII=" width="40" height="40" class="pixelated" alt="" />
              <div id="hotspotCross" style="display:none;"></div>
            </div>
          </div>

          <!-- Tab 2: Real Hardware OS Cursor Self-Test Strip (NO cursor:none, verifies live WindowServer / OS slots) -->
          <div id="realOsStage" class="feel-stage" style="display:none;">
            <div class="feel-row">
              <span class="feel-widget" style="cursor:pointer;">链接 pointer</span>
              <input type="text" class="feel-input" style="cursor:text;" value="真机系统输入光标 I-Beam" aria-label="真机系统输入光标验证" autocomplete="off" spellcheck="false" />
              <span class="feel-widget" style="cursor:grab;">抓手 grab</span>
              <span class="feel-widget" style="cursor:crosshair;">准星 crosshair</span>
            </div>

            <div class="feel-row" style="justify-content:space-between;">
              <div class="resize-pill-group">
                <span class="rz-zone" style="cursor:ew-resize;">↔ 横向拉伸</span>
                <span class="rz-zone" style="cursor:ns-resize;">↕ 纵向拉伸</span>
                <span class="rz-zone" style="cursor:nwse-resize;">↖↘ 对角缩放</span>
                <span class="rz-zone" style="cursor:not-allowed;">禁区阻断</span>
              </div>

              <div style="display:flex;flex-wrap:wrap;gap:6px;">
                <button type="button" class="toggle-pill" data-os-preview="wait" style="cursor:wait;">真机繁忙 wait</button>
                <button type="button" class="toggle-pill" data-os-preview="progress" style="cursor:progress;">真机思考 progress</button>
                <button type="button" class="toggle-pill" data-os-preview="help" style="cursor:help;">真机帮助 help</button>
                <button type="button" class="toggle-pill" data-os-preview="sleep" style="cursor:pointer;">真机打盹 sleep</button>
              </div>
            </div>

            <div style="font-size:11.5px;color:var(--text-secondary);line-height:1.45;">
              客户端后台驻留时，全桌面真实点击自动触发按下脉冲与像素爆点，静止 4 秒自动打盹；繁忙与帮助由应用按需调用，点击右侧四枚按钮可在真机光标上直接实测 2.4 秒。
            </div>
          </div>
        </div>
      </aside>
    </main>
  </div>

  <!-- Modal 1: Cross-Platform Install & Download Sheet (Web Mode) -->
  <div id="installSheet" class="sheet-backdrop" role="dialog" aria-modal="true" aria-labelledby="installSheetTitle">
    <div class="sheet-dialog">
      <div class="sheet-head">
        <h2 class="sheet-title" id="installSheetTitle">安装当前指针主题</h2>
        <button type="button" class="icon-sq-btn" data-close-sheet="installSheet" aria-label="关闭安装窗口">
          <svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M4 4l8 8M12 4l-8 8"/></svg>
        </button>
      </div>
      <div class="sheet-body">
        <div class="os-tabs" id="osTabs" role="tablist" aria-label="选择操作系统">
          <button type="button" class="ctrl-btn" data-os="macos" aria-selected="true">macOS</button>
          <button type="button" class="ctrl-btn" data-os="windows" aria-selected="false">Windows</button>
          <button type="button" class="ctrl-btn" data-os="linux" aria-selected="false">Linux</button>
          <button type="button" class="ctrl-btn" data-os="web" aria-selected="false">Web CSS</button>
        </div>
        <div id="osGuideText" style="font-size:13px;color:var(--text-secondary);line-height:1.55;"></div>
        <div class="cmd-box tabular">
          <code id="installCmdCode" style="white-space:nowrap;">open ./PixCape.app</code>
          <button id="copyCmdBtn" type="button" class="toggle-pill" style="background:#262f42;color:#f8fafc;border-color:#3b4963;flex-shrink:0;">复制命令</button>
        </div>
        <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;">
          <span style="font-size:12.5px;color:var(--text-muted);">推荐直接下载桌面端一键换肤与随时还原原厂</span>
          <a href="https://github.com/itsSIGI/PixCape/releases" target="_blank" rel="noopener noreferrer" class="primary-action-btn" style="flex:0 0 auto;text-decoration:none;height:32px;">前往 Releases 下载 ↗</a>
        </div>
      </div>
    </div>
  </div>

  <!-- Modal 2: Custom PNG Pixel Workshop -->
  <div id="workshopSheet" class="sheet-backdrop" role="dialog" aria-modal="true" aria-labelledby="workshopTitle">
    <div class="sheet-dialog">
      <div class="sheet-head">
        <h2 class="sheet-title" id="workshopTitle">PixCape 像素工坊 · 导入 PNG 自动双层护边与校准靶心</h2>
        <button type="button" class="icon-sq-btn" data-close-sheet="workshopSheet" aria-label="关闭像素工坊">
          <svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M4 4l8 8M12 4l-8 8"/></svg>
        </button>
      </div>
      <div class="sheet-body">
        <div class="workshop-layout">
          <div>
            <div id="calibPad" class="loupe-frame bg-checker" style="width:160px;height:160px;cursor:crosshair;" title="点击网格设定红色 Hotspot 点击判定点">
              <canvas id="calibCanvas" width="160" height="160" class="pixelated"></canvas>
            </div>
            <div id="calibReadout" class="tabular" style="font-size:12.5px;color:var(--text-secondary);margin-top:6px;text-align:center;">
              Hotspot: (2, 2) px
            </div>
          </div>

          <div style="display:flex;flex-direction:column;gap:11px;">
            <p style="margin:0;font-size:13px;color:var(--text-secondary);line-height:1.55;">
              导入任意透明 PNG（游戏、动漫、潮玩或自绘像素图标），自动生成 <strong>1px 深墨线 + 1px 亮白光晕</strong>，深浅桌面背景均清晰锐利。
            </p>
            <div style="display:flex;gap:8px;align-items:center;">
              <label class="ctrl-btn" style="cursor:pointer;">
                <span>选择 PNG 图标...</span>
                <input id="customFileInput" type="file" accept="image/png,image/webp,image/gif" style="display:none;" />
              </label>
              <input id="customNameInput" type="text" value="MyCape" maxlength="20" aria-label="自定义主题名" autocomplete="off" spellcheck="false" style="flex:1;height:32px;padding:0 10px;border-radius:8px;border:1px solid var(--border-strong);background:var(--bg-recessed);" />
            </div>
            <div class="pref-row" style="padding:2px 0;">
              <span>自动双层反差护边 (1px 墨 + 1px 白)</span>
              <button id="outlineToggleBtn" type="button" class="toggle-pill" aria-pressed="true">已开启</button>
            </div>
            <div style="display:flex;gap:8px;padding-top:4px;">
              <button id="saveCustomBtn" type="button" class="primary-action-btn">加入陈列馆并预览</button>
              <button id="applyCustomDirectBtn" type="button" class="ctrl-btn" style="display:none;">直接应用到系统</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div id="toastBar" class="toast" role="status" aria-live="polite"></div>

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

    // Native Bridge (Tauri v2 / macOS WKWebView / Web)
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
            if (this.callbacks[id]) { delete this.callbacks[id]; resolve({ ok: false, message: "原生调用超时" }); }
          }, 95000);
        });
      },
      async getStatus() {
        this.detect();
        if (this.mode === "tauri") return await window.__TAURI__.core.invoke("get_system_status");
        if (this.mode === "macos-wk") return await this.callMacWK("get_system_status");
        return { platform: "web", activeTheme: null, cursorSize: 40, nativeSupported: false };
      },
      async getOtaPatch() {
        this.detect();
        if (this.mode === "tauri") return await window.__TAURI__.core.invoke("get_ota_patch");
        if (this.mode === "macos-wk") return await this.callMacWK("get_ota_patch");
        return { hasPatch: false };
      },
      async checkUpdates() {
        this.detect();
        if (this.mode === "tauri") return await window.__TAURI__.core.invoke("check_for_updates");
        if (this.mode === "macos-wk") return await this.callMacWK("check_for_updates");
        return { ok: false, webOnly: true };
      },
      async syncOtaThemes() {
        this.detect();
        if (this.mode === "tauri") return await window.__TAURI__.core.invoke("sync_ota_themes");
        if (this.mode === "macos-wk") return await this.callMacWK("sync_ota_themes");
        return { ok: false, webOnly: true };
      },
      async installAppUpdate(downloadUrl) {
        this.detect();
        if (this.mode === "tauri") return await window.__TAURI__.core.invoke("install_app_update", { downloadUrl });
        if (this.mode === "macos-wk") return await this.callMacWK("install_app_update", { downloadUrl });
        return { ok: false, webOnly: true };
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
      async setLiveFx(enabled) {
        this.detect();
        if (this.mode === "tauri") return await window.__TAURI__.core.invoke("set_live_fx_enabled", { enabled });
        if (this.mode === "macos-wk") return await this.callMacWK("set_live_fx_enabled", { enabled });
        return { ok: false, webOnly: true };
      },
      setFeelStageHover(hovering) {
        this.detect();
        if (this.mode === "tauri") {
          window.__TAURI__.core.invoke("set_feel_stage_hover", { hovering }).catch(() => {});
        } else if (this.mode === "macos-wk") {
          window.webkit.messageHandlers.pixCape.postMessage({ id: "", action: "set_feel_stage_hover", hovering: Boolean(hovering) });
        }
      },
      async previewRole(roleId, durationSec = 2.4) {
        this.detect();
        if (this.mode === "tauri") return await window.__TAURI__.core.invoke("preview_cursor_role", { roleId, durationSec });
        if (this.mode === "macos-wk") return await this.callMacWK("preview_cursor_role", { roleId, durationSec });
        return { ok: false, webOnly: true };
      },
    };

    window.__onPixCapeNativeReply = (id, payload) => {
      const fn = Bridge.callbacks[id];
      if (fn) { delete Bridge.callbacks[id]; fn(payload); }
    };
    window.__onPixCapeMenuChanged = (st) => syncRuntimeUI(st);

    const preloaded = {};
    function preloadMascot(m) {
      preloaded[m.id] = {};
      for (const s of states) {
        preloaded[m.id][s.id] = DATA.frames2x[m.id][s.id].map(src => {
          const im = new Image();
          im.src = src;
          return im;
        });
      }
    }
    mascots.forEach(preloadMascot);

    const app = {
      packKey: "all",
      seriesKey: "all",
      mascotId: "clawd",
      hoveredCardId: null,
      appliedTheme: null,
      nativeMode: false,
      platform: "web",
      appVersion: "0.2.0",
      pendingAppUpdateUrl: "",
      pendingAppVersion: "",
      pendingOtaCount: 0,
      checkingUpdate: false,
      liveFxEnabled: true,
      osTab: "macos",
      dark: true,
      inspectedRole: "default",
      lockedRole: null,
      hoverRole: "default",
      clicking: false,
      clickAt: 0,
      grabbingPad: false,
      sleeping: false,
      lastMoveAt: performance.now(),
      ptSize: 40,
      tilt: true,
      reticle: false,
      slowMo: false,
      sound: true,
      playing: true,
      manualFrame: 0,
      loupeBgIdx: 0,
      inStage: false,
      mx: 120,
      my: 60,
      vx: 0,
      tiltDeg: 0,
      particles: [],
      combo: 0,
      lastComboAt: 0,
      customImg: null,
      customDataUrl: null,
      customHx: 2,
      customHy: 2,
      customOutline: true,
    };

    let toastTimer = null;
    function toast(msg) {
      const bar = document.getElementById("toastBar");
      bar.textContent = msg;
      bar.classList.add("visible");
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => bar.classList.remove("visible"), 2600);
    }

    let audioCtx = null;
    function playTick(kind) {
      if (!app.sound) return;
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
          const idx = Math.max(0, mascots.findIndex(m => m.id === app.mascotId));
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

    // Popover & Modal Dismissal (Outside click / Esc / Blur)
    const prefsPopover = document.getElementById("prefsPopover");
    const prefsTriggerBtn = document.getElementById("prefsTriggerBtn");
    const installSheet = document.getElementById("installSheet");
    const workshopSheet = document.getElementById("workshopSheet");

    function closePopovers() {
      prefsPopover.classList.remove("open");
      prefsTriggerBtn.setAttribute("aria-expanded", "false");
    }
    function closeSheets() {
      installSheet.classList.remove("open");
      workshopSheet.classList.remove("open");
    }

    prefsTriggerBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      const willOpen = !prefsPopover.classList.contains("open");
      closePopovers();
      if (willOpen) {
        prefsPopover.classList.add("open");
        prefsTriggerBtn.setAttribute("aria-expanded", "true");
      }
    });

    document.addEventListener("pointerdown", (e) => {
      if (prefsPopover.classList.contains("open") && !prefsPopover.contains(e.target) && !prefsTriggerBtn.contains(e.target)) closePopovers();
    });

    [installSheet, workshopSheet].forEach(sh => {
      sh.addEventListener("pointerdown", (e) => { if (e.target === sh) sh.classList.remove("open"); });
    });
    document.querySelectorAll("[data-close-sheet]").forEach(btn => {
      btn.addEventListener("click", () => document.getElementById(btn.getAttribute("data-close-sheet")).classList.remove("open"));
    });
    window.addEventListener("blur", () => closePopovers());

    // Runtime Synchronization (Web vs Native Desktop App)
    function currentMascot() {
      return mascots.find(m => m.id === app.mascotId) || mascots[0];
    }

    function syncPrimaryActionButton() {
      const btn = document.getElementById("primaryActionBtn");
      if (app.nativeMode) {
        const isCurrent = app.appliedTheme === app.mascotId;
        btn.textContent = isCurrent ? `当前系统生效中 (${app.ptSize}pt) · 点击刷新` : `应用到当前系统 (${app.ptSize}pt)`;
      } else {
        btn.textContent = "获取 / 安装此主题";
      }
    }

    function syncRuntimeUI(st) {
      app.nativeMode = Boolean(st && st.nativeSupported);
      app.platform = (st && st.platform) || "web";
      if (st && st.version) app.appVersion = st.version;
      app.appliedTheme = (st && st.activeTheme) || null;
      if (st && typeof st.liveFxEnabled === "boolean") app.liveFxEnabled = st.liveFxEnabled;
      if (st && st.cursorSize) setPtSize(Math.round(st.cursorSize));

      const fxBtn = document.getElementById("nativeLiveFxBtn");
      const updBtn = document.getElementById("nativeUpdateBtn");
      const restoreBtn = document.getElementById("nativeRestoreTopBtn");
      const dlLink = document.getElementById("webDownloadClientLink");
      const directCustomBtn = document.getElementById("applyCustomDirectBtn");
      const hint = document.getElementById("galleryActionHint");

      if (app.nativeMode) {
        updBtn.style.display = "inline-flex";
        restoreBtn.style.display = "inline-flex";
        fxBtn.style.display = app.platform === "macos" ? "inline-flex" : "none";
        fxBtn.setAttribute("aria-pressed", String(app.liveFxEnabled));
        fxBtn.textContent = app.liveFxEnabled ? "全局特效: 开" : "全局特效: 关";
        dlLink.style.display = "none";
        directCustomBtn.style.display = "inline-flex";
        hint.textContent = "单击检视全套 16 态，双击卡片直接全局换肤";
      } else {
        fxBtn.style.display = "none";
        updBtn.style.display = "none";
        restoreBtn.style.display = "none";
        dlLink.style.display = "inline-flex";
        directCustomBtn.style.display = "none";
        hint.textContent = "悬停卡片预览动态，点击检视全套 16 态逐帧图鉴";
      }
      syncPrimaryActionButton();
      renderCollectibleGrid();
    }

    function scopedMascots() {
      return mascots;
    }

    function filterByTabKey(list, key) {
      if (key === "all") return list;
      if (key === "trendy_ip") return list.filter(m => m.pack === "trendy_ip");
      if (key === "custom_local") return list.filter(m => m.pack === "custom_local");
      if (key === "ai_mascot") return list.filter(m => (m.pack || "ai_icons") === "ai_icons" && m.series === "mascot");
      if (key === "ai_symbol") return list.filter(m => (m.pack || "ai_icons") === "ai_icons" && m.series === "symbol");
      return list.filter(m => m.series === key);
    }

    const SERIES_TITLES = {
      all: "全部主题",
      trendy_ip: "热门 IP",
      ai_mascot: "AI 形象",
      ai_symbol: "品牌图标",
      custom_local: "自定义主题",
    };

    function syncGalleryHeading() {
      const list = filterByTabKey(scopedMascots(), app.seriesKey);
      const title = SERIES_TITLES[app.seriesKey] || "全部主题";
      document.getElementById("gallerySectionTitle").textContent = `${title} (${list.length})`;
    }

    function renderSeriesTabs() {
      const bar = document.getElementById("seriesTabsBar");
      bar.innerHTML = "";
      const list = scopedMascots();
      const defs = [
        { key: "all", label: "全部" },
        { key: "trendy_ip", label: "热门 IP" },
        { key: "ai_mascot", label: "AI 形象" },
        { key: "ai_symbol", label: "品牌图标" },
      ];
      if (list.some(m => m.pack === "custom_local")) {
        defs.push({ key: "custom_local", label: "自定义" });
      }
      if (!defs.some(d => d.key === app.seriesKey)) app.seriesKey = "all";

      defs.forEach(d => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "series-tab";
        btn.role = "tab";
        btn.setAttribute("data-series", d.key);
        btn.setAttribute("aria-selected", String(app.seriesKey === d.key));
        btn.textContent = d.label;
        btn.addEventListener("click", () => {
          app.seriesKey = d.key;
          renderSeriesTabs();
          renderCollectibleGrid();
        });
        bar.appendChild(btn);
      });
      syncGalleryHeading();
    }

    function renderCollectibleGrid() {
      const grid = document.getElementById("collectibleGrid");
      grid.innerHTML = "";
      const list = filterByTabKey(scopedMascots(), app.seriesKey);
      list.forEach(m => {
        const card = document.createElement("button");
        card.type = "button";
        card.role = "option";
        card.className = "specimen-card";
        card.setAttribute("data-card-id", m.id);
        card.setAttribute("aria-selected", String(m.id === app.mascotId));
        const isLive = app.appliedTheme === m.id;
        const imgCls = m.renderStyle === "sticker" ? "" : "pixelated";
        const chips = (m.palette || []).slice(0, 3).map(c => `<span class="p-chip" style="background:${c};"></span>`).join("");
        const cleanProd = (m.product || "").replace(/\s*\([^)]*\)\s*$/, "");
        const subText = (!cleanProd || cleanProd === m.cn_name)
          ? `${m.cn_name} · ${m.kind}`
          : `${m.cn_name} · ${cleanProd}`;

        card.innerHTML = `
          <div class="card-top-row">
            <div class="pixel-pedestal">
              <img data-card-sprite="${m.id}" src="${DATA.frames2x[m.id].default[0]}" width="42" height="42" class="${imgCls}" alt="" />
            </div>
            ${isLive ? '<span class="card-active-pill">生效中</span>' : `<div class="palette-chips">${chips}</div>`}
          </div>
          <div class="card-meta">
            <span class="card-name">${m.name}</span>
            <span class="card-subline">${subText}</span>
          </div>
        `;
        card.addEventListener("pointerenter", () => { app.hoveredCardId = m.id; });
        card.addEventListener("pointerleave", () => {
          if (app.hoveredCardId === m.id) app.hoveredCardId = null;
          const imgEl = card.querySelector("[data-card-sprite]");
          if (imgEl && m.id !== app.mascotId) imgEl.src = DATA.frames2x[m.id].default[0];
        });
        card.addEventListener("click", () => selectMascot(m.id));
        card.addEventListener("dblclick", () => {
          selectMascot(m.id);
          if (app.nativeMode) triggerNativeApply();
          else openInstallSheet();
        });
        grid.appendChild(card);
      });
    }

    function renderStateMatrix() {
      const box = document.getElementById("stateMatrix");
      box.innerHTML = "";
      const imgCls = currentMascot().renderStyle === "sticker" ? "" : "pixelated";
      states.forEach(s => {
        const cell = document.createElement("button");
        cell.type = "button";
        cell.role = "option";
        cell.className = "matrix-cell" + (s.id === app.inspectedRole ? " selected" : "");
        cell.setAttribute("data-matrix-role", s.id);
        cell.innerHTML = `
          <img data-matrix-img="${s.id}" src="${DATA.frames2x[app.mascotId][s.id][0]}" width="28" height="28" class="${imgCls}" alt="" />
          <span class="matrix-cell-text">
            <span class="m-state-cn">${s.name}</span>
            <span class="m-state-id">${s.css}</span>
          </span>
        `;
        cell.addEventListener("click", () => {
          app.inspectedRole = s.id;
          if (app.lockedRole) app.lockedRole = s.id;
          syncHeroMeta();
          renderStateMatrix();
        });
        box.appendChild(cell);
      });
    }

    function renderFilmstrip() {
      const strip = document.getElementById("filmstrip");
      strip.innerHTML = "";
      const imgCls = currentMascot().renderStyle === "sticker" ? "" : "pixelated";
      const frames = DATA.frames2x[app.mascotId][app.inspectedRole];
      for (let i = 0; i < 4; i++) {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "film-cell" + (!app.playing && app.manualFrame === i ? " active" : "");
        b.innerHTML = `<img src="${frames[i]}" width="14" height="14" class="${imgCls}" alt="" /><span>F${i + 1}</span>`;
        b.addEventListener("click", () => {
          app.playing = false;
          app.manualFrame = i;
          const pt = document.getElementById("playToggleBtn");
          pt.setAttribute("aria-pressed", "false");
          pt.textContent = "已暂停 (单帧)";
          renderFilmstrip();
        });
        strip.appendChild(b);
      }
    }

    function renderMiniSwatches(m) {
      const bar = document.getElementById("miniSwatchBar");
      bar.innerHTML = "";
      const cols = [...(m.palette || []), "#181C26"].slice(0, 4);
      cols.forEach(hex => {
        const b = document.createElement("button");
        b.type = "button";
        b.style.background = hex;
        b.style.border = "none";
        b.style.padding = "0";
        b.setAttribute("aria-label", `取色 ${hex}`);
        b.setAttribute("data-cursor", "crosshair");
        b.addEventListener("click", () => {
          navigator.clipboard && navigator.clipboard.writeText(hex.toUpperCase()).catch(() => {});
          toast(`已吸取色值 ${hex.toUpperCase()}`);
        });
        bar.appendChild(b);
      });
    }

    function syncHeroMeta() {
      const m = currentMascot();
      const s = stateMap[app.inspectedRole] || stateMap.default;
      const hs = app.mascotId.startsWith("custom_") ? [app.customHx, app.customHy] : s.hotspot;
      document.getElementById("heroName").textContent = m.name;
      document.getElementById("heroCn").textContent = `${m.cn_name} · ${s.name}`;
      document.getElementById("heroProduct").textContent = m.product;
      document.getElementById("heroRoleBadge").textContent = `${s.css} · HS(${hs[0]},${hs[1]})`;
      document.getElementById("heroFpsBadge").textContent = `${s.fps} FPS`;
      document.getElementById("heroDesc").textContent = m.tagline;
      syncPrimaryActionButton();
      renderFilmstrip();
    }

    function selectMascot(id) {
      app.mascotId = id;
      const m = currentMascot();
      const accent = app.dark ? m.accent : (m.ui_light_accent || m.accent);
      document.documentElement.style.setProperty("--accent", accent);
      document.documentElement.style.setProperty("--accent-soft", accent + "24");

      renderCollectibleGrid();
      syncHeroMeta();
      renderStateMatrix();
      renderMiniSwatches(m);
      syncInstallSheet();
    }

    function setPtSize(pt) {
      if (![32, 40, 48].includes(pt)) pt = 40;
      app.ptSize = pt;
      document.querySelectorAll(".size-opt[data-pt]").forEach(b => {
        b.setAttribute("aria-checked", String(Number(b.getAttribute("data-pt")) === pt));
      });
      cursorSprite.width = pt;
      cursorSprite.height = pt;
      syncPrimaryActionButton();
      syncInstallSheet();
    }

    document.querySelectorAll(".size-opt[data-pt]").forEach(btn => {
      btn.addEventListener("click", () => setPtSize(Number(btn.getAttribute("data-pt"))));
    });

    // Primary Action Button (Native OS Apply vs Web Install Sheet)
    async function triggerNativeApply() {
      const res = await Bridge.applyTheme(app.mascotId, app.ptSize);
      if (res && res.ok) {
        app.appliedTheme = app.mascotId;
        syncRuntimeUI({
          nativeSupported: true,
          platform: app.platform,
          activeTheme: app.mascotId,
          cursorSize: app.ptSize,
          liveFxEnabled: typeof res.liveFxEnabled === "boolean" ? res.liveFxEnabled : app.liveFxEnabled,
        });
      }
      if (res && res.message) toast(res.message);
    }

    document.getElementById("primaryActionBtn").addEventListener("click", () => {
      if (app.nativeMode) triggerNativeApply();
      else openInstallSheet();
    });

    document.getElementById("nativeLiveFxBtn").addEventListener("click", async () => {
      const next = !app.liveFxEnabled;
      const res = await Bridge.setLiveFx(next);
      if (res && res.ok) {
        app.liveFxEnabled = next;
        syncRuntimeUI({
          nativeSupported: true,
          platform: app.platform,
          activeTheme: app.appliedTheme,
          cursorSize: app.ptSize,
          liveFxEnabled: app.liveFxEnabled,
        });
      }
      if (res && res.message) toast(res.message);
    });

    document.getElementById("nativeRestoreTopBtn").addEventListener("click", async () => {
      const res = await Bridge.restoreDefaults();
      if (res && res.ok) {
        app.appliedTheme = null;
        syncRuntimeUI({
          nativeSupported: true,
          platform: app.platform,
          activeTheme: null,
          cursorSize: app.ptSize,
          liveFxEnabled: app.liveFxEnabled,
        });
      }
      if (res && res.message) toast(res.message);
    });

    // Stage Mode Toggle: Simulated Preview Trackpad vs Real Hardware OS Cursor Self-Test
    const stageModeSimBtn = document.getElementById("stageModeSimBtn");
    const stageModeRealBtn = document.getElementById("stageModeRealBtn");
    const realOsStage = document.getElementById("realOsStage");

    function setStageMode(realMode) {
      if (realMode && app.inStage) {
        app.inStage = false;
        feelStage.classList.remove("custom-cursor-active");
        cursorActor.style.display = "none";
        Bridge.setFeelStageHover(false);
      }
      stageModeSimBtn.setAttribute("aria-pressed", String(!realMode));
      stageModeRealBtn.setAttribute("aria-pressed", String(realMode));
      document.getElementById("feelStage").style.display = realMode ? "none" : "flex";
      realOsStage.style.display = realMode ? "flex" : "none";
      document.getElementById("liveFeelReadout").textContent = realMode
        ? "真机系统光标自检 · 无网页遮罩"
        : "常规指向 · default";
      if (!realMode) setTimeout(resizeTrail, 20);
    }
    stageModeSimBtn.addEventListener("click", () => setStageMode(false));
    stageModeRealBtn.addEventListener("click", () => setStageMode(true));

    document.querySelectorAll("[data-os-preview]").forEach(btn => {
      btn.addEventListener("click", async () => {
        const roleId = btn.getAttribute("data-os-preview");
        app.inspectedRole = roleId;
        syncHeroMeta();
        renderStateMatrix();
        if (app.nativeMode && app.platform === "macos") {
          const res = await Bridge.previewRole(roleId, 2.4);
          if (res && res.message) toast(res.message);
        } else {
          toast(`已在上方显微镜切至「${roleId}」逐帧视图；在 macOS 桌面客户端点击可直接在真机光标预览 2.4 秒`);
        }
      });
    });

    // Controls & Preferences
    document.getElementById("themeModeBtn").addEventListener("click", () => {
      app.dark = !app.dark;
      document.documentElement.classList.toggle("dark", app.dark);
      selectMascot(app.mascotId);
    });

    document.getElementById("surfaceCycleBtn").addEventListener("click", (e) => {
      app.loupeBgIdx = (app.loupeBgIdx + 1) % 3;
      const box = document.getElementById("loupeFrame");
      box.classList.remove("bg-checker", "bg-dark", "bg-light");
      const modes = [["bg-checker", "棋盘底"], ["bg-dark", "纯黑底"], ["bg-light", "纯白底"]];
      box.classList.add(modes[app.loupeBgIdx][0]);
      e.currentTarget.textContent = modes[app.loupeBgIdx][1];
    });

    document.getElementById("playToggleBtn").addEventListener("click", (e) => {
      app.playing = !app.playing;
      e.currentTarget.setAttribute("aria-pressed", String(app.playing));
      e.currentTarget.textContent = app.playing ? "全部动态播放中" : "已暂停 (单帧)";
      renderFilmstrip();
    });

    document.getElementById("lockRoleBtn").addEventListener("click", (e) => {
      app.lockedRole = app.lockedRole ? null : app.inspectedRole;
      const locked = Boolean(app.lockedRole);
      e.currentTarget.setAttribute("aria-pressed", String(locked));
      e.currentTarget.textContent = locked ? `已锁定: ${app.lockedRole}` : "锁定试玩态";
    });

    document.getElementById("tiltBtn").addEventListener("click", (e) => {
      app.tilt = !app.tilt;
      e.currentTarget.setAttribute("aria-pressed", String(app.tilt));
      e.currentTarget.textContent = app.tilt ? "已开启" : "已关闭";
    });
    document.getElementById("reticleBtn").addEventListener("click", (e) => {
      app.reticle = !app.reticle;
      e.currentTarget.setAttribute("aria-pressed", String(app.reticle));
      e.currentTarget.textContent = app.reticle ? "显示中" : "已隐藏";
      hotspotCross.style.display = app.reticle ? "block" : "none";
    });
    document.getElementById("slowMoBtn").addEventListener("click", (e) => {
      app.slowMo = !app.slowMo;
      e.currentTarget.setAttribute("aria-pressed", String(app.slowMo));
      e.currentTarget.textContent = app.slowMo ? "0.35× 慢镜" : "正常速度";
    });
    document.getElementById("soundBtn").addEventListener("click", (e) => {
      app.sound = !app.sound;
      e.currentTarget.setAttribute("aria-pressed", String(app.sound));
      e.currentTarget.textContent = app.sound ? "已开启" : "静音";
    });
    document.getElementById("exportPngBtn").addEventListener("click", () => {
      closePopovers();
      const c = document.createElement("canvas");
      c.width = 64 * 4;
      c.height = 64 * states.length;
      const ctx = c.getContext("2d");
      ctx.imageSmoothingEnabled = false;
      states.forEach((s, r) => {
        preloaded[app.mascotId][s.id].forEach((im, col) => ctx.drawImage(im, col * 64, r * 64, 64, 64));
      });
      const a = document.createElement("a");
      a.download = `PixCape-${app.mascotId}-64x64.png`;
      a.href = c.toDataURL("image/png");
      a.click();
    });

    // Install Sheet
    function syncInstallSheet() {
      const id = app.mascotId;
      const m = currentMascot();
      document.getElementById("installSheetTitle").textContent = `安装「${m.name} · ${m.cn_name}」`;
      const guides = {
        macos: {
          text: "macOS 推荐下载通用安装包 PixCape_universal.dmg 打开桌面客户端一键全局切换（首次从浏览器下载若提示已损坏，终端执行一次 xattr -cr /Applications/PixCape.app 即可）：",
          cmd: `./PixCape.app/Contents/MacOS/pixcape-cli apply ${id} ${app.ptSize}`,
        },
        windows: {
          text: "Windows 10/11 可直接下载安装包，或执行仓库内置 PowerShell 脚本即时热刷新：",
          cmd: `powershell -ExecutionPolicy Bypass -File .\\scripts\\install-windows.ps1 -Mascot ${id}`,
        },
        linux: {
          text: "Linux (GNOME / KDE / Hyprland) 内置 32px 与 64px 双尺寸原生 Xcursor 动态主题：",
          cmd: `./scripts/install-linux.sh ${id}`,
        },
        web: {
          text: "在任意网页引入 dist/web/pixcape.css 并设置 data-pixcape 属性：",
          cmd: `<link rel="stylesheet" href="pixcape.css" /><body data-pixcape="${id}">`,
        },
      };
      const g = guides[app.osTab];
      document.getElementById("osGuideText").textContent = g.text;
      document.getElementById("installCmdCode").textContent = g.cmd;
      document.querySelectorAll("#osTabs [data-os]").forEach(b => {
        const on = b.getAttribute("data-os") === app.osTab;
        b.setAttribute("aria-selected", String(on));
        b.style.borderColor = on ? "var(--accent)" : "var(--border)";
        b.style.background = on ? "var(--accent-soft)" : "var(--bg-surface)";
      });
    }

    function openInstallSheet() {
      closePopovers();
      workshopSheet.classList.remove("open");
      syncInstallSheet();
      installSheet.classList.add("open");
    }

    document.querySelectorAll("#osTabs [data-os]").forEach(b => {
      b.addEventListener("click", () => { app.osTab = b.getAttribute("data-os"); syncInstallSheet(); });
    });
    document.getElementById("copyCmdBtn").addEventListener("click", () => {
      navigator.clipboard && navigator.clipboard.writeText(document.getElementById("installCmdCode").textContent);
      toast("已复制安装命令");
    });

    // Custom PNG Pixel Workshop
    const calibCanvas = document.getElementById("calibCanvas");
    const calibCtx = calibCanvas.getContext("2d");

    function renderCalibrator() {
      const work = document.createElement("canvas");
      work.width = 32;
      work.height = 32;
      const wctx = work.getContext("2d");
      wctx.clearRect(0, 0, 32, 32);

      if (app.customImg) {
        const pad = app.customOutline ? 2 : 0;
        wctx.drawImage(app.customImg, pad, pad, 32 - pad * 2, 32 - pad * 2);
      } else {
        wctx.fillStyle = "#f97316";
        wctx.fillRect(3, 3, 6, 6);
        wctx.fillStyle = "#6366f1";
        wctx.fillRect(10, 10, 14, 14);
        wctx.fillStyle = "#ffffff";
        wctx.fillRect(13, 14, 2, 3);
        wctx.fillRect(19, 14, 2, 3);
      }

      if (app.customOutline) {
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
      app.customDataUrl = out64.toDataURL("image/png");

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

      const hx = app.customHx * 5 + 2.5;
      const hy = app.customHy * 5 + 2.5;
      calibCtx.strokeStyle = "#ef4444";
      calibCtx.lineWidth = 2;
      calibCtx.beginPath();
      calibCtx.moveTo(hx - 8, hy); calibCtx.lineTo(hx + 8, hy);
      calibCtx.moveTo(hx, hy - 8); calibCtx.lineTo(hx, hy + 8);
      calibCtx.stroke();

      document.getElementById("calibReadout").textContent = `Hotspot: (${app.customHx}, ${app.customHy}) px`;
    }

    function openWorkshop() {
      closePopovers();
      installSheet.classList.remove("open");
      renderCalibrator();
      workshopSheet.classList.add("open");
    }

    document.getElementById("openWorkshopTopBtn").addEventListener("click", openWorkshop);
    document.getElementById("calibPad").addEventListener("pointerdown", (e) => {
      const r = calibCanvas.getBoundingClientRect();
      app.customHx = Math.max(0, Math.min(31, Math.floor((e.clientX - r.left) / 5)));
      app.customHy = Math.max(0, Math.min(31, Math.floor((e.clientY - r.top) / 5)));
      renderCalibrator();
    });
    document.getElementById("outlineToggleBtn").addEventListener("click", (e) => {
      app.customOutline = !app.customOutline;
      e.currentTarget.setAttribute("aria-pressed", String(app.customOutline));
      e.currentTarget.textContent = app.customOutline ? "已开启" : "已关闭";
      renderCalibrator();
    });
    document.getElementById("customFileInput").addEventListener("change", (e) => {
      const f = e.target.files && e.target.files[0];
      if (!f) return;
      const reader = new FileReader();
      reader.onload = () => {
        const im = new Image();
        im.onload = () => { app.customImg = im; renderCalibrator(); };
        im.src = reader.result;
      };
      reader.readAsDataURL(f);
    });

    function saveCustomTheme() {
      if (!app.customDataUrl) renderCalibrator();
      const raw = (document.getElementById("customNameInput").value || "MyCape").trim();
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
          cn_name: "自定义主题",
          product: "PixCape Workshop",
          accent: "#6366F1",
          ui_light_accent: "#4F46E5",
          palette: ["#6366F1", "#F97316", "#0EA5E9", "#10B981"],
          tagline: `由像素工坊自定义生成，点击靶心 (${app.customHx}, ${app.customHy})。`,
        };
        mascots.unshift(item);
      }
      DATA.frames2x[cid] = {};
      states.forEach(s => {
        DATA.frames2x[cid][s.id] = [app.customDataUrl, app.customDataUrl, app.customDataUrl, app.customDataUrl];
      });
      preloadMascot(item);
      app.seriesKey = "custom_local";
      renderSeriesTabs();
      selectMascot(cid);
      return raw;
    }

    document.getElementById("saveCustomBtn").addEventListener("click", () => {
      const name = saveCustomTheme();
      workshopSheet.classList.remove("open");
      toast(`已将「${name}」加入陈列馆`);
    });
    document.getElementById("applyCustomDirectBtn").addEventListener("click", async () => {
      const name = saveCustomTheme();
      const res = await Bridge.applyCustom(name, app.customDataUrl, app.customHx, app.customHy, app.ptSize);
      workshopSheet.classList.remove("open");
      if (res && res.message) toast(res.message);
    });

    // Feel Test Stage Interactive Widgets
    const feelStage = document.getElementById("feelStage");
    const cursorActor = document.getElementById("cursorActor");
    const cursorSprite = document.getElementById("cursorSprite");
    const hotspotCross = document.getElementById("hotspotCross");
    const trailCanvas = document.getElementById("trailCanvas");
    const trailCtx = trailCanvas.getContext("2d");
    const loupeCanvas = document.getElementById("loupeCanvas");
    const loupeCtx = loupeCanvas.getContext("2d");

    function resizeTrail() {
      const r = feelStage.getBoundingClientRect();
      trailCanvas.width = Math.max(1, Math.floor(r.width));
      trailCanvas.height = Math.max(1, Math.floor(r.height));
    }
    window.addEventListener("resize", resizeTrail);
    setTimeout(resizeTrail, 40);

    function spawnParticles(x, y, n) {
      const pal = currentMascot().palette || ["#EA6A47", "#FACC15"];
      for (let i = 0; i < n; i++) {
        const a = (Math.PI * 2 * i) / n + Math.random() * 0.4;
        const sp = 1.3 + Math.random() * 2.4;
        app.particles.push({
          x, y,
          vx: Math.cos(a) * sp,
          vy: Math.sin(a) * sp - 0.4,
          life: 1,
          color: pal[i % pal.length],
          sz: Math.random() > 0.4 ? 4 : 3,
        });
      }
    }

    function detectFeelRole(target) {
      const el = target && target.closest ? target.closest("[data-cursor]") : null;
      if (!el) return "default";
      const r = el.getAttribute("data-cursor");
      return stateMap[r] ? r : "default";
    }

    function exitFeelStage() {
      if (!app.inStage && !feelStage.classList.contains("custom-cursor-active")) return;
      app.inStage = false;
      app.grabbingPad = false;
      feelStage.classList.remove("custom-cursor-active");
      cursorActor.style.display = "none";
      Bridge.setFeelStageHover(false);
    }

    feelStage.addEventListener("pointerenter", (e) => {
      if (e.pointerType === "touch") return;
      app.inStage = true;
      feelStage.classList.add("custom-cursor-active");
      cursorActor.style.display = "block";
      Bridge.setFeelStageHover(true);
      resizeTrail();
    });
    feelStage.addEventListener("pointerleave", exitFeelStage);
    window.addEventListener("blur", exitFeelStage);
    document.addEventListener("visibilitychange", () => { if (document.hidden) exitFeelStage(); });
    feelStage.addEventListener("pointermove", (e) => {
      if (e.pointerType === "touch") return;
      if (!app.inStage) {
        app.inStage = true;
        feelStage.classList.add("custom-cursor-active");
        cursorActor.style.display = "block";
        Bridge.setFeelStageHover(true);
      }
      const r = feelStage.getBoundingClientRect();
      const nx = e.clientX - r.left;
      const ny = e.clientY - r.top;
      app.vx = nx - app.mx;
      app.mx = nx;
      app.my = ny;
      app.lastMoveAt = performance.now();
      app.sleeping = false;
      app.hoverRole = detectFeelRole(e.target);
    });
    feelStage.addEventListener("pointerdown", (e) => {
      app.lastMoveAt = performance.now();
      app.sleeping = false;
      const role = detectFeelRole(e.target);
      if (role === "grab") {
        app.grabbingPad = true;
        app.inspectedRole = "grabbing";
        syncHeroMeta();
        renderStateMatrix();
        playTick("click");
      } else if (role === "not_allowed") {
        playTick("error");
        toast("只读禁区：触发禁用阻断指针 (not-allowed)");
      } else {
        app.clicking = true;
        app.clickAt = performance.now();
        playTick("click");
        spawnParticles(app.mx, app.my, 5);
      }
    });
    window.addEventListener("pointerup", () => { app.grabbingPad = false; });

    document.getElementById("sparkTestBtn").addEventListener("click", (e) => {
      const now = performance.now();
      app.combo = (now - app.lastComboAt < 650) ? app.combo + 1 : 1;
      app.lastComboAt = now;
      const burst = app.combo >= 5;
      e.currentTarget.textContent = burst ? `星火迸发 (${app.combo}!)` : `连击脉冲 (${app.combo}/5)`;
      spawnParticles(app.mx, app.my, burst ? 16 : 6);
    });

    document.getElementById("sleepTestBtn").addEventListener("click", (e) => {
      e.stopPropagation();
      app.sleeping = true;
      app.lastMoveAt = performance.now() - 5000;
      app.inspectedRole = "sleep";
      syncHeroMeta();
      renderStateMatrix();
    });

    window.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        closePopovers();
        closeSheets();
        if (app.lockedRole) {
          app.lockedRole = null;
          const lb = document.getElementById("lockRoleBtn");
          lb.setAttribute("aria-pressed", "false");
          lb.textContent = "锁定试玩态";
        }
        return;
      }
      const tag = (e.target && e.target.tagName) || "";
      if (tag === "INPUT" || tag === "TEXTAREA") return;
      if (e.key === "[" || e.key === "]") {
        const idx = mascots.findIndex(m => m.id === app.mascotId);
        const next = (idx + (e.key === "]" ? 1 : -1) + mascots.length) % mascots.length;
        selectMascot(mascots[next].id);
      }
    });

    function resolveFeelRole(now) {
      if (app.lockedRole) return app.lockedRole;
      if (app.grabbingPad) return "grabbing";
      if (app.clicking && now - app.clickAt < 220) return "click";
      if (app.sleeping) return "sleep";
      return app.hoverRole || "default";
    }

    // 60fps Loupe, Live 16-State Matrix & Hover Animation Loop
    function drawLoupe(frameIdx) {
      const s = stateMap[app.inspectedRole] || stateMap.default;
      const img = preloaded[app.mascotId][s.id][frameIdx];
      loupeCtx.clearRect(0, 0, 140, 140);
      if (!img || !img.complete) return;
      const ox = 6, oy = 6, cell = 4; // 32 * 4 = 128px centered inside 140px
      const isSticker = currentMascot().renderStyle === "sticker";
      loupeCtx.imageSmoothingEnabled = isSticker;
      if (isSticker) loupeCtx.imageSmoothingQuality = "high";
      loupeCtx.drawImage(img, ox, oy, 128, 128);

      loupeCtx.strokeStyle = app.loupeBgIdx === 2 ? "rgba(15,23,42,0.08)" : "rgba(255,255,255,0.09)";
      loupeCtx.lineWidth = 1;
      loupeCtx.beginPath();
      for (let i = 0; i <= 32; i++) {
        const p = ox + i * cell + 0.5;
        loupeCtx.moveTo(p, oy); loupeCtx.lineTo(p, oy + 128);
        loupeCtx.moveTo(ox, oy + i * cell + 0.5); loupeCtx.lineTo(ox + 128, oy + i * cell + 0.5);
      }
      loupeCtx.stroke();

      const hs = app.mascotId.startsWith("custom_") ? [app.customHx, app.customHy] : s.hotspot;
      const hx = ox + hs[0] * cell + cell / 2;
      const hy = oy + hs[1] * cell + cell / 2;
      loupeCtx.strokeStyle = "#ef4444";
      loupeCtx.lineWidth = 1.8;
      loupeCtx.beginPath();
      loupeCtx.moveTo(hx - 7, hy); loupeCtx.lineTo(hx + 7, hy);
      loupeCtx.moveTo(hx, hy - 7); loupeCtx.lineTo(hx, hy + 7);
      loupeCtx.stroke();
    }

    let lastMatrixTick = 0;
    function tick(now) {
      if (app.clicking && now - app.clickAt >= 220) app.clicking = false;
      if (app.inStage && !app.sleeping && !app.grabbingPad && now - app.lastMoveAt > 3600) {
        app.sleeping = true;
      }

      const speed = app.slowMo ? 0.35 : 1;
      const feelSid = resolveFeelRole(now);
      const feelSpec = stateMap[feelSid] || stateMap.default;
      const feelFrame = Math.floor((now / 1000) * feelSpec.fps * speed) % 4;

      if (app.inStage) {
        const mult = app.ptSize / 32;
        const rawHs = app.mascotId.startsWith("custom_") ? [app.customHx, app.customHy] : feelSpec.hotspot;
        const hx = rawHs[0] * mult;
        const hy = rawHs[1] * mult;

        app.vx *= 0.85;
        const targetTilt = app.tilt ? Math.max(-14, Math.min(14, app.vx * 0.55)) : 0;
        app.tiltDeg += (targetTilt - app.tiltDeg) * 0.25;

        const url = DATA.frames2x[app.mascotId][feelSid][feelFrame];
        if (cursorSprite.getAttribute("src") !== url) cursorSprite.setAttribute("src", url);
        cursorSprite.style.transformOrigin = `${hx}px ${hy}px`;
        cursorSprite.style.transform = `rotate(${app.tiltDeg.toFixed(2)}deg)`;
        cursorActor.style.transform = `translate3d(${(app.mx - hx).toFixed(1)}px, ${(app.my - hy).toFixed(1)}px, 0)`;
        hotspotCross.style.left = `${hx}px`;
        hotspotCross.style.top = `${hy}px`;

        document.getElementById("liveFeelReadout").textContent = `${feelSpec.name} · ${feelSpec.css} · HS(${rawHs[0]},${rawHs[1]})`;
      }

      if (trailCanvas.width > 0) {
        trailCtx.clearRect(0, 0, trailCanvas.width, trailCanvas.height);
        for (let i = app.particles.length - 1; i >= 0; i--) {
          const p = app.particles[i];
          p.x += p.vx; p.y += p.vy; p.life -= 0.05;
          if (p.life <= 0) { app.particles.splice(i, 1); continue; }
          trailCtx.globalAlpha = Math.max(0, p.life);
          trailCtx.fillStyle = p.color;
          trailCtx.fillRect(Math.round(p.x), Math.round(p.y), p.sz, p.sz);
        }
        trailCtx.globalAlpha = 1;
      }

      const inspSpec = stateMap[app.inspectedRole] || stateMap.default;
      const inspFrame = app.playing ? Math.floor((now / 1000) * inspSpec.fps * speed) % 4 : app.manualFrame;
      drawLoupe(inspFrame);
      if (app.playing) {
        document.querySelectorAll("#filmstrip .film-cell").forEach((c, idx) => c.classList.toggle("active", idx === inspFrame));
      }

      // Throttled 12fps update for the 4x4 Live Specimen Matrix + Selected/Hovered Collectible Cards
      if (app.playing && now - lastMatrixTick > 80) {
        lastMatrixTick = now;
        document.querySelectorAll("[data-matrix-img]").forEach(imgEl => {
          const sid = imgEl.getAttribute("data-matrix-img");
          const sp = stateMap[sid];
          if (!sp) return;
          const fi = Math.floor((now / 1000) * sp.fps * speed) % 4;
          const targetSrc = DATA.frames2x[app.mascotId][sid][fi];
          if (imgEl.getAttribute("src") !== targetSrc) imgEl.setAttribute("src", targetSrc);
        });

        // Animate selected & hovered collectible cards gently
        [app.mascotId, app.hoveredCardId].forEach(cid => {
          if (!cid || !DATA.frames2x[cid]) return;
          const cardImg = document.querySelector(`[data-card-sprite="${cid}"]`);
          if (cardImg) {
            const role = cid === app.hoveredCardId ? "wait" : "default";
            const fi = Math.floor((now / 1000) * 5 * speed) % 4;
            const targetSrc = DATA.frames2x[cid][role][fi];
            if (cardImg.getAttribute("src") !== targetSrc) cardImg.setAttribute("src", targetSrc);
          }
        });
      }

      requestAnimationFrame(tick);
    }

    // Dual-Channel Auto-Update Hydration & Controls (OTA Theme Hot-Sync + Binary Self-Update)
    function applyOtaBundlePatch(patch) {
      if (!patch || !patch.hasPatch || !patch.manifest) return;
      const newFrames = patch.frames2x || {};
      if (Array.isArray(patch.manifest.packs)) {
        packs.length = 0;
        patch.manifest.packs.forEach(p => packs.push(p));
      }
      if (Array.isArray(patch.manifest.mascots)) {
        const customLocal = mascots.filter(m => m.pack === "custom_local");
        const nextMascots = [];
        patch.manifest.mascots.forEach(rm => {
          if (newFrames[rm.id]) {
            DATA.frames2x[rm.id] = newFrames[rm.id];
          }
          if (DATA.frames2x[rm.id]) {
            nextMascots.push(rm);
          }
        });
        mascots.length = 0;
        customLocal.forEach(cm => mascots.push(cm));
        nextMascots.forEach(nm => {
          mascots.push(nm);
          if (newFrames[nm.id] || !preloaded[nm.id]) preloadMascot(nm);
        });
      }
      renderSeriesTabs();
      selectMascot(mascots.some(m => m.id === app.mascotId) ? app.mascotId : mascots[0].id);
    }

    function syncUpdateButtonUI() {
      const btn = document.getElementById("nativeUpdateBtn");
      if (!btn) return;
      if (app.checkingUpdate) {
        btn.classList.remove("has-update");
        btn.textContent = "检查中...";
        return;
      }
      if (app.pendingAppUpdateUrl && app.pendingAppVersion) {
        btn.classList.add("has-update");
        btn.textContent = `升级 v${app.pendingAppVersion} 重启`;
      } else if (app.pendingOtaCount > 0) {
        btn.classList.add("has-update");
        btn.textContent = `热同步 ${app.pendingOtaCount} 款主题`;
      } else {
        btn.classList.remove("has-update");
        btn.textContent = "检查更新";
      }
    }

    async function runUpdateCheck(silent = false) {
      if (!app.nativeMode || app.checkingUpdate) return;
      app.checkingUpdate = true;
      syncUpdateButtonUI();
      try {
        const res = await Bridge.checkUpdates();
        app.checkingUpdate = false;
        if (!res || !res.ok) {
          syncUpdateButtonUI();
          if (!silent) toast((res && res.message) || "无法连接更新源，请检查网络");
          return;
        }
        app.pendingAppUpdateUrl = res.appUpdateAvailable ? (res.appDownloadUrl || "") : "";
        app.pendingAppVersion = res.appUpdateAvailable ? (res.latestVersion || "") : "";
        app.pendingOtaCount = res.otaUpdateAvailable ? Number(res.otaChangedCount || 0) : 0;
        syncUpdateButtonUI();

        // Automatically hot-sync new or redrawn cloud cursor themes without bothering the user to reinstall!
        if (app.pendingOtaCount > 0) {
          if (!silent) toast(`发现 ${app.pendingOtaCount} 款云端主题更新，正在免重装热同步...`);
          const syncRes = await Bridge.syncOtaThemes();
          if (syncRes && syncRes.ok) {
            if (syncRes.patch) applyOtaBundlePatch(syncRes.patch);
            app.pendingOtaCount = 0;
            syncUpdateButtonUI();
            if (syncRes.updatedCount > 0) toast(syncRes.message || `已云端热同步 ${syncRes.updatedCount} 款主题`);
          }
          return;
        }

        if (app.pendingAppUpdateUrl) {
          toast(`发现新版本 PixCape v${app.pendingAppVersion}，点击顶栏「升级 v${app.pendingAppVersion} 重启」即可自动完成升级`);
        } else if (!silent) {
          toast(`当前客户端 (v${app.appVersion}) 与全部 ${mascots.length} 款云端主题包均为最新`);
        }
      } catch (_) {
        app.checkingUpdate = false;
        syncUpdateButtonUI();
      }
    }

    window.__triggerPixCapeUpdateCheck = () => runUpdateCheck(false);

    document.getElementById("nativeUpdateBtn").addEventListener("click", async () => {
      if (app.checkingUpdate) return;
      if (app.pendingAppUpdateUrl && app.pendingAppVersion) {
        const btn = document.getElementById("nativeUpdateBtn");
        btn.textContent = "下载替换中...";
        toast(`正在后台下载 PixCape v${app.pendingAppVersion} 并自动替换重启...`);
        const res = await Bridge.installAppUpdate(app.pendingAppUpdateUrl);
        if (res && res.message) toast(res.message);
        if (!res || !res.ok) syncUpdateButtonUI();
        return;
      }
      await runUpdateCheck(false);
    });

    renderSeriesTabs();
    selectMascot("chiikawa");
    Bridge.getStatus().then(async (st) => {
      syncRuntimeUI(st);
      if (st && st.nativeSupported) {
        const otaPatch = await Bridge.getOtaPatch();
        if (otaPatch && otaPatch.hasPatch) applyOtaBundlePatch(otaPatch);
        setTimeout(() => runUpdateCheck(true), 1200);
      }
    });
    requestAnimationFrame(tick);
  })();
  </script>
</body>
</html>
"""


def main():
    data_js = build_cursor_pack_data_js()
    icon_img = Image.open(ROOT_DIR / "src-tauri" / "icons" / "32x32.png").convert("RGBA").resize((64, 64), Image.Resampling.NEAREST)
    icon_data_url = png_to_data_url(icon_img)
    final_html = (
        HTML_TEMPLATE
        .replace("__CURSOR_PACK_DATA__", data_js)
        .replace("__APP_ICON_DATA_URL__", icon_data_url)
    )
    (ROOT_DIR / "index.html").write_text(final_html, encoding="utf-8")
    ui_dist = ROOT_DIR / "ui-dist"
    ui_dist.mkdir(parents=True, exist_ok=True)
    (ui_dist / "index.html").write_text(final_html, encoding="utf-8")
    print("Built PixCape Pixel Collectible Gallery & Specimen Studio:", ROOT_DIR / "index.html", f"({len(final_html)//1024} KB)")


if __name__ == "__main__":
    main()
