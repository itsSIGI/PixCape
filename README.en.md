# PixCape

[简体中文](./README.md) | English

**PixCape** (`Pix` + `Cape`) is an open-source, cross-platform dynamic mouse cursor theme manager and pixel cursor workshop. Built on a **universal multi-pack cursor platform architecture**, PixCape ships with the **`AI & Agents Starter Pack`** (`22` iconic AI mascots and verified late-2026 minimalist kinetic brand symbols, `1,496` frames total) while supporting custom PNG imports and future theme packs across gaming, anime, retro OS, and pixel pets.

Every frame is handcrafted on a native `32x32` pixel grid with `64x64` Retina exports and a dual-contrast outline (`1px` deep ink `#12151C` + `1px` bright white halo `#FFFFFF`) for crisp visibility across dark terminals and white documents.

PixCape ships as both:
- **A Cross-Platform Desktop Switcher Application**: Includes a ready-to-run zero-dependency native macOS GUI + Top Menu Bar app ([`PixCape.app`](./PixCape.app)) powered by `CoreGraphics` for instant global switching and 1-click lossless factory restoration (no external Mousecape required), alongside a **`Tauri v2` (Rust + Web UI)** multi-OS project in [`src-tauri/`](./src-tauri/) with a 3-OS GitHub Actions release pipeline ([`.github/workflows/release.yml`](./.github/workflows/release.yml)) and a **Custom PNG Dual-Outline & Hotspot Calibrator Workshop**.
- **Standalone OS Cursor Packages**: Prebuilt packages in [`dist/`](./dist/) for **Windows 10/11 (`.ani` / `.cur` + `install.inf`)**, **macOS (`.cape`)**, **Linux (X11 & Wayland `Xcursor`)**, and **Web CSS (`pixcape.css`)**, plus a GitHub Pages interactive testbench in [`index.html`](./index.html).

![Live Animated Preview](./design-sheets/00-animated-showcase.gif)

![PixCape AI & Agents Starter Pack Overview](./design-sheets/00-ai-mascot-pack-overview.png)

## Starter Collection: `AI & Agents Pack` (22 Dual-Series Themes)

Cleanly separated into **14 Mascot & Persona Themes** and **8 Pure Minimalist Brand Kinetic Symbols** (zero fake cartoon eyes added to geometric emblems), splitting dual-identity brands (`Qwen` and `MiniMax / Hailuo`) into distinct selectable themes:

| ID | Series | Name | Product | Visual & Motion Highlights |
|---|---|---|---|---|
| `clawd` | Mascot | Clawd | Claude Code | Canonical `12x8` coral pixel crab, pincer click sparks, side-scuttle busy loop |
| `codex` | Mascot | Codex Bot | OpenAI Codex `/pet` | Official CRT terminal pet with `>_` prompt blink and green/cyan matrix cascade |
| `molty` | Mascot | Molty | OpenClaw | Crimson space lobster with sweeping antennae, dual pincer grip, golden molting burst |
| `copilot` | Mascot | Copilot Pilot | GitHub Copilot | Aviator helmet with cyan HUD goggles, radar sweep busy loop, raised-visor sleep |
| `deepseek` | Mascot | DeepSeek Whale | DeepSeek | Hydro-droplet tip, blowhole water fountain on click, circular dive wait loop |
| `ollama` | Mascot | Ollama | Ollama Local | Minimalist white llama spitting colorful token blocks and stretching its neck on `ns-resize` |
| `huggy` | Mascot | Huggy | Hugging Face | Expressive golden hands with anatomically accurate dorsal knuckle occlusion & orb juggling |
| `lechat` | Mascot | Le Chat | Mistral AI | Gold-orange-red stepped pixel cat (`M` ears), cat-paw pointer, chasing red laser dot |
| `qwen_capy` | Mascot | Qwen Capy | Alibaba Qwen (Community) | Open-source community chill brown capybara in `#615CED` purple hoodie balancing head oranges |
| `hailuo` | Mascot | Hailuo Shell | Hailuo Video | Hailuo Video marine spiral conch shell with cinema frame & orange-magenta sonic waves |
| `glm` | Mascot | GLM / Z.ai | Zhipu ChatGLM / Z.ai | `#3859FF` Zhipu blue chat bubble with lively white vision eyes & AutoGLM touch ripples |
| `yuanbao` | Mascot | Yuanbao | Tencent Yuanbao | Refreshed pure green-and-white boat ingot with winking eyes & roly-poly busy rock |
| `coze` | Mascot | Coze Bot | ByteDance Coze | Blue-purple-pink computer ghost-bot snapping 3 colorful workflow blocks together |
| `doubao` | Mascot | Doubao | ByteDance Doubao | `#1E37FC` vibrant blue beret & soft cream bun companion cycling lively chat expressions |
| `gemini` | Symbol | Gemini | Google Gemini | Latest Google Blue/Red/Yellow/Green gradient 4-point spark + `Nano Banana` sleep Easter egg |
| `chatgpt` | Symbol | ChatGPT | OpenAI ChatGPT | Pure `#0F0F0F` & `#FAFAFA` monochrome Blossom (no legacy green), morphing into Sky Voice Orb |
| `grok_build` | Symbol | Grok Build | Grok Build (ex-Cursor) | Nov 2026 SpaceX rebrand isometric monochrome origami cube + `@Build` parallel layer spin |
| `grok` | Symbol | Grok | xAI Grok | Obsidian black-hole singularity ring crossed by a `45°` white accretion slash (distinct from `Grok Build`) |
| `qwen_logo` | Symbol | Qwen Emblem | Alibaba Qwen (Official) | Official `#615CED` hexagonal interwoven geometric brand emblem rotating in clockwise harmony |
| `minimax` | Symbol | MiniMax Wave | MiniMax (Official) | Rebranded abstract 5-bar neon spectrum waveform mark (no conch shell) |
| `kimi` | Symbol | Kimi | Moonshot Kimi | Pure `K` building-block monogram tile paired with Kimi's sky-blue long-context beacon dot |
| `perplexity` | Symbol | Perplexity | Perplexity AI | Pure `#20B8CD` turquoise 8-point isometric folded-book compass flipping facets |

## Desktop App & Standalone Installation

- **macOS Native GUI & Menu-Bar App (Zero Dependencies)**:
  ```bash
  open ./PixCape.app
  # Or switch/restore via the bundled CLI:
  ./PixCape.app/Contents/MacOS/pixcape-cli apply qwen_capy 40
  ./PixCape.app/Contents/MacOS/pixcape-cli restore
  ./PixCape.app/Contents/MacOS/pixcape-cli list
  ```
- **Tauri v2 Cross-Platform App (Windows / macOS / Linux)**:
  ```bash
  cd src-tauri && cargo tauri build
  ```
- **Windows 10/11 Standalone**: Right-click `dist/windows/PixCape-<id>/install.inf` -> **Install**, or run `powershell -ExecutionPolicy Bypass -File .\scripts\install-windows.ps1 -Mascot clawd`.
- **macOS Mousecape `.cape`**: `./scripts/install-macos.sh all`
- **Linux X11 & Wayland**: `./scripts/install-linux.sh clawd` (or `all`)
- **Web CSS**: Link `dist/web/pixcape.css` and set `<body data-pixcape="clawd">`.

## Build Everything from Source

```bash
pip install Pillow
make all
```

## License & Disclaimer

Released under the [MIT License](./LICENSE). PixCape is an independent open-source cursor platform and fan tribute project, not affiliated with or endorsed by any referenced organizations; all trademarks belong to their respective owners.
