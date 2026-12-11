# PixCape（披风指针）

简体中文 | [English](./README.en.md)

**PixCape（披风指针）** 是一款开源跨平台动态鼠标指针主题中心与像素自定义工坊应用。名字取自 `Pix`（像素精灵）与 `Cape`（致敬 macOS 开源指针传统，给鼠标披上不同 IP 角色的动态战袍），采用**「通用桌面切换平台 + 可扩展主题包（Theme Packs）」**分层架构。

应用首发内置 **`AI & Agents 首发主题包`（共 22 款知名 AI 官方吉祥物与 2026 最新极简品牌动态符号，`1,496` 帧双倍率手绘像素精灵）**，同时预留游戏街机、动漫潮玩、复古系统与用户自定义 PNG 主题包扩展能力。全部序列帧基于原生 `32×32` 网格与 `64×64` Retina 双倍率构建，内置 `1px` 深墨结构线与 `1px` 亮白反差光晕，在纯黑终端与纯白文档上均清晰锐利。

本项目同时提供：
- **跨平台桌面主题切换应用**：含开箱即用的原生 macOS 桌面与顶部菜单栏应用 [`PixCape.app`](./PixCape.app)（直接驱动 `CoreGraphics` 全局热切换与一键无损还原原厂默认，无需安装第三方 Mousecape），以及基于 **`Tauri v2` (Rust + Web UI)** 的 Windows / macOS / Linux 三端桌面工程 [`src-tauri/`](./src-tauri/) 与 GitHub Actions 自动发版流水线；
- **多主题包（Multi-Pack）架构与自定义 PNG 工坊**：支持按主题包合集管理指针，支持导入任意本地透明 PNG 自动生成 `1px` 墨线 + `1px` 白光晕双层防吞边描边，可视化校准 `(x, y)` 点击靶心并直接应用到系统；
- **全平台独立安装包**：预编译 **Windows 10/11 (`.ani` / `.cur` + `install.inf`)**、**macOS (`.cape`)**、**Linux (X11 / Wayland `Xcursor`)** 与 **Web CSS (`pixcape.css`)**，并附带可直接部署 GitHub Pages 的在线试玩靶场 [`index.html`](./index.html)。

![PixCape 首发 AI & Agents 主题包 22 款实时动态预览](./design-sheets/00-animated-showcase.gif)

![PixCape 首发 AI & Agents 主题包 22 款全家福总览](./design-sheets/00-ai-mascot-pack-overview.png)

## 首发内置合集：`AI & Agents 首发包`（22 款双系列）

严格对齐截至 **2026 年底** 的真实品牌视觉与官方 IP 考据，划分为 **「萌宠与拟人系列（14 款）」** 与 **「极简品牌几何系列（8 款，绝不强加虚构卡通五官）」**，并将具备双重视觉资产的产品拆分为独立主题：

### 系列一：萌宠与拟人系列（14 款）

