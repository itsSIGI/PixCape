#!/usr/bin/env python3
"""
Bundles cursor_pack_data.js into the unified PixCape (披风指针) Desktop & Web Application UI:
- index.html (GitHub Pages Live Demo & Offline Studio)
- ui-dist/index.html (Tauri v2 Frontend Dist)
- PixCape-披风指针主题中心.html (Local Chinese alias)

Supports 3 Seamless Runtime Bridges:
1. Tauri v2 Cross-Platform Desktop (`window.__TAURI__.core.invoke`) — macOS / Windows / Linux
2. Native macOS AppKit + WKWebView Bundle (`window.webkit.messageHandlers.pixCape`)
3. Web Browser Preview & Installer Generator Mode (GitHub Pages / Static HTML)
"""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_JS = (ROOT_DIR / "cursor_pack_data.js").read_text(encoding="utf-8")

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>PixCape 披风指针 — 跨平台动态鼠标指针主题中心与自定义工坊</title>
  <style>
    :root {
      --bg-app: #0c0f15;
      --bg-panel: #131822;
      --bg-elevated: #19202e;
      --bg-stage: #0f131c;
      --bg-stage-grid: rgba(148, 163, 184, 0.07);
      --border: #252e40;
      --border-strong: #36435d;
      --text-primary: #f1f5f9;
      --text-secondary: #a3b1c6;
      --text-muted: #7c8ba1;
      --accent: #da7758;
      --accent-tint: rgba(218, 119, 88, 0.16);
      --focus-ring: #60a5fa;
      --danger: #f43f5e;
      --success: #10b981;
      --success-tint: rgba(16, 185, 129, 0.16);
      --checker-a: #161c28;
      --checker-b: #1e2636;
      color-scheme: dark;
    }

    html.light {
      --bg-app: #f3f5f9;
      --bg-panel: #ffffff;
      --bg-elevated: #f8fafc;
      --bg-stage: #fbfcfe;
      --bg-stage-grid: rgba(15, 23, 42, 0.06);
      --border: #dce2ec;
      --border-strong: #bcc7d8;
      --text-primary: #111827;
      --text-secondary: #475569;
      --text-muted: #64748b;
      --accent-tint: rgba(194, 89, 56, 0.12);
      --focus-ring: #2563eb;
      --danger: #e11d48;
      --success: #059669;
      --success-tint: rgba(5, 150, 105, 0.12);
      --checker-a: #eef2f7;
      --checker-b: #dfe6ef;
      color-scheme: light;
    }

    * { box-sizing: border-box; }
    ::selection { background: var(--accent); color: #ffffff; }
    ::-webkit-scrollbar { width: 7px; height: 7px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 4px; }

    body {
      margin: 0;
      padding: 0;
      background: var(--bg-app);
      color: var(--text-primary);
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
      font-size: 13px;
      line-height: 1.45;
      -webkit-font-smoothing: antialiased;
    }

    button, input, textarea {
      font: inherit;
      color: inherit;
      -webkit-appearance: none;
      appearance: none;
    }

    a { color: inherit; text-decoration: none; }

    button:focus-visible, a:focus-visible, input:focus-visible, textarea:focus-visible {
      outline: 2px solid var(--focus-ring);
      outline-offset: 2px;
    }

    .tabular {
      font-variant-numeric: tabular-nums;
      font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
    }

    .pixelated {
      image-rendering: pixelated;
      image-rendering: crisp-edges;
    }

    .app-shell {
      max-width: 1480px;
      margin: 0 auto;
      padding: 11px 16px 20px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    /* Desktop App Top Control Bar */
    .topbar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px 14px;
      padding: 9px 14px;
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 12px;
    }

    .brand-group {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
      min-width: 0;
    }

    .brand-title {
      margin: 0;
      font-size: 15.5px;
      font-weight: 650;
      letter-spacing: -0.02em;
      white-space: nowrap;
    }

    .engine-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 2px 9px;
      border-radius: 999px;
      font-size: 11.5px;
      font-weight: 500;
      border: 1px solid var(--border);
      background: var(--bg-elevated);
      color: var(--text-secondary);
    }
    .engine-pill.native-ready {
      border-color: var(--success);
      background: var(--success-tint);
      color: var(--text-primary);
    }

    .status-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--text-muted);
    }
    .engine-pill.native-ready .status-dot {
      background: var(--success);
    }

    .toolbar-controls {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px;
    }

    .btn {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      height: 28px;
      padding: 0 10px;
      border-radius: 7px;
      border: 1px solid var(--border);
      background: var(--bg-elevated);
      color: var(--text-primary);
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
      white-space: nowrap;
      user-select: none;
    }
    .btn:hover { border-color: var(--border-strong); }
    .btn[aria-pressed="true"], .btn.active {
      background: var(--accent-tint);
      border-color: var(--accent);
    }

    .btn-apply {
      background: var(--accent);
      color: #ffffff;
      border-color: var(--accent);
      font-weight: 600;
      padding: 0 12px;
    }
    .btn-apply:hover { opacity: 0.92; border-color: var(--accent); }

    .btn-restore {
      border-color: var(--border-strong);
      font-weight: 500;
    }

    /* Toast Notification Banner */
    .toast-bar {
      display: none;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      padding: 8px 14px;
      border-radius: 10px;
      background: var(--bg-panel);
      border: 1px solid var(--accent);
      font-size: 12.5px;
    }
    .toast-bar.visible { display: flex; }

    /* Custom Cursor Importer Workshop Drawer */
    .workshop-drawer {
      display: none;
      background: var(--bg-panel);
      border: 1px solid var(--border-strong);
      border-radius: 12px;
      padding: 12px 14px;
      gap: 14px;
      grid-template-columns: 180px minmax(0, 1fr);
      align-items: center;
    }
    .workshop-drawer.open { display: grid; }
    @media (max-width: 720px) {
      .workshop-drawer.open { grid-template-columns: 1fr; }
    }

    .calib-box {
      width: 168px;
      height: 168px;
      border-radius: 10px;
      border: 1px solid var(--border-strong);
      background: repeating-conic-gradient(var(--checker-a) 0% 25%, var(--checker-b) 0% 50%) 50% / 14px 14px;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: crosshair;
      margin: 0 auto;
    }

    /* 22-Theme Store Panel */
    .roster-panel {
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 9px 12px 11px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }

    .roster-header {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }

    .filter-pills {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 5px;
    }

    .mascot-grid {
      display: grid;
      grid-template-columns: repeat(11, minmax(0, 1fr));
      gap: 5px;
    }

    @media (max-width: 1400px) {
      .mascot-grid { grid-template-columns: repeat(6, minmax(0, 1fr)); }
    }
    @media (max-width: 820px) {
      .mascot-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    }
    @media (max-width: 520px) {
      .mascot-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }

    .mascot-tab {
      position: relative;
      display: flex;
      align-items: center;
      gap: 7px;
      padding: 6px 7px;
      background: var(--bg-elevated);
      border: 1px solid var(--border);
      border-radius: 9px;
      cursor: pointer;
      text-align: left;
      min-width: 0;
    }
    .mascot-tab:hover { border-color: var(--border-strong); }
    .mascot-tab[aria-selected="true"] {
      background: var(--accent-tint);
      border-color: var(--accent);
    }

    .applied-tag {
      position: absolute;
      top: 3px;
      right: 4px;
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: var(--success);
    }

    .mascot-thumb {
      width: 32px;
      height: 32px;
      border-radius: 7px;
      background: repeating-conic-gradient(var(--checker-a) 0% 25%, var(--checker-b) 0% 50%) 50% / 8px 8px;
      border: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }

    .mascot-meta { min-width: 0; flex: 1; }
    .mascot-name {
      font-weight: 600;
      font-size: 11.5px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      display: block;
    }
    .mascot-origin {
      font-size: 10.5px;
      color: var(--text-secondary);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      display: block;
    }

    /* Workspace Split */
    .workspace {
      display: grid;
      grid-template-columns: minmax(0, 1.38fr) minmax(360px, 1fr);
      gap: 10px;
      align-items: start;
    }
    @media (max-width: 1040px) {
      .workspace { grid-template-columns: 1fr; }
    }

    .panel {
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      overflow: hidden;
    }

    .panel-header {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 9px 14px;
      border-bottom: 1px solid var(--border);
    }
    .panel-title { margin: 0; font-size: 13.5px; font-weight: 600; }

    .status-readout {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 12px;
      color: var(--text-secondary);
    }

    .live-badge {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 2px 8px;
      border-radius: 999px;
      background: var(--bg-elevated);
      border: 1px solid var(--border);
      color: var(--text-primary);
      font-weight: 500;
    }

    .dot { width: 7px; height: 7px; border-radius: 50%; background: var(--accent); }

    .sandbox-stage {
      position: relative;
      min-height: 510px;
      padding: 14px;
      background-color: var(--bg-stage);
      background-image:
        linear-gradient(to right, var(--bg-stage-grid) 1px, transparent 1px),
        linear-gradient(to bottom, var(--bg-stage-grid) 1px, transparent 1px);
      background-size: 24px 24px;
      overflow: hidden;
      user-select: none;
    }
    .sandbox-stage.custom-cursor-active,
    .sandbox-stage.custom-cursor-active * {
      cursor: none !important;
    }

    .sandbox-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;
    }
    @media (max-width: 680px) {
      .sandbox-grid { grid-template-columns: 1fr; }
    }

    .zone-card {
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
      display: flex;
      flex-direction: column;
      gap: 7px;
    }
    .zone-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
    .zone-name { font-weight: 600; font-size: 12.5px; }
    .zone-role {
      font-size: 11px;
      color: var(--text-secondary);
      padding: 1px 6px;
      border-radius: 4px;
      background: var(--bg-elevated);
      border: 1px solid var(--border);
    }

    .action-row { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; }
    .demo-link-btn {
      padding: 5px 11px;
      border-radius: 7px;
      border: 1px solid var(--border-strong);
      background: var(--bg-elevated);
      font-weight: 500;
      font-size: 12px;
    }
    .demo-link-btn:hover { background: var(--accent-tint); border-color: var(--accent); }

    .demo-text-input {
      width: 100%;
      height: 52px;
      padding: 6px 9px;
      border-radius: 7px;
      border: 1px solid var(--border);
      background: var(--bg-elevated);
      color: var(--text-primary);
      font-size: 12px;
      resize: none;
      user-select: text;
    }

    .drag-arena {
      position: relative;
      height: 82px;
      border-radius: 8px;
      border: 1px dashed var(--border-strong);
      background: var(--bg-elevated);
      overflow: hidden;
    }
    .draggable-chip {
      position: absolute;
      left: 16px;
      top: 19px;
      padding: 7px 11px;
      border-radius: 8px;
      background: var(--bg-panel);
      border: 1px solid var(--border-strong);
      display: inline-flex;
      align-items: center;
      gap: 7px;
      font-size: 12px;
      font-weight: 500;
      touch-action: none;
    }

    .resize-arena {
      height: 94px;
      display: flex;
      align-items: flex-start;
      justify-content: flex-start;
      padding: 4px;
      background: var(--bg-elevated);
      border-radius: 8px;
      border: 1px solid var(--border);
      overflow: hidden;
    }
    .resizable-pane {
      position: relative;
      width: 172px;
      height: 68px;
      min-width: 110px;
      max-width: 100%;
      min-height: 48px;
      max-height: 84px;
      background: var(--bg-panel);
      border: 1px solid var(--border-strong);
      border-radius: 7px;
      padding: 7px 10px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      font-size: 11.5px;
      color: var(--text-secondary);
      touch-action: none;
    }
    .handle-e { position: absolute; top: 0; right: -5px; width: 11px; height: calc(100% - 14px); }
    .handle-s { position: absolute; left: 0; bottom: -5px; width: calc(100% - 14px); height: 11px; }
    .handle-se {
      position: absolute;
      right: -5px;
      bottom: -5px;
      width: 16px;
      height: 16px;
      border-right: 2px solid var(--accent);
      border-bottom: 2px solid var(--accent);
      border-bottom-right-radius: 4px;
    }

    .precision-row { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    .color-target {
      height: 68px;
      border-radius: 8px;
      border: 1px solid var(--border);
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      overflow: hidden;
    }
    .pan-viewport {
      height: 68px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background-color: var(--bg-elevated);
      background-image: radial-gradient(var(--border-strong) 1.25px, transparent 1.25px);
      background-size: 14px 14px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 11.5px;
      color: var(--text-secondary);
      touch-action: none;
    }

    .disabled-pill {
      padding: 5px 10px;
      border-radius: 7px;
      border: 1px solid var(--border);
      background: var(--bg-elevated);
      color: var(--text-muted);
      font-size: 12px;
    }
    .help-pill {
      padding: 5px 10px;
      border-radius: 7px;
      border: 1px dashed var(--border-strong);
      background: var(--bg-elevated);
      color: var(--text-secondary);
      font-size: 12px;
    }

    .install-bar {
      border-top: 1px solid var(--border);
      padding: 9px 14px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      background: var(--bg-panel);
    }
    .cmd-box {
      flex: 1;
      min-width: 220px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 5px 10px;
      border-radius: 7px;
      background: var(--bg-elevated);
      border: 1px solid var(--border);
      font-size: 11.5px;
    }
    .cmd-text { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; user-select: all; }

    .cursor-overlay {
      position: absolute;
      left: 0;
      top: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
      z-index: 30;
      overflow: hidden;
    }
    .live-cursor-actor { position: absolute; left: 0; top: 0; will-change: transform; transform-origin: 0 0; }
    .hotspot-reticle {
      position: absolute;
      width: 11px;
      height: 11px;
      margin-left: -5px;
      margin-top: -5px;
      pointer-events: none;
    }
    .hotspot-reticle::before, .hotspot-reticle::after { content: ""; position: absolute; background: #f43f5e; }
    .hotspot-reticle::before { left: 0; top: 5px; width: 11px; height: 1px; }
    .hotspot-reticle::after { left: 5px; top: 0; width: 1px; height: 11px; }

    .overdrive-pill {
      position: absolute;
      right: 14px;
      bottom: 10px;
      padding: 3px 10px;
      border-radius: 999px;
      background: var(--bg-panel);
      border: 1px solid var(--border-strong);
      font-size: 11.5px;
      color: var(--text-secondary);
      z-index: 20;
      pointer-events: none;
    }

    .inspector-body { padding: 11px 14px 13px; display: flex; flex-direction: column; gap: 10px; }
    .microscope-row { display: grid; grid-template-columns: 168px minmax(0, 1fr); gap: 10px; align-items: stretch; }
    @media (max-width: 480px) { .microscope-row { grid-template-columns: 1fr; } }

    .microscope-box {
      width: 168px;
      height: 168px;
      border-radius: 10px;
      border: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: center;
      position: relative;
      overflow: hidden;
      margin: 0 auto;
    }
    .microscope-box.bg-checker { background: repeating-conic-gradient(var(--checker-a) 0% 25%, var(--checker-b) 0% 50%) 50% / 16px 16px; }
    .microscope-box.bg-dark { background: #090c10; }
    .microscope-box.bg-light { background: #f8fafc; }

    .spec-meta { display: flex; flex-direction: column; justify-content: space-between; gap: 7px; min-width: 0; }
    .spec-kv { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 5px; }
    .kv-item { padding: 5px 8px; border-radius: 7px; background: var(--bg-elevated); border: 1px solid var(--border); }
    .kv-label { font-size: 11px; color: var(--text-secondary); }
    .kv-val { font-size: 12px; font-weight: 600; }

    .frame-strip { display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; }
    .frame-btn {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 2px;
      padding: 5px 4px;
      border-radius: 7px;
      border: 1px solid var(--border);
      background: var(--bg-elevated);
      cursor: pointer;
    }
    .frame-btn.active { border-color: var(--accent); background: var(--accent-tint); }

    .states-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 5px; }
    @media (max-width: 480px) { .states-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .state-tile {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 2px;
      padding: 5px 4px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--bg-elevated);
      cursor: pointer;
      text-align: center;
    }
    .state-tile:hover { border-color: var(--border-strong); }
    .state-tile.selected { border-color: var(--accent); background: var(--accent-tint); }
    .state-tile-label { font-size: 11.5px; font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%; }
    .state-tile-code { font-size: 10.5px; color: var(--text-secondary); }
    .pack-shelf {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding-bottom: 10px;
      margin-bottom: 10px;
      border-bottom: 1px solid var(--border);
    }
    .pack-pill-slot {
      opacity: 0.78;
      border-style: dashed;
    }
  </style>
</head>
<body>
  <div class="app-shell">
    <!-- Desktop Client Action Header -->
    <header class="topbar">
      <div class="brand-group">
        <h1 class="brand-title">PixCape 披风指针</h1>
        <span id="engineStatusPill" class="engine-pill tabular">
          <span class="status-dot"></span>
          <span id="engineStatusText">Web 预览台 · 多主题包架构</span>
        </span>
      </div>
      <div class="toolbar-controls">
        <button id="applySystemBtn" type="button" class="btn btn-apply" title="将当前选中的指针主题一键全局应用到当前电脑系统">应用到系统</button>
        <button id="restoreSystemBtn" type="button" class="btn btn-restore" title="立即无损还原系统原厂默认鼠标指针">恢复原厂默认</button>
        <button id="workshopBtn" type="button" class="btn" aria-pressed="false" title="导入本地 PNG 自动生成双层描边与校准点击热点">自定义工坊</button>
        <button id="sizeBtn" type="button" class="btn tabular" title="切换指针尺寸（系统应用与靶场同步生效）">尺寸 1.25× (40pt)</button>
        <button id="tiltBtn" type="button" class="btn" aria-pressed="true">物理倾角 开</button>
        <button id="hotspotBtn" type="button" class="btn" aria-pressed="true">热点准星 开</button>
        <button id="slowBtn" type="button" class="btn" aria-pressed="false">0.35× 慢镜</button>
        <button id="soundBtn" type="button" class="btn" aria-pressed="true">拟音 开</button>
        <button id="themeBtn" type="button" class="btn">暗夜终端</button>
        <button id="exportBtn" type="button" class="btn">导出 PNG</button>
      </div>
    </header>

    <!-- System Feedback Toast -->
    <div id="toastBar" class="toast-bar" role="status" aria-live="polite">
      <span id="toastMsg">准备就绪</span>
      <button id="toastCloseBtn" type="button" class="btn" style="height:22px;padding:0 8px;">关闭</button>
    </div>

    <!-- Custom PNG Cursor Importer & Dual-Outline Calibrator Workshop -->
    <section id="workshopDrawer" class="workshop-drawer" aria-label="自定义鼠标指针导入工坊">
      <div class="calib-box" id="calibBox" title="点击网格任意位置直接设定红色 Hotspot 点击靶心">
        <canvas id="calibCanvas" width="160" height="160" class="pixelated"></canvas>
      </div>
      <div style="display:flex;flex-direction:column;gap:9px;min-width:0;">
        <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;">
          <div>
            <strong style="font-size:13.5px;">自定义指针导入与热点校准工坊</strong>
            <span style="font-size:12px;color:var(--text-secondary);margin-left:8px;">导入任意透明 PNG，自动补齐 1px 墨线 + 1px 白光晕防吞边</span>
          </div>
          <span id="calibReadout" class="tabular" style="font-size:12px;color:var(--text-secondary);">Hotspot: (2, 2) px</span>
        </div>
        <div class="action-row">
          <label class="btn" style="cursor:pointer;">
            <span>选择本地 PNG 图标...</span>
            <input id="customFileInput" type="file" accept="image/png,image/webp,image/gif" style="display:none;" />
          </label>
          <input id="customNameInput" type="text" value="MyCape" maxlength="20" placeholder="自定义主题名" style="height:28px;padding:0 9px;border-radius:7px;border:1px solid var(--border);background:var(--bg-elevated);width:130px;font-size:12px;" />
          <button id="autoOutlineBtn" type="button" class="btn" aria-pressed="true">自动双层反差描边 开</button>
          <button id="saveCustomToShelfBtn" type="button" class="btn">加入主题栏试玩</button>
          <button id="applyCustomOsBtn" type="button" class="btn btn-apply">直接应用到系统</button>
        </div>
        <div style="font-size:11.5px;color:var(--text-muted);">
          操作提示：点击左侧 32×32 像素校准盘可直接移动红十字点击判定点；启用自动双层描边后即使纯黑或纯白图标也能在任意背景清晰显示。
        </div>
      </div>
    </section>

    <!-- Multi-Pack Theme Store Selector -->
    <section class="roster-panel" aria-label="多主题包指针广场">
      <div class="pack-shelf">
        <div id="packPills" class="filter-pills" role="tablist" aria-label="切换主题包合集"></div>
        <span style="font-size:11.5px;color:var(--text-muted);">主题包可扩展架构：内置 AI 首发包，支持后续接入游戏、动漫、潮玩与本地自定义包</span>
      </div>
      <div class="roster-header">
        <div id="seriesPills" class="filter-pills" role="tablist" aria-label="按系列与阵营筛选"></div>
        <span style="font-size:11.5px;color:var(--text-secondary);" class="tabular">绿点代表当前系统已生效 · 按 [ / ] 键快速切换主题</span>
      </div>
      <div id="mascotGrid" class="mascot-grid" role="tablist" aria-label="指针主题列表"></div>
    </section>

    <main class="workspace">
      <!-- Left: Interactive OS Desktop Sandbox -->
      <section class="panel" aria-label="实时操作系统交互靶场">
        <div class="panel-header">
          <h2 class="panel-title">桌面全状态实时试玩靶场（应用前先试手感）</h2>
          <div class="status-readout tabular">
            <span id="lockBanner" style="display:none;color:var(--danger);font-weight:600;">已锁定单态预览 (Esc 解除)</span>
            <span class="live-badge">
              <span class="dot"></span>
              <span id="liveStateText">常规指向 · default</span>
            </span>
            <span id="coordText">XY (0, 0) · HS (2, 2)</span>
          </div>
        </div>

        <div id="sandboxStage" class="sandbox-stage" data-cursor="default">
          <div class="sandbox-grid">
            <div class="zone-card">
              <div class="zone-head">
                <span class="zone-name">超链接悬停与按下脉冲</span>
                <span class="zone-role tabular">pointer / active</span>
              </div>
              <div class="action-row">
                <button id="comboTriggerBtn" type="button" class="demo-link-btn" data-cursor="pointer">点击触发粒子脉冲</button>
                <a href="#sandbox" onclick="event.preventDefault()" class="demo-link-btn" data-cursor="pointer">文档超链接锚点</a>
              </div>
              <div style="font-size:11.5px;color:var(--text-secondary);" class="tabular" id="comboHint">
                连续快速点击 5 次触发过热星火迸发（当前连击 0）
              </div>
            </div>

            <div class="zone-card">
              <div class="zone-head">
                <span class="zone-name">文本工字梁与阅读视线跟随</span>
                <span class="zone-role tabular">text (9, 16)</span>
              </div>
              <textarea id="demoTextarea" class="demo-text-input" data-cursor="text" spellcheck="false">pixcape apply qwen_capy --size 40
// 移入或打字，观察横梁上方迷你角色动态响应</textarea>
            </div>

            <div class="zone-card">
              <div class="zone-head">
                <span class="zone-name">拖拽抓取（手背内卷遮挡实测）</span>
                <span class="zone-role tabular">grab → grabbing</span>
              </div>
              <div id="dragArena" class="drag-arena">
                <div id="draggableChip" class="draggable-chip" data-cursor="grab">
                  <span class="dot"></span>
                  <span>按住拖我移动 · 观察张手→紧握</span>
                </div>
              </div>
            </div>

            <div class="zone-card">
              <div class="zone-head">
                <span class="zone-name">窗口边界弹性拉伸（切羊驼试上下拉）</span>
                <span class="zone-role tabular">ew / ns / nwse-resize</span>
              </div>
              <div class="resize-arena">
                <div id="resizablePane" class="resizable-pane">
                  <span>拖拽右侧、底边或右下角手柄</span>
                  <span id="paneSizeText" class="tabular">172 × 68 px</span>
                  <div class="handle-e" data-cursor="ew_resize" data-resize="ew"></div>
                  <div class="handle-s" data-cursor="ns_resize" data-resize="ns"></div>
                  <div class="handle-se" data-cursor="nwse_resize" data-resize="nwse"></div>
                </div>
              </div>
            </div>

            <div class="zone-card">
              <div class="zone-head">
                <span class="zone-name">1px 净空取色准星 & 四向画布平移</span>
                <span class="zone-role tabular">crosshair / move</span>
              </div>
              <div class="precision-row">
                <div id="colorTarget" class="color-target" data-cursor="crosshair" title="中心 1px 镂空取色">
                  <div data-hex="#DA7758" style="background:#DA7758;"></div>
                  <div data-hex="#615CED" style="background:#615CED;"></div>
                  <div data-hex="#00C268" style="background:#00C268;"></div>
                  <div data-hex="#4285F4" style="background:#4285F4;"></div>
                </div>
                <div id="panViewport" class="pan-viewport" data-cursor="move">
                  <span id="panReadout" class="tabular">按住平移网格 (0, 0)</span>
                </div>
              </div>
            </div>

            <div class="zone-card">
              <div class="zone-head">
                <span class="zone-name">系统负载、阻断警报与打盹彩蛋</span>
                <span class="zone-role tabular">progress / wait / sleep</span>
              </div>
              <div class="action-row">
                <button id="bgTaskBtn" type="button" class="demo-link-btn" data-cursor="pointer">模拟后台思考 3s</button>
                <button id="busyTaskBtn" type="button" class="demo-link-btn" data-cursor="pointer">模拟全局推理 3s</button>
                <button id="sleepNowBtn" type="button" class="demo-link-btn" data-cursor="pointer">立即打盹 Zzz</button>
              </div>
              <div class="action-row">
                <span class="disabled-pill" data-cursor="not_allowed">受限生产库 (not-allowed)</span>
                <span class="help-pill" data-cursor="help">热点规范说明 (?)</span>
              </div>
            </div>
          </div>

          <div class="overdrive-pill tabular" id="afkHint">
            空白处停驻 3.5 秒自动触发原地打盹 Zzz · 晃动鼠标立即唤醒
          </div>

          <div id="cursorOverlay" class="cursor-overlay">
            <canvas id="trailCanvas" style="position:absolute;left:0;top:0;width:100%;height:100%;"></canvas>
            <div id="cursorActor" class="live-cursor-actor" style="opacity:0;">
              <img id="cursorImg" class="pixelated" alt="" width="40" height="40" style="display:block;" />
              <div id="hotspotReticle" class="hotspot-reticle"></div>
            </div>
          </div>
        </div>

        <!-- Cross-Platform CLI / Standalone Package Bar -->
        <div class="install-bar">
          <div class="filter-pills" id="osTabs" role="tablist" aria-label="独立安装包指令">
            <button type="button" class="btn active" data-os="macos">macOS CLI</button>
            <button type="button" class="btn" data-os="windows">Windows (.ani)</button>
            <button type="button" class="btn" data-os="linux">Linux (Xcursor)</button>
            <button type="button" class="btn" data-os="web">Web CSS</button>
          </div>
          <div class="cmd-box tabular">
            <code id="installCmdText" class="cmd-text">./PixCape.app/Contents/MacOS/pixcape-cli apply clawd 40</code>
            <button id="copyCmdBtn" type="button" class="btn" style="height:22px;padding:0 8px;">复制指令</button>
          </div>
        </div>
      </section>

      <!-- Right: 8x Pixel Grid Microscope & 16-State Matrix -->
      <aside class="panel" aria-label="16 态逐帧与热点显微检视器">
        <div class="panel-header">
          <h2 class="panel-title">8× 像素网格与逐帧显微检视</h2>
          <div class="toolbar-controls">
            <button id="bgCycleBtn" type="button" class="btn">底色 透明棋盘</button>
            <button id="lockStateBtn" type="button" class="btn" aria-pressed="false">锁定此态</button>
            <button id="playPauseBtn" type="button" class="btn" aria-pressed="true">循环播放中</button>
          </div>
        </div>

        <div class="inspector-body">
          <div class="microscope-row">
            <div id="microscopeBox" class="microscope-box bg-checker">
              <canvas id="microscopeCanvas" width="168" height="168" class="pixelated"></canvas>
            </div>

            <div class="spec-meta">
              <div>
                <div style="font-size:14.5px;font-weight:650;" id="inspStateTitle">常规指向 · Normal Select</div>
                <div style="font-size:12px;color:var(--text-secondary);margin-top:2px;" id="inspStateDesc">
                  尖端零漂移，副体微呼吸待机
                </div>
              </div>

              <div class="spec-kv tabular">
                <div class="kv-item">
                  <div class="kv-label">OS / CSS 角色</div>
                  <div class="kv-val" id="inspCssRole">default</div>
                </div>
                <div class="kv-item">
                  <div class="kv-label">Hotspot 靶心</div>
                  <div class="kv-val" id="inspHotspot">(2, 2) px</div>
                </div>
                <div class="kv-item">
                  <div class="kv-label">基准帧率</div>
                  <div class="kv-val" id="inspFps">4 FPS</div>
                </div>
                <div class="kv-item">
                  <div class="kv-label">反差护边</div>
                  <div class="kv-val">1px 墨 + 1px 白</div>
                </div>
              </div>

              <div id="frameStrip" class="frame-strip" role="group" aria-label="4 帧单步检视"></div>
            </div>
          </div>

          <div style="font-size:12px;color:var(--text-secondary);" id="mascotTaglineBar"></div>

          <div id="statesGrid" class="states-grid" role="listbox" aria-label="16 种系统指针状态"></div>
        </div>
      </aside>
    </main>
  </div>

  <script>
  __CURSOR_PACK_DATA__
  </script>
  <script>
  (() => {
    const DATA = window.CURSOR_PACK_DATA;
    const packs = DATA.packs || [];
    const groups = DATA.groups;
    const mascots = DATA.mascots;
    const states = DATA.states;
    const stateMap = Object.fromEntries(states.map(s => [s.id, s]));

    // -----------------------------------------------------------------------
    // Unified Desktop Native Bridge (Tauri v2 / Native macOS WKWebView / Web)
    // -----------------------------------------------------------------------
    const Bridge = {
      mode: "web",
      pendingCallbacks: {},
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
          this.pendingCallbacks[id] = resolve;
          window.webkit.messageHandlers.pixCape.postMessage({ id, action, ...payload });
          setTimeout(() => {
            if (this.pendingCallbacks[id]) {
              delete this.pendingCallbacks[id];
              resolve({ ok: false, message: "原生调用超时" });
            }
          }, 5000);
        });
      },

      async getStatus() {
        this.detect();
        if (this.mode === "tauri") {
          return await window.__TAURI__.core.invoke("get_system_status");
        } else if (this.mode === "macos-wk") {
          return await this.callMacWK("get_system_status");
        }
        return { platform: "web", activeTheme: null, cursorSize: 40, nativeSupported: false };
      },

      async applyTheme(themeId, cursorSize) {
        this.detect();
        if (this.mode === "tauri") {
          return await window.__TAURI__.core.invoke("apply_cursor_theme", { themeId, cursorSize });
        } else if (this.mode === "macos-wk") {
          return await this.callMacWK("apply_cursor_theme", { themeId, cursorSize });
        }
        return {
          ok: false,
          webOnly: true,
          message: `当前为浏览器网页模式：请双击打开 PixCape.app 客户端，或执行下方安装脚本在系统中全局应用「${themeId}」。`,
        };
      },

      async applyCustom(name, pngDataUrl, hotX, hotY, cursorSize) {
        this.detect();
        if (this.mode === "tauri") {
          return await window.__TAURI__.core.invoke("apply_custom_cursor", { name, pngDataUrl, hotX, hotY, cursorSize });
        } else if (this.mode === "macos-wk") {
          return await this.callMacWK("apply_custom_cursor", { name, pngDataUrl, hotX, hotY, cursorSize });
        }
        return {
          ok: false,
          webOnly: true,
          message: "自定义指针已在网页靶场激活！若需全局应用到系统，请在 PixCape.app 客户端中点击此按钮。",
        };
      },

      async restoreDefaults() {
        this.detect();
        if (this.mode === "tauri") {
          return await window.__TAURI__.core.invoke("restore_default_cursors");
        } else if (this.mode === "macos-wk") {
          return await this.callMacWK("restore_default_cursors");
        }
        return {
          ok: false,
          webOnly: true,
          message: "当前为浏览器预览模式，未修改你的操作系统原生指针。",
        };
      },
    };

    // Global callback hook for macOS WKWebView native responses & menu-bar updates
    window.__onPixCapeNativeReply = (id, payload) => {
      const fn = Bridge.pendingCallbacks[id];
      if (fn) {
        delete Bridge.pendingCallbacks[id];
        fn(payload);
      }
    };
    window.__onPixCapeMenuChanged = (statusPayload) => {
      syncEngineStatusUI(statusPayload);
    };

    const preloaded = {};
    function preloadMascotImages(m) {
      preloaded[m.id] = {};
      for (const s of states) {
        preloaded[m.id][s.id] = DATA.frames2x[m.id][s.id].map(src => {
          const img = new Image();
          img.src = src;
          return img;
        });
      }
    }
    mascots.forEach(preloadMascotImages);

    const app = {
      packKey: "all", // 'all', 'ai_icons', 'custom_local'
      filterKey: "all", // 'all', 'series:mascot', 'series:symbol', or group id
      mascotId: "clawd",
      appliedSystemTheme: null,
      osTab: "macos",
      inspectedStateId: "default",
      lockedStateId: null,
      hoverStateId: "default",
      timedOverrideState: null,
      timedOverrideUntil: 0,
      isClicking: false,
      clickStartMs: 0,
      isSleeping: false,
      lastMoveMs: performance.now(),
      scaleModeIdx: 1,
      scales: [
        { mult: 1, px: 32, label: "尺寸 1× (32pt)" },
        { mult: 1.25, px: 40, label: "尺寸 1.25× (40pt)" },
        { mult: 1.5, px: 48, label: "尺寸 1.5× (48pt)" },
      ],
      tiltEnabled: true,
      showHotspot: true,
      slowMo: false,
      soundEnabled: true,
      lightTheme: false,
      playing: true,
      manualFrame: 0,
      microBgIdx: 0,
      inStage: false,
      mouseX: 220,
      mouseY: 180,
      velX: 0,
      tiltDeg: 0,
      particles: [],
      comboCount: 0,
      lastClickMs: 0,
      // Custom Workshop state
      customRawImg: null,
      customProcessedUrl: null,
      customHotX: 2,
      customHotY: 2,
      customAutoOutline: true,
    };

    function showToast(msg) {
      const bar = document.getElementById("toastBar");
      document.getElementById("toastMsg").textContent = msg;
      bar.classList.add("visible");
    }
    document.getElementById("toastCloseBtn").addEventListener("click", () => {
      document.getElementById("toastBar").classList.remove("visible");
    });

    function syncEngineStatusUI(st) {
      const pill = document.getElementById("engineStatusPill");
      const txt = document.getElementById("engineStatusText");
      if (st && st.nativeSupported) {
        pill.classList.add("native-ready");
        app.appliedSystemTheme = st.activeTheme || null;
        const activeObj = mascots.find(m => m.id === st.activeTheme);
        const label = activeObj ? `${activeObj.name} (${activeObj.cn_name})` : (st.activeTheme || "系统原厂默认");
        txt.textContent = `${st.platform.toUpperCase()} 原生换肤已连接 · 当前系统指针: ${label}`;
      } else {
        pill.classList.remove("native-ready");
        txt.textContent = `Web 在线预览台 · ${mascots.length} 款内置主题`;
      }
      renderMascotGrid();
    }

    let audioCtx = null;
    function playTick(kind) {
      if (!app.soundEnabled) return;
      try {
        if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        if (audioCtx.state === "suspended") audioCtx.resume();
        const now = audioCtx.currentTime;
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        const idx = mascots.findIndex(m => m.id === app.mascotId);
        const freqBase = 440 + (Math.max(0, idx) % 8) * 55;
        if (kind === "down") {
          osc.type = (app.mascotId === "codex" || app.mascotId === "grok_build") ? "square" : "triangle";
          osc.frequency.setValueAtTime(freqBase, now);
          osc.frequency.exponentialRampToValueAtTime(freqBase * 1.32, now + 0.045);
          gain.gain.setValueAtTime(0.055, now);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.055);
          osc.connect(gain).connect(audioCtx.destination);
          osc.start(now);
          osc.stop(now + 0.06);
        } else if (kind === "error") {
          osc.type = "sawtooth";
          osc.frequency.setValueAtTime(185, now);
          osc.frequency.linearRampToValueAtTime(135, now + 0.09);
          gain.gain.setValueAtTime(0.05, now);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.1);
          osc.connect(gain).connect(audioCtx.destination);
          osc.start(now);
          osc.stop(now + 0.11);
        }
      } catch (_) {}
    }

    const packPills = document.getElementById("packPills");
    const seriesPills = document.getElementById("seriesPills");
    const mascotGrid = document.getElementById("mascotGrid");
    const statesGrid = document.getElementById("statesGrid");
    const frameStrip = document.getElementById("frameStrip");
    const sandboxStage = document.getElementById("sandboxStage");
    const cursorActor = document.getElementById("cursorActor");
    const cursorImg = document.getElementById("cursorImg");
    const hotspotReticle = document.getElementById("hotspotReticle");
    const trailCanvas = document.getElementById("trailCanvas");
    const trailCtx = trailCanvas.getContext("2d");
    const microCanvas = document.getElementById("microscopeCanvas");
    const microCtx = microCanvas.getContext("2d");

    function currentMascot() {
      return mascots.find(m => m.id === app.mascotId) || mascots[0];
    }

    function applyAccent() {
      const m = currentMascot();
      const uiAccent = app.lightTheme ? (m.ui_light_accent || m.accent) : m.accent;
      document.documentElement.style.setProperty("--accent", uiAccent);
      document.documentElement.style.setProperty("--accent-tint", uiAccent + "24");
      document.getElementById("mascotTaglineBar").textContent = `${m.name}（${m.cn_name} · ${m.product} · ${m.kind}）：${m.tagline}`;
      updateInstallCommand();
    }

    function updateInstallCommand() {
      const id = app.mascotId;
      const pt = app.scales[app.scaleModeIdx].px;
      const cmds = {
        macos: `./PixCape.app/Contents/MacOS/pixcape-cli apply ${id} ${pt}`,
        windows: `powershell -ExecutionPolicy Bypass -File .\\scripts\\install-windows.ps1 -Mascot ${id}`,
        linux: `./scripts/install-linux.sh ${id}`,
        web: `<body data-pixcape="${id}"> <!-- link dist/web/pixcape.css -->`,
      };
      document.getElementById("installCmdText").textContent = cmds[app.osTab];
    }

    function renderPackPills() {
      packPills.innerHTML = "";
      const aiCnt = mascots.filter(m => (m.pack || "ai_icons") === "ai_icons").length;
      const customCnt = mascots.filter(m => m.pack === "custom_local").length;
      const items = [
        { key: "all", label: `全部已装主题包 (${mascots.length})`, slot: false },
        { key: "ai_icons", label: `AI & Agents 首发包 (${aiCnt})`, slot: false },
        { key: "custom_local", label: `我的自定义披风 (${customCnt})`, slot: false },
        ...packs.filter(p => p.status === "slot").map(p => ({ key: p.id, label: `+ ${p.name} (扩展位)`, slot: true, desc: p.desc })),
      ];
      items.forEach(it => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "btn" + (it.slot ? " pack-pill-slot" : "") + (!it.slot && app.packKey === it.key ? " active" : "");
        b.textContent = it.label;
        b.addEventListener("click", () => {
          if (it.slot) {
            workshopDrawer.classList.add("open");
            document.getElementById("workshopBtn").setAttribute("aria-pressed", "true");
            processCustom32Canvas(app.customRawImg, app.customAutoOutline);
            showToast(`${it.label.replace("+ ", "")}：${it.desc}。现在即可导入本地 PNG 抢先创建专属主题！`);
            return;
          }
          if (it.key === "custom_local" && customCnt === 0) {
            workshopDrawer.classList.add("open");
            document.getElementById("workshopBtn").setAttribute("aria-pressed", "true");
            processCustom32Canvas(app.customRawImg, app.customAutoOutline);
            showToast("你还没有保存自定义披风：上传透明 PNG 或使用左侧默认模板，点击「加入主题栏试玩」即可收录。");
            return;
          }
          app.packKey = it.key;
          app.filterKey = "all";
          renderPackPills();
          renderFilterPills();
          renderMascotGrid();
        });
        packPills.appendChild(b);
      });
    }

    function renderFilterPills() {
      seriesPills.innerHTML = "";
      const packScoped = mascots.filter(m => app.packKey === "all" || (m.pack || "ai_icons") === app.packKey);
      const mascotCnt = packScoped.filter(m => m.series === "mascot").length;
      const symbolCnt = packScoped.filter(m => m.series === "symbol").length;
      const filters = [
        { key: "all", label: `全部主题 (${packScoped.length})` },
        { key: "series:mascot", label: `萌宠与拟人系列 (${mascotCnt})` },
        { key: "series:symbol", label: `极简品牌几何系列 (${symbolCnt})` },
        ...(app.packKey === "custom_local" ? [] : groups.map(g => ({ key: g.id, label: g.title }))),
      ];
      filters.forEach(f => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "btn" + (app.filterKey === f.key ? " active" : "");
        b.textContent = f.label;
        b.addEventListener("click", () => {
          app.filterKey = f.key;
          renderFilterPills();
          renderMascotGrid();
        });
        seriesPills.appendChild(b);
      });
    }

    function renderMascotGrid() {
      mascotGrid.innerHTML = "";
      const filtered = mascots.filter(m => {
        if (app.packKey !== "all" && (m.pack || "ai_icons") !== app.packKey) return false;
        if (app.filterKey === "all") return true;
        if (app.filterKey === "series:mascot") return m.series === "mascot";
        if (app.filterKey === "series:symbol") return m.series === "symbol";
        return m.group === app.filterKey;
      });
      filtered.forEach(m => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.role = "tab";
        btn.className = "mascot-tab";
        btn.setAttribute("aria-selected", String(m.id === app.mascotId));
        const isApplied = app.appliedSystemTheme === m.id;
        btn.innerHTML = `
          ${isApplied ? '<span class="applied-tag" title="当前系统生效中"></span>' : ''}
          <span class="mascot-thumb">
            <img src="${DATA.frames2x[m.id].default[0]}" width="26" height="26" class="pixelated" alt="" />
          </span>
          <span class="mascot-meta">
            <span class="mascot-name">${m.name}</span>
            <span class="mascot-origin">${m.cn_name}</span>
          </span>
        `;
        btn.addEventListener("click", () => selectMascot(m.id));
        btn.addEventListener("dblclick", () => triggerSystemApply());
        mascotGrid.appendChild(btn);
      });
    }

    function renderStatesGrid() {
      statesGrid.innerHTML = "";
      states.forEach(s => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "state-tile" + (s.id === app.inspectedStateId ? " selected" : "");
        btn.innerHTML = `
          <img src="${DATA.frames2x[app.mascotId][s.id][0]}" width="32" height="32" class="pixelated" alt="" />
          <span class="state-tile-label">${s.name}</span>
          <span class="state-tile-code tabular">${s.css}</span>
        `;
        btn.addEventListener("click", () => {
          app.inspectedStateId = s.id;
          if (app.lockedStateId) app.lockedStateId = s.id;
          updateInspectorMeta();
          renderStatesGrid();
        });
        statesGrid.appendChild(btn);
      });
    }

    function renderFrameStrip() {
      frameStrip.innerHTML = "";
      const urls = DATA.frames2x[app.mascotId][app.inspectedStateId];
      for (let i = 0; i < 4; i++) {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "frame-btn" + (!app.playing && app.manualFrame === i ? " active" : "");
        b.innerHTML = `
          <img src="${urls[i]}" width="28" height="28" class="pixelated" alt="" />
          <span class="tabular" style="font-size:11px;color:var(--text-secondary);">F${i + 1}</span>
        `;
        b.addEventListener("click", () => {
          app.playing = false;
          app.manualFrame = i;
          const pp = document.getElementById("playPauseBtn");
          pp.setAttribute("aria-pressed", "false");
          pp.textContent = "已暂停 (单步)";
          renderFrameStrip();
        });
        frameStrip.appendChild(b);
      }
    }

    function updateInspectorMeta() {
      const s = stateMap[app.inspectedStateId];
      document.getElementById("inspStateTitle").textContent = `${s.name} · ${s.en}`;
      document.getElementById("inspStateDesc").textContent = s.desc;
      document.getElementById("inspCssRole").textContent = s.css;
      document.getElementById("inspHotspot").textContent = `(${s.hotspot[0]}, ${s.hotspot[1]}) px`;
      document.getElementById("inspFps").textContent = `${s.fps} FPS`;
      renderFrameStrip();
    }

    function selectMascot(id) {
      app.mascotId = id;
      applyAccent();
      renderFilterPills();
      renderMascotGrid();
      renderStatesGrid();
      updateInspectorMeta();
    }

    // -----------------------------------------------------------------------
    // Desktop System Apply & Factory Restore Actions
    // -----------------------------------------------------------------------
    async function triggerSystemApply() {
      const pt = app.scales[app.scaleModeIdx].px;
      if (app.mascotId.startsWith("custom_")) {
        const res = await Bridge.applyCustom(
          currentMascot().name,
          DATA.frames2x[app.mascotId].default[0],
          app.customHotX,
          app.customHotY,
          pt
        );
        showToast(res.message);
        return;
      }
      const res = await Bridge.applyTheme(app.mascotId, pt);
      if (res.ok) {
        app.appliedSystemTheme = app.mascotId;
        syncEngineStatusUI({ platform: Bridge.mode === "macos-wk" ? "macos" : "desktop", activeTheme: app.mascotId, nativeSupported: true });
      }
      showToast(res.message);
    }

    document.getElementById("applySystemBtn").addEventListener("click", triggerSystemApply);

    document.getElementById("restoreSystemBtn").addEventListener("click", async () => {
      const res = await Bridge.restoreDefaults();
      if (res.ok) {
        app.appliedSystemTheme = null;
        syncEngineStatusUI({ platform: Bridge.mode === "macos-wk" ? "macos" : "desktop", activeTheme: null, nativeSupported: true });
      }
      showToast(res.message);
    });

    // -----------------------------------------------------------------------
    // Custom PNG Importer & Auto Dual-Outline Calibrator Workshop
    // -----------------------------------------------------------------------
    const workshopDrawer = document.getElementById("workshopDrawer");
    const calibCanvas = document.getElementById("calibCanvas");
    const calibCtx = calibCanvas.getContext("2d");

    function processCustom32Canvas(sourceImg, withDualOutline) {
      const work = document.createElement("canvas");
      work.width = 32;
      work.height = 32;
      const wctx = work.getContext("2d");
      wctx.imageSmoothingEnabled = false;
      if (sourceImg) {
        const pad = withDualOutline ? 2 : 0;
        const maxDim = 32 - pad * 2;
        wctx.drawImage(sourceImg, pad, pad, maxDim, maxDim);
      } else {
        // Default starter pixel diamond bolt template
        wctx.fillStyle = "#38bdf8";
        wctx.fillRect(3, 3, 6, 6);
        wctx.fillStyle = "#818cf8";
        wctx.fillRect(10, 10, 13, 13);
        wctx.fillStyle = "#0f172a";
        wctx.fillRect(13, 14, 2, 3);
        wctx.fillRect(19, 14, 2, 3);
      }

      if (withDualOutline) {
        const imgData = wctx.getImageData(0, 0, 32, 32);
        const d = imgData.data;
        const alphaAt = (arr, x, y) => (x >= 0 && x < 32 && y >= 0 && y < 32) ? arr[(y * 32 + x) * 4 + 3] : 0;

        // Pass 1: 1px Ink (#12151C)
        const p1 = new Uint8ClampedArray(d);
        for (let y = 0; y < 32; y++) {
          for (let x = 0; x < 32; x++) {
            const idx = (y * 32 + x) * 4;
            if (d[idx + 3] > 20) continue;
            if (alphaAt(d, x - 1, y) > 20 || alphaAt(d, x + 1, y) > 20 || alphaAt(d, x, y - 1) > 20 || alphaAt(d, x, y + 1) > 20) {
              p1[idx] = 18; p1[idx + 1] = 21; p1[idx + 2] = 28; p1[idx + 3] = 255;
            }
          }
        }
        // Pass 2: 1px White Halo (#FFFFFF)
        const p2 = new Uint8ClampedArray(p1);
        for (let y = 0; y < 32; y++) {
          for (let x = 0; x < 32; x++) {
            const idx = (y * 32 + x) * 4;
            if (p1[idx + 3] > 20) continue;
            if (alphaAt(p1, x - 1, y) > 20 || alphaAt(p1, x + 1, y) > 20 || alphaAt(p1, x, y - 1) > 20 || alphaAt(p1, x, y + 1) > 20) {
              p2[idx] = 255; p2[idx + 1] = 255; p2[idx + 2] = 255; p2[idx + 3] = 238;
            }
          }
        }
        wctx.putImageData(new ImageData(p2, 32, 32), 0, 0);
      }

      // Upscale to 64x64 Retina PNG data URL
      const out64 = document.createElement("canvas");
      out64.width = 64;
      out64.height = 64;
      const octx = out64.getContext("2d");
      octx.imageSmoothingEnabled = false;
      octx.drawImage(work, 0, 0, 64, 64);
      app.customProcessedUrl = out64.toDataURL("image/png");

      // Render 5x (160x160) calibration grid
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

      const hx = app.customHotX * 5 + 2.5;
      const hy = app.customHotY * 5 + 2.5;
      calibCtx.strokeStyle = "#f43f5e";
      calibCtx.lineWidth = 2;
      calibCtx.beginPath();
      calibCtx.moveTo(hx - 8, hy); calibCtx.lineTo(hx + 8, hy);
      calibCtx.moveTo(hx, hy - 8); calibCtx.lineTo(hx, hy + 8);
      calibCtx.stroke();

      document.getElementById("calibReadout").textContent = `Hotspot: (${app.customHotX}, ${app.customHotY}) px`;
    }

    document.getElementById("workshopBtn").addEventListener("click", (e) => {
      const open = !workshopDrawer.classList.contains("open");
      workshopDrawer.classList.toggle("open", open);
      e.currentTarget.setAttribute("aria-pressed", String(open));
      if (open) processCustom32Canvas(app.customRawImg, app.customAutoOutline);
    });

    document.getElementById("calibBox").addEventListener("pointerdown", (e) => {
      const r = calibCanvas.getBoundingClientRect();
      app.customHotX = Math.max(0, Math.min(31, Math.floor((e.clientX - r.left) / 5)));
      app.customHotY = Math.max(0, Math.min(31, Math.floor((e.clientY - r.top) / 5)));
      processCustom32Canvas(app.customRawImg, app.customAutoOutline);
    });

    document.getElementById("autoOutlineBtn").addEventListener("click", (e) => {
      app.customAutoOutline = !app.customAutoOutline;
      e.currentTarget.setAttribute("aria-pressed", String(app.customAutoOutline));
      e.currentTarget.textContent = app.customAutoOutline ? "自动双层反差描边 开" : "自动双层反差描边 关";
      processCustom32Canvas(app.customRawImg, app.customAutoOutline);
    });

    document.getElementById("customFileInput").addEventListener("change", (e) => {
      const file = e.target.files && e.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        const im = new Image();
        im.onload = () => {
          app.customRawImg = im;
          processCustom32Canvas(im, app.customAutoOutline);
        };
        im.src = reader.result;
      };
      reader.readAsDataURL(file);
    });

    function registerCustomIntoShelf() {
      if (!app.customProcessedUrl) processCustom32Canvas(app.customRawImg, app.customAutoOutline);
      const rawName = (document.getElementById("customNameInput").value || "MyCape").trim();
      const cid = "custom_" + rawName.toLowerCase().replace(/[^a-z0-9]/g, "_");
      let existing = mascots.find(m => m.id === cid);
      if (!existing) {
        existing = {
          id: cid,
          pack: "custom_local",
          series: "mascot",
          group: "coding",
          kind: "用户自定义",
          name: rawName,
          cn_name: "自定义披风",
          product: "PixCape Workshop",
          accent: "#38BDF8",
          ui_light_accent: "#0284C7",
          palette: ["#38BDF8", "#818CF8", "#F43F5E", "#F8FAFC"],
          tagline: `由 PixCape 自定义工坊导入校准，Hotspot (${app.customHotX}, ${app.customHotY})。`,
        };
        mascots.unshift(existing);
      }
      DATA.frames2x[cid] = {};
      states.forEach(s => {
        DATA.frames2x[cid][s.id] = [app.customProcessedUrl, app.customProcessedUrl, app.customProcessedUrl, app.customProcessedUrl];
      });
      preloadMascotImages(existing);
      app.packKey = "all";
      app.filterKey = "all";
      renderPackPills();
      renderFilterPills();
      selectMascot(cid);
      return cid;
    }

    document.getElementById("saveCustomToShelfBtn").addEventListener("click", () => {
      registerCustomIntoShelf();
      showToast("已加入「我的自定义披风」主题包并激活靶场实时试玩！");
    });

    document.getElementById("applyCustomOsBtn").addEventListener("click", async () => {
      registerCustomIntoShelf();
      const pt = app.scales[app.scaleModeIdx].px;
      const name = (document.getElementById("customNameInput").value || "MyCape").trim();
      const res = await Bridge.applyCustom(name, app.customProcessedUrl, app.customHotX, app.customHotY, pt);
      showToast(res.message);
    });

    // OS Install Tabs & Copy
    document.querySelectorAll("#osTabs [data-os]").forEach(btn => {
      btn.addEventListener("click", () => {
        app.osTab = btn.getAttribute("data-os");
        document.querySelectorAll("#osTabs [data-os]").forEach(b => b.classList.toggle("active", b === btn));
        updateInstallCommand();
      });
    });

    document.getElementById("copyCmdBtn").addEventListener("click", async (e) => {
      const btn = e.currentTarget;
      try {
        await navigator.clipboard.writeText(document.getElementById("installCmdText").textContent);
        btn.textContent = "已复制";
        setTimeout(() => { btn.textContent = "复制指令"; }, 1400);
      } catch (_) {}
    });

    function resolveLiveState(now) {
      if (app.lockedStateId) return app.lockedStateId;
      if (now < app.timedOverrideUntil && app.timedOverrideState) return app.timedOverrideState;
      if (app.isClicking && now - app.clickStartMs < 240) return "click";
      if (dragState.active) return "grabbing";
      if (resizeState.active) return resizeState.mode + "_resize";
      if (panState.active) return "move";
      if (app.isSleeping) return "sleep";
      return app.hoverStateId || "default";
    }

    function spawnBurst(x, y, count = 7) {
      const pal = currentMascot().palette;
      for (let i = 0; i < count; i++) {
        const ang = (Math.PI * 2 * i) / count + Math.random() * 0.4;
        const spd = 1.2 + Math.random() * 2.4;
        app.particles.push({
          x, y,
          vx: Math.cos(ang) * spd,
          vy: Math.sin(ang) * spd - 0.6,
          life: 1,
          color: pal[i % pal.length],
          size: 3 + (i % 2) * 2,
        });
      }
    }

    function syncTrailCanvasSize() {
      const rect = sandboxStage.getBoundingClientRect();
      if (trailCanvas.width !== Math.round(rect.width) || trailCanvas.height !== Math.round(rect.height)) {
        trailCanvas.width = Math.round(rect.width);
        trailCanvas.height = Math.round(rect.height);
      }
    }

    function updateStagePointer(clientX, clientY) {
      const rect = sandboxStage.getBoundingClientRect();
      const nx = clientX - rect.left;
      const ny = clientY - rect.top;
      const dx = nx - app.mouseX;
      const dy = ny - app.mouseY;
      app.velX = app.velX * 0.65 + dx * 0.35;
      app.mouseX = nx;
      app.mouseY = ny;
      app.lastMoveMs = performance.now();
      if (app.isSleeping) {
        app.isSleeping = false;
        spawnBurst(nx, ny, 5);
      }
      if (app.tiltEnabled && Math.hypot(dx, dy) > 9) {
        app.particles.push({
          x: nx + 8, y: ny + 8,
          vx: -dx * 0.08, vy: -dy * 0.08,
          life: 0.75,
          color: currentMascot().palette[0],
          size: 3,
        });
      }
    }

    sandboxStage.addEventListener("pointerenter", (e) => {
      app.inStage = true;
      sandboxStage.classList.add("custom-cursor-active");
      cursorActor.style.opacity = "1";
      syncTrailCanvasSize();
      updateStagePointer(e.clientX, e.clientY);
    });
    sandboxStage.addEventListener("pointerleave", () => {
      app.inStage = false;
      sandboxStage.classList.remove("custom-cursor-active");
      cursorActor.style.opacity = "0";
    });
    sandboxStage.addEventListener("pointermove", (e) => {
      if (!app.inStage) {
        app.inStage = true;
        sandboxStage.classList.add("custom-cursor-active");
        cursorActor.style.opacity = "1";
      }
      updateStagePointer(e.clientX, e.clientY);
      const target = e.target.closest("[data-cursor]");
      const role = target ? target.getAttribute("data-cursor") : "default";
      app.hoverStateId = role;
      if (role === "crosshair" && e.target.dataset && e.target.dataset.hex) {
        document.getElementById("afkHint").textContent = `准星 (16,16) 实时拾取色值：${e.target.dataset.hex}（副件退居右下零遮挡）`;
      }
    });
    sandboxStage.addEventListener("pointerdown", (e) => {
      updateStagePointer(e.clientX, e.clientY);
      const now = performance.now();
      if (app.hoverStateId === "not_allowed") {
        playTick("error");
        return;
      }
      app.isClicking = true;
      app.clickStartMs = now;
      playTick("down");
      spawnBurst(app.mouseX, app.mouseY, 6);
      app.comboCount = (now - app.lastClickMs < 420) ? app.comboCount + 1 : 1;
      app.lastClickMs = now;
      document.getElementById("comboHint").textContent = app.comboCount >= 5
        ? `过热暴走触发 (${app.comboCount} 连击) · 双倍星火粒子迸发中`
        : `连续快速点击 5 次触发过热星火迸发（当前连击 ${app.comboCount}）`;
      if (app.comboCount >= 5) spawnBurst(app.mouseX, app.mouseY, 14);
    });

    window.addEventListener("pointerup", () => {
      dragState.active = false;
      resizeState.active = false;
      panState.active = false;
    });

    const dragArena = document.getElementById("dragArena");
    const draggableChip = document.getElementById("draggableChip");
    const dragState = { active: false, ox: 0, oy: 0 };
    draggableChip.addEventListener("pointerdown", (e) => {
      e.stopPropagation();
      dragState.active = true;
      const r = draggableChip.getBoundingClientRect();
      dragState.ox = e.clientX - r.left;
      dragState.oy = e.clientY - r.top;
      app.inspectedStateId = "grabbing";
      updateInspectorMeta();
      renderStatesGrid();
      playTick("down");
    });
    window.addEventListener("pointermove", (e) => {
      if (!dragState.active) return;
      const ar = dragArena.getBoundingClientRect();
      draggableChip.style.left = `${Math.max(6, Math.min(ar.width - draggableChip.offsetWidth - 6, e.clientX - ar.left - dragState.ox))}px`;
      draggableChip.style.top = `${Math.max(6, Math.min(ar.height - draggableChip.offsetHeight - 6, e.clientY - ar.top - dragState.oy))}px`;
    });

    const resizablePane = document.getElementById("resizablePane");
    const resizeState = { active: false, mode: "ew", sx: 0, sy: 0, sw: 172, sh: 68 };
    resizablePane.querySelectorAll("[data-resize]").forEach(h => {
      h.addEventListener("pointerdown", (e) => {
        e.stopPropagation();
        resizeState.active = true;
        resizeState.mode = h.getAttribute("data-resize");
        resizeState.sx = e.clientX;
        resizeState.sy = e.clientY;
        resizeState.sw = resizablePane.offsetWidth;
        resizeState.sh = resizablePane.offsetHeight;
        app.inspectedStateId = resizeState.mode + "_resize";
        updateInspectorMeta();
        renderStatesGrid();
      });
    });
    window.addEventListener("pointermove", (e) => {
      if (!resizeState.active) return;
      if (resizeState.mode === "ew" || resizeState.mode === "nwse") {
        resizablePane.style.width = `${Math.max(115, Math.min(340, resizeState.sw + (e.clientX - resizeState.sx)))}px`;
      }
      if (resizeState.mode === "ns" || resizeState.mode === "nwse") {
        resizablePane.style.height = `${Math.max(48, Math.min(84, resizeState.sh + (e.clientY - resizeState.sy)))}px`;
      }
      document.getElementById("paneSizeText").textContent = `${resizablePane.offsetWidth} × ${resizablePane.offsetHeight} px`;
    });

    const panViewport = document.getElementById("panViewport");
    const panState = { active: false, sx: 0, sy: 0, px: 0, py: 0 };
    panViewport.addEventListener("pointerdown", (e) => {
      panState.active = true;
      panState.sx = e.clientX - panState.px;
      panState.sy = e.clientY - panState.py;
    });
    window.addEventListener("pointermove", (e) => {
      if (!panState.active) return;
      panState.px = Math.round(e.clientX - panState.sx);
      panState.py = Math.round(e.clientY - panState.sy);
      panViewport.style.backgroundPosition = `${panState.px}px ${panState.py}px`;
      document.getElementById("panReadout").textContent = `平移坐标 (${panState.px}, ${panState.py})`;
    });

    document.getElementById("bgTaskBtn").addEventListener("click", () => {
      app.timedOverrideState = "progress";
      app.timedOverrideUntil = performance.now() + 3000;
      app.inspectedStateId = "progress";
      updateInspectorMeta();
      renderStatesGrid();
    });
    document.getElementById("busyTaskBtn").addEventListener("click", () => {
      app.timedOverrideState = "wait";
      app.timedOverrideUntil = performance.now() + 3200;
      app.inspectedStateId = "wait";
      updateInspectorMeta();
      renderStatesGrid();
    });
    document.getElementById("sleepNowBtn").addEventListener("click", (e) => {
      e.stopPropagation();
      app.isSleeping = true;
      app.lastMoveMs = performance.now() - 5000;
      app.inspectedStateId = "sleep";
      updateInspectorMeta();
      renderStatesGrid();
    });

    document.getElementById("sizeBtn").addEventListener("click", (e) => {
      app.scaleModeIdx = (app.scaleModeIdx + 1) % app.scales.length;
      const sc = app.scales[app.scaleModeIdx];
      e.currentTarget.textContent = sc.label;
      cursorImg.width = sc.px;
      cursorImg.height = sc.px;
      updateInstallCommand();
    });
    document.getElementById("tiltBtn").addEventListener("click", (e) => {
      app.tiltEnabled = !app.tiltEnabled;
      e.currentTarget.setAttribute("aria-pressed", String(app.tiltEnabled));
      e.currentTarget.textContent = app.tiltEnabled ? "物理倾角 开" : "物理倾角 关";
    });
    document.getElementById("hotspotBtn").addEventListener("click", (e) => {
      app.showHotspot = !app.showHotspot;
      e.currentTarget.setAttribute("aria-pressed", String(app.showHotspot));
      e.currentTarget.textContent = app.showHotspot ? "热点准星 开" : "热点准星 关";
      hotspotReticle.style.display = app.showHotspot ? "block" : "none";
    });
    document.getElementById("slowBtn").addEventListener("click", (e) => {
      app.slowMo = !app.slowMo;
      e.currentTarget.setAttribute("aria-pressed", String(app.slowMo));
    });
    document.getElementById("soundBtn").addEventListener("click", (e) => {
      app.soundEnabled = !app.soundEnabled;
      e.currentTarget.setAttribute("aria-pressed", String(app.soundEnabled));
      e.currentTarget.textContent = app.soundEnabled ? "拟音 开" : "拟音 关";
    });
    document.getElementById("themeBtn").addEventListener("click", (e) => {
      app.lightTheme = !app.lightTheme;
      document.documentElement.classList.toggle("light", app.lightTheme);
      e.currentTarget.textContent = app.lightTheme ? "暖白桌面" : "暗夜终端";
      applyAccent();
    });
    document.getElementById("bgCycleBtn").addEventListener("click", (e) => {
      app.microBgIdx = (app.microBgIdx + 1) % 3;
      const box = document.getElementById("microscopeBox");
      box.classList.remove("bg-checker", "bg-dark", "bg-light");
      const modes = [["bg-checker", "底色 透明棋盘"], ["bg-dark", "底色 纯黑终端"], ["bg-light", "底色 纯白纸本"]];
      box.classList.add(modes[app.microBgIdx][0]);
      e.currentTarget.textContent = modes[app.microBgIdx][1];
    });

    function syncLockUI() {
      const btn = document.getElementById("lockStateBtn");
      const locked = Boolean(app.lockedStateId);
      btn.setAttribute("aria-pressed", String(locked));
      btn.textContent = locked ? "解除锁定" : "锁定此态";
      document.getElementById("lockBanner").style.display = locked ? "inline" : "none";
    }
    document.getElementById("lockStateBtn").addEventListener("click", () => {
      app.lockedStateId = app.lockedStateId ? null : app.inspectedStateId;
      syncLockUI();
    });
    document.getElementById("playPauseBtn").addEventListener("click", (e) => {
      app.playing = !app.playing;
      e.currentTarget.setAttribute("aria-pressed", String(app.playing));
      e.currentTarget.textContent = app.playing ? "循环播放中" : "已暂停 (单步)";
      renderFrameStrip();
    });

    document.getElementById("exportBtn").addEventListener("click", () => {
      const exp = document.createElement("canvas");
      exp.width = 64 * 4;
      exp.height = 64 * states.length;
      const ctx = exp.getContext("2d");
      ctx.imageSmoothingEnabled = false;
      states.forEach((s, row) => {
        preloaded[app.mascotId][s.id].forEach((img, col) => ctx.drawImage(img, col * 64, row * 64, 64, 64));
      });
      const a = document.createElement("a");
      a.download = `${app.mascotId}-cursor-spritesheet-64x64.png`;
      a.href = exp.toDataURL("image/png");
      a.click();
    });

    window.addEventListener("keydown", (e) => {
      const tag = (e.target && e.target.tagName) || "";
      if (tag === "TEXTAREA" || tag === "INPUT") {
        if (e.key === "Escape") e.target.blur();
        return;
      }
      if (e.key === "[" || e.key === "]") {
        const curIdx = mascots.findIndex(m => m.id === app.mascotId);
        const nextIdx = (curIdx + (e.key === "]" ? 1 : -1) + mascots.length) % mascots.length;
        selectMascot(mascots[nextIdx].id);
      } else if (e.key === "Escape" && app.lockedStateId) {
        app.lockedStateId = null;
        syncLockUI();
      }
    });

    function drawMicroscope(frameIdx) {
      const s = stateMap[app.inspectedStateId];
      const img = preloaded[app.mascotId][s.id][frameIdx];
      microCtx.clearRect(0, 0, 168, 168);
      if (!img || !img.complete) return;
      const ox = 4, oy = 4, scale = 5;
      microCtx.imageSmoothingEnabled = false;
      microCtx.drawImage(img, ox, oy, 160, 160);
      microCtx.strokeStyle = app.microBgIdx === 2 ? "rgba(15,23,42,0.09)" : "rgba(255,255,255,0.10)";
      microCtx.lineWidth = 1;
      microCtx.beginPath();
      for (let i = 0; i <= 32; i++) {
        const p = ox + i * scale + 0.5;
        microCtx.moveTo(p, oy); microCtx.lineTo(p, oy + 160);
        microCtx.moveTo(ox, oy + i * scale + 0.5); microCtx.lineTo(ox + 160, oy + i * scale + 0.5);
      }
      microCtx.stroke();

      const hs = app.mascotId.startsWith("custom_") ? [app.customHotX, app.customHotY] : s.hotspot;
      const hx = ox + hs[0] * scale + scale / 2;
      const hy = oy + hs[1] * scale + scale / 2;
      microCtx.strokeStyle = "#f43f5e";
      microCtx.lineWidth = 2;
      microCtx.beginPath();
      microCtx.moveTo(hx - 9, hy); microCtx.lineTo(hx + 9, hy);
      microCtx.moveTo(hx, hy - 9); microCtx.lineTo(hx, hy + 9);
      microCtx.stroke();
    }

    function tick(now) {
      if (app.isClicking && now - app.clickStartMs >= 240) app.isClicking = false;
      if (app.inStage && !app.isSleeping && !dragState.active && !resizeState.active && now - app.lastMoveMs > 3500) {
        app.isSleeping = true;
      }

      const speedFactor = app.slowMo ? 0.35 : 1;
      const liveSid = resolveLiveState(now);
      const liveSpec = stateMap[liveSid] || stateMap.default;
      const liveFrame = Math.floor((now / 1000) * liveSpec.fps * speedFactor) % 4;

      if (app.inStage) {
        const sc = app.scales[app.scaleModeIdx];
        const rawHs = app.mascotId.startsWith("custom_") ? [app.customHotX, app.customHotY] : liveSpec.hotspot;
        const hsX = rawHs[0] * sc.mult;
        const hsY = rawHs[1] * sc.mult;

        app.velX *= 0.86;
        const targetTilt = app.tiltEnabled ? Math.max(-16, Math.min(16, app.velX * 0.65)) : 0;
        app.tiltDeg += (targetTilt - app.tiltDeg) * 0.25;

        const srcUrl = DATA.frames2x[app.mascotId][liveSid][liveFrame];
        if (cursorImg.getAttribute("src") !== srcUrl) cursorImg.setAttribute("src", srcUrl);
        cursorImg.style.transformOrigin = `${hsX}px ${hsY}px`;
        cursorImg.style.transform = `rotate(${app.tiltDeg.toFixed(2)}deg)`;
        cursorActor.style.transform = `translate3d(${(app.mouseX - hsX).toFixed(1)}px, ${(app.mouseY - hsY).toFixed(1)}px, 0)`;
        hotspotReticle.style.left = `${hsX}px`;
        hotspotReticle.style.top = `${hsY}px`;

        document.getElementById("liveStateText").textContent = `${liveSpec.name} · ${liveSpec.css}`;
        document.getElementById("coordText").textContent = `XY (${Math.round(app.mouseX)}, ${Math.round(app.mouseY)}) · HS (${rawHs[0]}, ${rawHs[1]})`;
      }

      if (trailCanvas.width > 0) {
        trailCtx.clearRect(0, 0, trailCanvas.width, trailCanvas.height);
        for (let i = app.particles.length - 1; i >= 0; i--) {
          const p = app.particles[i];
          p.x += p.vx; p.y += p.vy; p.life -= 0.045;
          if (p.life <= 0) { app.particles.splice(i, 1); continue; }
          trailCtx.globalAlpha = Math.max(0, p.life);
          trailCtx.fillStyle = p.color;
          trailCtx.fillRect(Math.round(p.x), Math.round(p.y), p.size, p.size);
        }
        trailCtx.globalAlpha = 1;
      }

      const inspSpec = stateMap[app.inspectedStateId];
      const inspFrame = app.playing ? Math.floor((now / 1000) * inspSpec.fps * speedFactor) % 4 : app.manualFrame;
      drawMicroscope(inspFrame);
      if (app.playing) {
        frameStrip.querySelectorAll(".frame-btn").forEach((b, idx) => b.classList.toggle("active", idx === inspFrame));
      }
      requestAnimationFrame(tick);
    }

    renderPackPills();
    renderFilterPills();
    selectMascot("clawd");
    Bridge.getStatus().then(syncEngineStatusUI);
    requestAnimationFrame(tick);
  })();
  </script>
</body>
</html>
"""

final_html = HTML_TEMPLATE.replace("__CURSOR_PACK_DATA__", DATA_JS)
(ROOT_DIR / "index.html").write_text(final_html, encoding="utf-8")
(ROOT_DIR / "PixCape-披风指针主题中心.html").write_text(final_html, encoding="utf-8")
ui_dist = ROOT_DIR / "ui-dist"
ui_dist.mkdir(parents=True, exist_ok=True)
(ui_dist / "index.html").write_text(final_html, encoding="utf-8")
print("Built PixCape Multi-Pack Desktop & Web App UI:", ROOT_DIR / "index.html", f"({len(final_html)//1024} KB)")
