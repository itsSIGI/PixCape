# PixCape

简体中文 | [English](./README.en.md)

**PixCape** 是一款开源跨平台动态鼠标指针主题中心与像素自定义工坊应用，采用通用桌面切换引擎加可扩展主题包分层架构。

应用内置两大官方像素主题包，合计 **42 款跨平台动态指针主题、2,856 帧双倍率手绘像素精灵**：
1. **`热门萌宠与潮玩包`（20 款）**：吉伊卡哇家族八小只全员（吉伊、小八、乌萨奇、飞鼠小桃、栗子馒头、海獭勇者、狮萨、古本屋）、暹罗厘普家族四荤一素全员（暹罗厘普、比格多栋、兔子秀珍、胡萝卜张田中、鹈鹕小河），以及水豚噜噜、赞萌露比 Loopy、黄油小熊、小熊虫、月薪猫、线条小狗双狗贴贴、拉布布 Labubu；
2. **`AI & Agents 首发包`（22 款）**：14 款知名 AI 官方吉祥物与拟人形象，加 8 款 2026 最新极简品牌动态几何符号。

全部序列帧基于原生 `64×64` 高密像素网格与 `32×32` 经典像素双倍率构建，内置 `1px` 深墨结构线与 `1px` 亮白反差光晕，在纯黑终端与纯白文档上均清晰锐利。

本项目同时提供：
- **跨平台桌面主题切换、全局交互特效与双通道自动更新引擎**：含零第三方依赖的原生 macOS 桌面与顶部菜单栏应用 [`PixCape.app`](./PixCape.app)（直接驱动 `CoreGraphics` 注入 36 项系统光标槽位、一键无损还原原厂默认，后台驻留时提供**全桌面真实点击脉冲形变、无遮挡像素星火爆点与 4 秒静止自动打盹特效**，并支持**云端新主题包 2 秒免重装热同步与客户端应用内原地自更新**），以及基于 **`Tauri v2` (Rust + Web UI)** 的 Windows / macOS (`universal.dmg`) / Linux 三端桌面工程 [`src-tauri/`](./src-tauri/)；
- **多主题包管理与自定义 PNG 像素工坊**：支持按主题包筛选检视全套 16 态逐帧显微镜，支持导入任意本地透明 PNG 自动生成双层反差护边、校准 `(x, y)` 点击靶心并直接应用到系统；
- **全平台独立安装包**：预编译 **Windows 10/11 (`.ani` / `.cur` + `install.inf`)**、**macOS (`.cape`)**、**Linux (X11 / Wayland `Xcursor`)** 与 **Web CSS (`pixcape.css`)**，并附带在线交互工作台 [`index.html`](./index.html)。

## 主题包一：`热门萌宠与潮玩包`（20 款顶流家族 IP）

![PixCape 热门萌宠与潮玩包 20 款实时动态预览](./design-sheets/00-trendy-animated-showcase.gif)

![PixCape 热门萌宠与潮玩包 20 款全家福总览](./design-sheets/00-trendy-ip-pack-overview.png)