| ID | 名称 | 归属产品 | 视觉类型 | 考据与动态交互特征 |
|---|---|---|---|---|
| `clawd` | Clawd（终端像素蟹） | Claude Code | 官方吉祥物 | 经典 `12×8` 宽距黑眼像素蟹，双螯点击脉冲，等待态横移蟹步闪 `*` 星火 |
| `codex` | Codex Bot（CRT 终端机） | OpenAI Codex `/pet` | 官方桌宠 | OpenAI 官方桌面宠物，内置 `>_` 提示符面罩，等待态绿青代码瀑布刷屏 |
| `molty` | Molty（太空小龙虾） | OpenClaw | 官方吉祥物 | 双长须探路与分节虾尾弹射，双巨螯夹持拖拽，等待态蜕壳闪金光 |
| `copilot` | Copilot Pilot（护目镜领航员） | GitHub Copilot | 拟人形象 | 航空头盔配青色全息护目镜，等待态激光往返扫掠，休眠推镜待机 |
| `deepseek` | DeepSeek Whale（深海小蓝鲸） | DeepSeek | 官方动物 IP | 水滴尖端配蓝鲸摆尾游动曲线，按下气孔喷泉，等待态环状追尾潜泳 |
| `ollama` | Ollama（开源小羊驼） | Ollama Local | 官方动物 IP | 纯白绒毛羊驼，等待态连续吐彩色 Token，垂直拉伸时脖子可弹性拉长 |
| `huggy` | Huggy（开源抱抱脸） | Hugging Face | 官方吉祥物 | 标志性双小手交互，手背朝上指节内卷遮挡，等待态三球张量杂耍 |
| `lechat` | Le Chat（阶梯像素猫） | Mistral AI | 官方像素猫 | 忠于 Mistral 金橙红三色阶梯像素猫，猫爪肉垫点击，扑抓激光红点 |
| `qwen_capy` | Qwen Capy（千问卡皮巴拉） | Alibaba Qwen (社区 IP) | 社区水豚 IP | 通义千问开源社区标志性佛系水豚，穿 `#615CED` 紫卫衣，休眠与推理头顶叠小橘子 |
| `hailuo` | Hailuo Shell（幻彩小海螺） | 海螺视频 Hailuo Video | 海洋海螺 IP | 海螺视频专属海洋螺旋小海螺形象，等待态环绕胶片帧与橙品红音浪 |
| `glm` | GLM / Z.ai（清言气泡眼） | 智谱清言 / Z.ai | 拟人带眼图标 | `#3859FF` 智谱蓝对话气泡配多模态灵动白眼，等待态触发 AutoGLM 触控环与 `Z` 脉冲 |
| `yuanbao` | Yuanbao（绿白小元宝） | 腾讯元宝 | 官方带眼新标 | 同步腾讯元宝焕新纯粹绿白配色与眨眼微笑双眸，等待态如不倒翁轻摇推理 |
| `coze` | Coze Bot（扣子幽灵机） | 扣子 Coze | 官方机器人 IP | 扣子官方蓝紫粉渐变电脑幽灵小机器人，等待态自动拼装三色工作流积木节点 |
| `doubao` | Doubao（软萌小豆包） | 字节豆包 | 国民拟人助手 | `#1E37FC` 活力蓝耳机帽配软萌弹性豆包团，等待态切换互动微表情 |

### 系列二：极简品牌几何系列（8 款）

| ID | 名称 | 归属产品 | 视觉类型 | 考据与动态交互特征 |
|---|---|---|---|---|
| `gemini` | Gemini（四原色星芒） | Google Gemini | 2026 四色新标 | Google 蓝、红、黄、绿四原色无缝流光四芒星，休眠态藏 `Nano Banana` 香蕉彩蛋 |
| `chatgpt` | ChatGPT（黑白花结与语音球） | OpenAI ChatGPT | 2026 黑白重塑 | 摒弃早期绿底，采用 `#0F0F0F` 纯黑白六瓣花结，按下与等待态化为蓝天水彩语音球 |
| `grok_build` | Grok Build（等轴几何立方） | Grok Build (原 Cursor) | 2026.11 更名新版 | SpaceX 收购更名 `Grok Build` 后延续黑白等轴折纸立方，融入 `@Build` 并行切层旋转 |
| `grok` | Grok（黑洞斜切视界） | xAI Grok | 极简品牌符号 | 纯粹黑曜奇点圆环配 `45°` 银白斜切吸积盘光刃，与 `Grok Build` 独立区分 |
| `qwen_logo` | Qwen Emblem（千问紫晶纹章） | 通义千问 (官方主标) | 官方正式主标 | 通义千问 App 与官网 `#615CED` 紫色六角交织几何纹章，多维星环顺时针呼吸流转 |
| `minimax` | MiniMax Wave（霓虹律动声波） | MiniMax (通用主品牌) | 官方正式主标 | MiniMax 统一更名后的抽象五柱几何声波主标（无海螺外壳），橙红品红紫黄频谱律动 |
| `kimi` | Kimi（天青 K 积木） | Moonshot Kimi | 极简品牌符号 | Kimi 官方 `K` 字几何积木与天青圆点长文本行扫描动效 |
| `perplexity` | Perplexity（青碧书页星盘） | Perplexity AI | 极简品牌符号 | `#20B8CD` 纯粹八角立体折页星盘，等待态扇面左右翻页并闪烁引用信标 |

### 五大阵营宽屏设定图

![阵营 A：编程与终端智能体吉祥物](./design-sheets/group-A-coding.png)
![阵营 B：全球开源模型官方吉祥物](./design-sheets/group-B-opensource.png)
![阵营 C：国产大模型萌宠与拟人 IP](./design-sheets/group-C-domestic_ip.png)
![阵营 D：国际旗舰 2026 极简品牌符号](./design-sheets/group-D-frontier_vi.png)
![阵营 E：国产与搜索极简品牌几何标](./design-sheets/group-E-modern_vi.png)

