# PixCape

[简体中文](./README.md) | English

**PixCape** is an open-source, cross-platform dynamic mouse cursor theme manager and pixel cursor workshop built on a universal multi-pack architecture.

PixCape ships with **2 built-in pixel cursor packs totaling 42 animated themes and 2,856 dual-resolution handcrafted sprite frames**:
1. **`Trendy Cute & Pop IP Pack` (`20` themes)**: Complete Chiikawa 8-character golden cast (Chiikawa, Hachiware, Usagi, Momonga, Kurimanju, Rakko, Shisa, Furuhonya), complete Siamese Lipu 5-character family cast (Siamese Lipu, Beagle Duodong, Rabbit Xiuzhen, Carrot Zhang Tianzhong, Pelican Xiaohe), plus Capybara Lulu, Zanmang Loopy, Butterbear, BearisBug, Salary Cat, Maltese & Golden Puppies, and Labubu.
2. **`AI & Agents Starter Pack` (`22` themes)**: 14 official AI mascots & personas plus 8 verified late-2026 minimalist kinetic brand symbols.

Every frame is handcrafted on native `64x64` high-density and `32x32` classic pixel grids with a dual-contrast outline (`1px` deep ink `#12151C` + `1px` bright white halo `#FFFFFF`) for crisp visibility across dark terminals and white documents.

PixCape ships as both:
- **A Cross-Platform Desktop Switcher, Live Interactive FX Engine & Dual-Channel Auto-Updater**: Includes a zero-dependency native macOS GUI + Top Menu Bar app ([`PixCape.app`](./PixCape.app)) powered by `CoreGraphics` for instant global switching across 36 macOS cursor identifiers, 1-click lossless factory restoration, a zero-permission **macOS Live FX Daemon** (system-wide click deformation, click-through pixel spark bursts, and 4-second idle AFK sleep animations), and **2-second OTA cloud theme hot-sync + quarantine-free in-app self-updates**, alongside a **`Tauri v2` (Rust + Web UI)** multi-OS project in [`src-tauri/`](./src-tauri/).
- **Standalone OS Cursor Packages**: Prebuilt packages in [`dist/`](./dist/) for **Windows 10/11 (`.ani` / `.cur` + `install.inf`)**, **macOS (`.cape`)**, **Linux (X11 & Wayland `Xcursor`)**, and **Web CSS (`pixcape.css`)**, plus an interactive web studio in [`index.html`](./index.html).

## Pack 1: `Trendy Cute & Pop IP Pack` (20 Themes)

![Trendy Cute & Pop IP Pack Animated Preview](./design-sheets/00-trendy-animated-showcase.gif)

![Trendy Cute & Pop IP Pack Overview](./design-sheets/00-trendy-ip-pack-overview.png)