| ID | 名称 | 归属 IP | 分类 | 核心像素特征与动态交互 |
|---|---|---|---|---|
| `chiikawa` | Chiikawa（吉伊） | 吉伊卡哇 | 吉伊卡哇八小只 | `1.4` 头身顺滑圆糯米团比例配小巧圆熊耳、双高光圆眼与高位 `ω` 嘴，悬停竖直双叉棒点按 |
| `hachiware` | Hachiware（小八） | 吉伊卡哇 | 吉伊卡哇八小只 | 头顶连通天蓝宽猫耳与圆拱八字分缝刘海配小粉舌猫笑，悬停纯白粉垫猫爪轻拍，繁忙弹唱音符 |
| `usagi` | Usagi（乌萨奇） | 吉伊卡哇 | 吉伊卡哇八小只 | 浅香草奶白 `1.4` 头身配窄距修长竖兔耳与酒窝坏笑，悬停橙黄圆头讨伐棍，休眠抱大饭团 |
| `momonga` | Momonga（飞鼠小桃） | 吉伊卡哇 | 吉伊卡哇八小只 | 两眼间浅蓝毛斑、内蓝折线圆耳、双侧炸毛与双眼皮大圆眼配背后蓬松大蓝尾，点击抬手装可爱讨夸，悬停饱满水蜜桃 |
| `kurimanju` | Kurimanju（栗子馒头） | 吉伊卡哇 | 吉伊卡哇八小只 | 烤栗子深棕圆顶覆盖上半头配下缘小圆耳，悬停泡沫生啤杯，按下与繁忙还原挤眼 `> <` 微醺哈啊脸 |
| `rakko` | Rakko（海獭勇者） | 吉伊卡哇 | 吉伊卡哇八小只 | 浅燕麦奶油海獭脸配额头十字勇者疤、白色披风与背负斜剑，悬停金色护手圣剑，繁忙偷吃草莓芭菲冒粉心 |
| `shisa` | Shisa（狮萨） | 吉伊卡哇 | 吉伊卡哇八小只 | 橘棕卷曲鬃毛分列两侧配粗浓上扬橙棕大眉与元气开心笑口，悬停竹筷挑起郎拉面面条 |
| `furuhonya` | Furuhonya（古本屋） | 吉伊卡哇 | 吉伊卡哇八小只 | 温柔暖粉糯米脸头戴珊瑚粉双开钳 V 口螃蟹发箍，悬停展开夹红书签的薄荷绿古书卷 |
| `lipu` | Siamese Lipu（暹罗厘普） | 暹罗厘普家族 | 暹罗厘普四荤一素 | 米白梯形猫头配挖煤黑脸大白眼斜眉，悬停由黑眼圈胡萝卜张田中直立探头点按，繁忙双人高频蹦迪 |
| `duodong` | Beagle Duodong（比格多栋） | 暹罗厘普家族 | 暹罗厘普四荤一素 | 暖棕宽肩大垂耳配半圆下眶斜切上睑与右上斜瞥黑眼仁坏笑，悬停竖卡通大肉骨头，繁忙甩耳狂飙 |
| `xiuzhen` | Rabbit Xiuzhen（兔子秀珍） | 暹罗厘普家族 | 暹罗厘普四荤一素 | 粉嫩竖长兔耳配外翘睫毛双高光大黑眼与 `∞` 鼓腮双颊兔子嘴，胡萝卜导向，悬停粉切黑尖刺爱心锤 |
| `tianzhong` | Zhang Tianzhong（胡萝卜张田中） | 暹罗厘普家族 | 暹罗厘普四荤一素 | 平顶锥形橙红胡萝卜配三簇绿叶冠、纤细火柴棍黑手脚与黑眼圈厌世眯眼，悬停续命冰美式，休眠躺平灵魂出窍 |
| `xiaohe` | Pelican Xiaohe（鹈鹕小河） | 暹罗厘普家族 | 暹罗厘普四荤一素 | 纯白侧颜鸟头与曲颈配超大金黄圆头鹈鹕大嘴喉囊，悬停追逐小蓝鱼，按下与繁忙巨嘴大张一口吞粉心 |
| `lulu_capy` | Capybara Lulu（水豚噜噜） | 水豚噜噜 | 治愈萌宠 IP | 明亮奶黄头身顶饱满蜜橘配宽大橙黄吻部，悬停翠叶小蜜橘尖点按，繁忙泡温泉，休眠冒鼻涕泡 |
| `loopy` | Zanmang Loopy（赞萌露比） | Loopy | 顶流女明星 IP | 柔雾浅粉梨形下腮配纤细呆毛、小豆眼大紫鼻与单颗白门牙，悬停挥粉色爱心应援仙女棒 |
| `butterbear` | Butterbear（黄油小熊） | Butterbear | 烘焙甜心 IP | 蜂蜜黄油毛绒脸配圆亮深棕眼与白底薄荷绿围兜，悬停银质甜品叉挑金黄黄油块，繁忙跳爱心摇摆舞 |
| `bearisbug` | BearisBug（小熊虫） | 小熊虫 | 打工人嘴替 IP | 奶油鹅黄宽扁圆熊脸配双耳间三尖橘棕小皇冠、圆豆眼椭圆黑熊鼻与肚皮柔棕短爪，悬停举投降小粉旗 |
| `salary_cat` | Salary Cat（月薪猫） | 月薪喵 | 热门表情包 IP | 灰褐炸毛三角腮帮配纯白倒 V 脸与双竖条天蓝胶囊眼，悬停竖发薪金黄小鱼干，繁忙还原捏鼻散味舞 |
| `maltese_dog` | Maltese & Golden（线条小狗） | 线条小狗 | 情侣萌宠 IP | 矮胖宽腮团子身配头顶两角短圆外翘小狗软耳与 `• ω •` 简笔笑脸，悬停递五瓣小黄花，繁忙双狗贴贴 |
| `labubu` | Labubu（拉布布） | THE MONSTERS | 潮玩顶流 IP | 高耸分叉尖耳与深棕锯齿毛边头套裹宽脸锯齿白牙笑，悬停伸棕色毛绒桃粉精灵尖爪手指 |