> 全部 22 款主题的单角色 16 态逐帧拆解设定图位于 [`design-sheets/`](./design-sheets/) 目录（`01-clawd-design-sheet.png` 至 `22-perplexity-design-sheet.png`）。

## 桌面应用与跨平台安装指南

### 1. 桌面端一键切换应用（推荐）

- **macOS 原生桌面与顶部菜单栏应用（零第三方依赖）**：
  直接运行本仓库已编译签名的 [`PixCape.app`](./PixCape.app)：
  ```bash
  open ./PixCape.app
  ```
  启动后同时驻留 macOS 顶部状态栏菜单，支持在任意桌面空间一键切换内置与自定义主题、调整 `32pt / 40pt / 48pt` 指针尺寸、导入自定义 PNG 图标，以及**一键无损恢复 macOS 原厂默认指针**（首次应用前自动将当前 Mac 原厂多倍率光标备份至 `~/Library/Application Support/PixCape/factory-backup/`）。
  也可通过内置命令行工具直接控制：
  ```bash
  ./PixCape.app/Contents/MacOS/pixcape-cli apply qwen_capy 40
  ./PixCape.app/Contents/MacOS/pixcape-cli restore
  ./PixCape.app/Contents/MacOS/pixcape-cli list
  ```
- **Tauri v2 跨平台构建（Windows `.msi/.exe` · macOS `.dmg` · Linux `.AppImage/.deb`）**：
  已配置 [`src-tauri/`](./src-tauri/) 与 GitHub Actions 自动发版工作流 [`.github/workflows/release.yml`](./.github/workflows/release.yml)（推送 `v*` Tag 自动编译三端安装包）：
  ```bash
  cd src-tauri && cargo tauri build
  ```

### 2. 独立系统指针包安装

以下示例中的 `clawd` 可替换为上表中的任意主题 ID（如 `qwen_capy`、`qwen_logo`、`hailuo`、`minimax`、`glm`、`yuanbao`、`gemini`、`chatgpt`、`grok_build` 等）：

- **Windows 10 / 11**：右键 `dist/windows/PixCape-clawd/install.inf` 选择 **安装（Install）**，或执行 PowerShell 热刷新脚本：
  ```powershell
  powershell -ExecutionPolicy Bypass -File .\scripts\install-windows.ps1 -Mascot clawd
  ```
- **macOS (Mousecape `.cape`)**：如习惯使用 [Mousecape](https://github.com/alexzielenski/Mousecape)，可执行 `./scripts/install-macos.sh all` 导入 `dist/macos/` 下的 22 款 `.cape` 包。
- **Linux (X11 / Wayland / GNOME / KDE / Hyprland)**：
  ```bash
  ./scripts/install-linux.sh clawd   # 或 all
  ```
- **Web 网页集成**：
  ```html
  <link rel="stylesheet" href="dist/web/pixcape.css" />
  <body data-pixcape="clawd"></body>
  ```

## 如何扩展新的非 AI 主题包（游戏 / 动漫 / 复古像素）

PixCape 的 `sprites/manifest.json` 已采用 `packs` 多主题包结构：
1. **零代码快速制作**：在 `PixCape.app` 中打开 **「自定义工坊」**，上传任意透明 PNG（单帧或水平 4 帧条带），自动补齐双层反差描边并点击校准盘设定 Hotspot，即可一键加入 `我的自定义披风` 包或直接应用到系统；
2. **源码新增官方主题包**：在 `scripts/generate_cursor_pack.py` 的 `packs` 列表中注册新主题包 ID（如 `arcade_game` 或 `anime_pop`），为新增角色指定 `"pack": "arcade_game"` 后执行 `make all`，即自动生成 Windows `.ani`、macOS `.cape`、Linux `Xcursor`、Web CSS 与桌面端全套资产。

## 从源码完整构建

```bash
pip install Pillow
make all
```

## 开源协议与商标声明

本项目的桌面切换器代码、构建脚本与手绘 `32×32` 像素精灵资产基于 [MIT License](./LICENSE) 开源。PixCape 为独立的开源桌面个性化工具与社区致敬创作，与内置主题包所涉及的各产品及公司无官方关联；相关产品名称与商标归各自持有人所有。