| ID | Name | IP / Series | Highlights |
|---|---|---|---|
| `chiikawa` | Chiikawa | Chiikawa (8 Cast) | Smooth `1.4`-head-tall mochi ball with tiny high round bear ears, dual-catchlight eyes & upright Sasumata link hover |
| `hachiware` | Hachiware | Chiikawa (8 Cast) | Connected blue top cat-ear cap & rounded `八` forehead arch with open pink cat-tongue smile & padded cat-paw link hover |
| `usagi` | Usagi | Chiikawa (8 Cast) | Soft pale vanilla-cream `1.4`-head-tall mochi rabbit with slender upright ears, yellow battle-baton link hover & onigiri sleep |
| `momonga` | Momonga | Chiikawa (8 Cast) | Fluffy white cheeks with giant ice-blue squirrel tail, sparkling big eyes, begging paws + tiny fang & juicy pink peach link hover |
| `kurimanju` | Kurimanju | Chiikawa (8 Cast) | Deep roasted chestnut-brown dome top with tiny cream side ears, frothy beer mug link hover & `> <` post-drink `"Haa~"` face |
| `rakko` | Rakko | Chiikawa (8 Cast) | Oatmeal otter warrior with forehead cross scar, white cape & back sword, golden hero-sword link hover & secret strawberry parfait busy loop |
| `shisa` | Shisa | Chiikawa (8 Cast) | Curly orange-brown side lion-dog mane, bold sculpted V-eyebrows, energetic smile & bamboo chopsticks lifting Ro-ramen link hover |
| `furuhonya` | Furuhonya | Chiikawa (8 Cast) | Warm cream-blush face wearing coral-pink dual V-notched crab-pincer headband, open mint vintage book with red bookmark link hover |
| `lipu` | Siamese Lipu | Siamese Lipu Family (5 Cast) | Dark-mask big-white-eye Siamese cat, upright depressed Carrot Zhang Tianzhong link-hover pointer & duo bounce |
| `duodong` | Beagle Duodong | Siamese Lipu Family (5 Cast) | Wide-shouldered floppy beagle ears, U-shaped white eyes with slanted lids & upper-right side-eye smirk, dog-bone link hover |
| `xiuzhen` | Rabbit Xiuzhen | Siamese Lipu Family (5 Cast) | Pink upright bunny ears, outer-lashed starry black eyes & `∞` puffy bunny cheeks, carrot dart & spiked pink heart-mace link hover |
| `tianzhong` | Zhang Tianzhong | Siamese Lipu Family (5 Cast) | Flat-topped tapered orange carrot with 3-lobe leaf crown, `2px` stick limbs, weary eye-bags, iced-americano link hover & out-of-body soul sleep |
| `xiaohe` | Pelican Xiaohe | Siamese Lipu Family (5 Cast) | Pure white side-profile head/neck with huge golden pelican bill & throat pouch, sky-blue fish link hover & giant heart-gulp click |
| `lulu_capy` | Capybara Lulu | Capybara Lulu | Butter-yellow body with top orange tangerine & wide orange snout, leafy tangerine link hover & hot-spring bath |
| `loopy` | Zanmang Loopy | Loopy | Pastel-pink pear cheeks, wispy hair sprout, tiny eyes & big plum nose, pink idol heart-lightstick link hover |
| `butterbear` | Butterbear | Butterbear | Honey-butter plush bear with white/mint cafe bib, silver dessert fork + melting butter cube link hover |
| `bearisbug` | BearisBug | BearisBug | Wide creamy-yellow baby-bear face, 3-point coral crown between ears, oval black bear nose & pink surrender-flag link hover |
| `salary_cat` | Salary Cat | Salary Cat | Spiky taupe cheek-ruffs & dual vertical blue pill-bar eyes, golden dried-fish link hover & nose-pinch breeze dance |
| `maltese_dog` | Maltese & Golden | Maltese Puppy | Squat wide-cheeked white dumpling puppy with short corner ears & `• ω •` face, 5-petal yellow flower link hover & Golden snuggle |
| `labubu` | Labubu | THE MONSTERS | Jagged dark-brown hood & wide serrated toothy grin, furry monster pointed-claw finger link hover |

## Pack 2: `AI & Agents Starter Pack` (22 Dual-Series Themes)

![AI & Agents Pack Animated Preview](./design-sheets/00-animated-showcase.gif)

![AI & Agents Starter Pack Overview](./design-sheets/00-ai-mascot-pack-overview.png)

## Desktop App & Standalone Installation

- **macOS Desktop & Menu-Bar App (Single Universal `.dmg` for Apple Silicon & Intel)**:
  Download `PixCape_x.y.z_universal.dmg` from [GitHub Releases](https://github.com/itsSIGI/PixCape/releases) (if macOS Gatekeeper reports *"damaged"* on an unsigned browser download, run `xattr -cr /Applications/PixCape.app` once), or launch the bundled local build:
  ```bash
  open ./PixCape.app
  ./PixCape.app/Contents/MacOS/pixcape-cli apply chiikawa 40
  ./PixCape.app/Contents/MacOS/pixcape-cli restore
  ```
- **Windows 10/11 Standalone**: Right-click `dist/windows/PixCape-<id>/install.inf` and choose **Install**, or run `powershell -ExecutionPolicy Bypass -File .\scripts\install-windows.ps1 -Mascot chiikawa`.
- **Linux X11 & Wayland**: `./scripts/install-linux.sh chiikawa` (or `all`)
- **Web CSS**: Link `dist/web/pixcape.css` and set `<body data-pixcape="chiikawa">`.

## License & Disclaimer

Released under the [MIT License](./LICENSE). PixCape is an independent open-source cursor platform and fan tribute pixel-art project, not affiliated with or endorsed by any referenced brands or character copyright holders; all trademarks and characters belong to their respective owners for personal non-commercial desktop customization only.