![阵营 F：吉伊卡哇家族八小只全员](./design-sheets/group-F-chiikawa_family.png)
![阵营 G：暹罗厘普家族四荤一素全员](./design-sheets/group-G-lipu_family.png)
![阵营 H：热门萌宠、打工人嘴替与潮玩顶流](./design-sheets/group-H-meme_pop.png)

## 主题包二：`AI & Agents 首发包`（22 款双系列）

![PixCape 首发 AI & Agents 主题包 22 款实时动态预览](./design-sheets/00-animated-showcase.gif)

![PixCape 首发 AI & Agents 主题包 22 款全家福总览](./design-sheets/00-ai-mascot-pack-overview.png)

### 系列一：萌宠与拟人系列（14 款）

| ID | 名称 | 归属产品 | 视觉类型 | 考据与动态交互特征 |
|---|---|---|---|---|
| `clawd` | Clawd（终端像素蟹） | Claude Code | 官方吉祥物 | 经典 `12×8` 宽距黑眼像素蟹，双螯点击脉冲，等待态横移蟹步闪星火 |
| `codex` | Codex Bot（CRT 终端机） | OpenAI Codex `/pet` | 官方桌宠 | OpenAI 官方桌面宠物，内置 `>_` 提示符面罩，等待态绿青代码瀑布刷屏 |
| `molty` | Molty（太空小龙虾） | OpenClaw | 官方吉祥物 | 双长须探路与分节虾尾弹射，双巨螯夹持拖拽，等待态蜕壳闪金光 |
| `copilot` | Copilot Pilot（护目镜领航员） | GitHub Copilot | 拟人形象 | 航空头盔配青色全息护目镜，等待态激光往返扫掠，休眠推镜待机 |
| `deepseek` | DeepSeek Whale（深海小蓝鲸） | DeepSeek | 官方动物 IP | 水滴尖端配蓝鲸摆尾游动曲线，按下气孔喷泉，等待态环状追尾潜泳 |
| `ollama` | Ollama（开源小羊驼） | Ollama Local | 官方动物 IP | 纯白绒毛羊驼，等待态连续吐彩色 Token，垂直拉伸时脖子可弹性拉长 |
| `huggy` | Huggy（开源抱抱脸） | Hugging Face | 官方吉祥物 | 标志性双小手交互，手背朝上指节内卷遮挡，等待态三球张量杂耍 |
| `lechat` | Le Chat（阶梯像素猫） | Mistral AI | 官方像素猫 | 忠于 Mistral 金橙红三色阶梯像素猫，猫爪肉垫点击，扑抓激光红点 |
| `qwen_capy` | Qwen Capy（千问卡皮巴拉） | Alibaba Qwen (社区 IP) | 社区水豚 IP | 通义千问开源社区佛系水豚，穿 `#615CED` 紫卫衣，休眠与推理头顶叠小橘子 |
| `hailuo` | Hailuo Shell（幻彩小海螺） | 海螺视频 Hailuo Video | 海洋海螺 IP | 海螺视频专属海洋螺旋小海螺形象，等待态环绕胶片棱镜星光 |
| `glm` | GLM / Z.ai（清言气泡眼） | 智谱清言 / Z.ai | 拟人带眼图标 | `#3859FF` 智谱蓝对话气泡配多模态灵动白眼，等待态触发 AutoGLM 触控环 |
| `yuanbao` | Yuanbao（绿白小元宝） | 腾讯元宝 | 官方带眼新标 | 同步腾讯元宝焕新绿白配色与眨眼微笑双眸，等待态如不倒翁轻摇推理 |
| `coze` | Coze Bot（扣子幽灵机） | 扣子 Coze | 官方机器人 IP | 扣子官方蓝紫粉渐变电脑幽灵小机器人，等待态自动拼装三色工作流积木 |
| `doubao` | Doubao（软萌小豆包） | 字节豆包 | 国民拟人助手 | `#1E37FC` 活力蓝耳机帽配软萌弹性豆包团，等待态切换互动微表情 |

### 系列二：极简品牌几何系列（8 款）

| ID | 名称 | 归属产品 | 视觉类型 | 考据与动态交互特征 |
|---|---|---|---|---|
| `gemini` | Gemini（四原色星芒） | Google Gemini | 2026 四色新标 | Google 蓝、红、黄、绿四原色无缝流光四芒星，休眠态藏 `Nano Banana` 香蕉彩蛋 |
| `chatgpt` | ChatGPT（黑白花结与语音球） | OpenAI ChatGPT | 2026 黑白重塑 | 采用 `#0F0F0F` 纯黑白六瓣花结，按下与等待态化为蓝天水彩语音球 |
| `grok_build` | Grok Build（等轴几何立方） | Grok Build (原 Cursor) | 2026.11 更名新版 | 延续黑白等轴折纸立方，融入 `@Build` 并行切层旋转 |
| `grok` | Grok（黑洞斜切视界） | xAI Grok | 极简品牌符号 | 纯粹黑曜奇点圆环配 `45°` 银白斜切吸积盘光刃，与 `Grok Build` 独立区分 |
| `qwen_logo` | Qwen Emblem（千问紫晶纹章） | 通义千问 (官方主标) | 官方正式主标 | 通义千问 App 与官网 `#615CED` 紫色六角交织几何纹章，星环顺时针流转 |
| `minimax` | MiniMax Wave（霓虹律动声波） | MiniMax (通用主品牌) | 官方正式主标 | MiniMax 抽象五柱几何声波主标（无海螺外壳），橙红品红紫黄频谱律动 |
| `kimi` | Kimi（天青 K 积木） | Moonshot Kimi | 极简品牌符号 | Kimi 官方 `K` 字几何积木与天青圆点长文本行扫描动效 |
| `perplexity` | Perplexity（青碧书页星盘） | Perplexity AI | 极简品牌符号 | `#20B8CD` 纯粹八角立体折页星盘，等待态扇面左右翻页并闪烁引用信标 |

## 系统光标机制与 macOS 全局动态特效说明

1. **系统内置 15 类按需光标槽位**：常规箭头、手型链接、文本工字、抓手、准星、水平/垂直/对角拉伸、禁区阻断，以及**全局繁忙（`wait`）、后台思考（`progress`）、帮助探询（`help`）**均直接写入系统底层光标表。其中 `wait` 用于替代 macOS 原厂彩色旋转沙滩球（仅在某个应用主线程无响应卡顿超过 2 秒时由系统自动唤出），`progress` 与 `help` 由前台原生应用按需调用；可在客户端右侧 **「真机光标自检」** 面板直接滑动验证或一键触发 2.4 秒真机预览。
2. **全局点击爆点与 4 秒静止打盹守护引擎（macOS）**：操作系统原生光标表本身不存在“鼠标按下瞬间”与“静止超时打盹”槽位。当 `PixCape` 在后台或顶部菜单栏驻留时（零辅助功能权限），会自动监听全局点击与闲置计时：在桌面任意位置左键点击即刻切换 `click` 按下形变并迸发无遮挡穿透像素粒子，鼠标停驻满 4 秒自动切入角色专属 `sleep` 打盹动画，移动鼠标瞬间唤醒。顶栏与菜单栏均可随时一键开关 `全局特效`。

## 桌面应用与跨平台安装指南

### 1. 桌面端一键切换应用（推荐）

- **macOS 原生桌面与顶部菜单栏应用（通用安装包）**：
  在 GitHub Releases 下载单一通用包 `PixCape_x.y.z_universal.dmg`（同时支持 Apple Silicon 与 Intel Mac），或直接运行仓库内的 [`PixCape.app`](./PixCape.app)：
  ```bash
  open ./PixCape.app
  ```
  > **macOS 首次从浏览器下载打不开说明**：因开源发行版未做付费 Apple 公证签名，经 Chrome 或 Safari 下载的 `.dmg` 拖入应用程序后若提示“已损坏，无法打开”，在终端执行一次去除下载隔离属性即可正常打开：
  > ```bash
  > xattr -cr /Applications/PixCape.app
  > ```
  也可通过内置命令行工具直接切换任意 42 款主题或还原原厂：
  ```bash
  ./PixCape.app/Contents/MacOS/pixcape-cli apply chiikawa 40
  ./PixCape.app/Contents/MacOS/pixcape-cli apply momonga 40
  ./PixCape.app/Contents/MacOS/pixcape-cli apply tianzhong 40
  ./PixCape.app/Contents/MacOS/pixcape-cli restore
  ./PixCape.app/Contents/MacOS/pixcape-cli list
  ```
- **Tauri v2 跨平台构建（Windows `.msi/.exe` · macOS `universal.dmg` · Linux `.AppImage/.deb`）**：
  ```bash
  cd src-tauri && cargo tauri build
  ```

### 2. 独立系统指针包安装

以下示例中的 `chiikawa` 可替换为上表中的任意 42 款主题 ID（如 `momonga`、`kurimanju`、`xiuzhen`、`tianzhong`、`xiaohe`、`loopy`、`bearisbug`、`clawd`、`gemini` 等）：

- **Windows 10 / 11**：右键 `dist/windows/PixCape-chiikawa/install.inf` 选择 **安装（Install）**，或执行 PowerShell 热刷新脚本：
  ```powershell
  powershell -ExecutionPolicy Bypass -File .\scripts\install-windows.ps1 -Mascot chiikawa
  ```
- **macOS (Mousecape `.cape`)**：可执行 `./scripts/install-macos.sh all` 导入 `dist/macos/` 下的 42 款 `.cape` 包。
- **Linux (X11 / Wayland / GNOME / KDE / Hyprland)**：
  ```bash
  ./scripts/install-linux.sh chiikawa   # 或 all
  ```
- **Web 网页集成**：
  ```html
  <link rel="stylesheet" href="dist/web/pixcape.css" />
  <body data-pixcape="chiikawa"></body>
  ```

## 从源码完整构建

```bash
pip install Pillow
make all
```

## 开源协议与商标声明

本项目的桌面切换器代码、构建脚本与手绘 `32×32` 像素精灵资产基于 [MIT License](./LICENSE) 开源。PixCape 为独立的开源桌面个性化工具与粉丝社区像素创作，与内置主题包所涉及的各产品、角色版权方及公司无官方关联；相关产品名称、角色形象与商标归各自权利人所有，仅限个人桌面美化与非商业交流学习使用。
