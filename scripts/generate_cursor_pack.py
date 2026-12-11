#!/usr/bin/env python3
"""
PixCape — Cross-Platform Dynamic Mouse Cursor Suite & Theme Pack Generator
Built-in Starter Pack (`ai_icons`):
- 22 AI Products (14 Official/Community Character Mascots + 8 Pure 2026 Latest Brand Kinetic Symbols)
- 17 OS/Ambient Cursor Roles × 4 Frames = 1,496 handcrafted 32×32 (1x) & 64×64 (2x Retina) frames
- Master All-22 Bento Overview Poster + 5 Ecosystem Widescreen Boards + 22 Individual Spec Sheets + Live All-22 GIF
"""

from __future__ import annotations
import base64
import io
import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from trendy_pixel_pack import downsample_64_to_32, render_trendy_64

ROOT_DIR = Path(__file__).resolve().parent.parent
SPRITE_DIR = ROOT_DIR / "sprites"
SHEET_DIR = ROOT_DIR / "design-sheets"
SPRITE_DIR.mkdir(parents=True, exist_ok=True)
SHEET_DIR.mkdir(parents=True, exist_ok=True)

INK = (18, 21, 28, 255)
HALO = (255, 255, 255, 238)
TRANSPARENT = (0, 0, 0, 0)


def hx(h: str, a: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def load_cjk_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = (
        [
            ("/System/Library/Fonts/Hiragino Sans GB.ttc", 1),
            ("/System/Library/Fonts/STHeiti Medium.ttc", 0),
            ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0),
        ]
        if bold
        else [
            ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0),
            ("/System/Library/Fonts/STHeiti Medium.ttc", 0),
        ]
    )
    for path, idx in candidates:
        try:
            return ImageFont.truetype(path, size, index=idx)
        except Exception:
            continue
    return ImageFont.load_default()


def load_mono_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        ("/System/Library/Fonts/Menlo.ttc", 1 if bold else 0),
        ("/System/Library/Fonts/SFNSMono.ttf", 0),
    ]
    for path, idx in candidates:
        try:
            return ImageFont.truetype(path, size, index=idx)
        except Exception:
            continue
    return load_cjk_font(size, bold)


# ---------------------------------------------------------------------------
# 20 Up-to-Date (Dec 2026) AI Mascots & Brand Kinetic Symbols (5 Groups × 4)
# ---------------------------------------------------------------------------

GROUPS = [
    {"id": "coding", "title": "A · 编程与终端智能体吉祥物", "en": "Coding & Terminal Agent Mascots"},
    {"id": "opensource", "title": "B · 全球开源模型官方吉祥物", "en": "Global Open-Source Official Mascots"},
    {"id": "domestic_ip", "title": "C · 国产大模型萌宠与拟人 IP", "en": "Domestic AI Mascots & Personas"},
    {"id": "frontier_vi", "title": "D · 国际旗舰 2026 极简品牌符号", "en": "Global Frontier 2026 Brand Symbols"},
    {"id": "modern_vi", "title": "E · 国产与搜索极简品牌几何标", "en": "Minimalist Geometric Brand Marks"},
    {"id": "chiikawa_family", "title": "F · 吉伊卡哇家族 · 八小只全员", "en": "Chiikawa Family · Complete 8-Character Cast"},
    {"id": "lipu_family", "title": "G · 暹罗厘普家族 · 四荤一素全员", "en": "Siamese Lipu Family · Complete 5-Character Cast"},
    {"id": "meme_pop", "title": "H · 热门萌宠 · 打工人嘴替与潮玩顶流", "en": "Viral Cute Pets, Office Memes & Designer Toys"},
]

MASCOTS = [
    # Group A: Coding & Terminal Agent Mascots
    {
        "id": "clawd",
        "series": "mascot",
        "group": "coding",
        "kind": "官方吉祥物",
        "name": "Clawd",
        "cn_name": "终端像素蟹",
        "product": "Claude Code",
        "accent": "#DA7758",
        "ui_light_accent": "#C25938",
        "palette": ["#DA7758", "#F29B7E", "#B35336", "#12151C", "#FBBF24"],
        "tagline": "还原 Claude Code 经典 12×8 宽距黑眼与四足小碎步，蟹螯尖端承担精准点击与钳夹拖拽。",
        "short_desc": "官方 12×8 宽距黑眼像素蟹，双螯点击夹持",
        "traits": ["蟹螯开合脉冲", "Thinking 星火", "横移蟹步循环", "双钳紧扣拖拽"],
    },
    {
        "id": "codex",
        "series": "mascot",
        "group": "coding",
        "kind": "官方桌宠",
        "name": "Codex Bot",
        "cn_name": "CRT 终端机",
        "product": "OpenAI Codex /pet",
        "accent": "#2563EB",
        "ui_light_accent": "#1D4ED8",
        "palette": ["#2563EB", "#38BDF8", "#0B1324", "#4ADE80", "#F43F5E"],
        "tagline": "OpenAI 官方桌面宠物体系，内置 >_ 荧光提示符面罩，随点击与编译实时切换终端字符。",
        "short_desc": "官方 /pet 像素终端机，编译代码瀑布刷屏",
        "traits": [">_ 光标呼吸", "代码瀑布刷屏", "天线雷达脉冲", "装甲手背遮挡"],
    },
    {
        "id": "molty",
        "series": "mascot",
        "group": "coding",
        "kind": "官方吉祥物",
        "name": "Molty",
        "cn_name": "太空小龙虾",
        "product": "OpenClaw",
        "accent": "#E11D48",
        "ui_light_accent": "#BE123C",
        "palette": ["#E11D48", "#FB7185", "#9F1239", "#FBBF24", "#090B10"],
        "tagline": "OpenClaw 标志性太空龙虾吉祥物，长须探路与分节虾尾弹射，等待态触发蜕壳金光。",
        "short_desc": "官方绯红太空龙虾，双螯锁物与蜕壳金光",
        "traits": ["双长须微颤", "巨螯剪击脉冲", "蜕壳金光弹射", "龙虾双钳锁物"],
    },
    {
        "id": "copilot",
        "series": "mascot",
        "group": "coding",
        "kind": "拟人形象",
        "name": "Copilot Pilot",
        "cn_name": "护目镜领航员",
        "product": "GitHub Copilot",
        "accent": "#7C3AED",
        "ui_light_accent": "#6D28D9",
        "palette": ["#6E40C9", "#2DD4BF", "#0F172A", "#A78BFA", "#38BDF8"],
        "tagline": "航空头盔配青色全息护目镜，准星态降下瞄准镜，等待态开启激光往返扫掠。",
        "short_desc": "航空头盔配青色全息双镜，激光往返扫描",
        "traits": ["HUD 菱形准星", "护目镜激光扫掠", "飞行手套抓握", "推镜低功耗休眠"],
    },

    # Group B: Global Open-Source Official Mascots
    {
        "id": "deepseek",
        "series": "mascot",
        "group": "opensource",
        "kind": "官方动物 IP",
        "name": "DeepSeek Whale",
        "cn_name": "深海小蓝鲸",
        "product": "DeepSeek",
        "accent": "#4D6BFE",
        "ui_light_accent": "#2563EB",
        "palette": ["#4D6BFE", "#7DD3FC", "#2B44C7", "#EEF4FF", "#38BDF8"],
        "tagline": "水滴导引尖端配合官方蓝鲸摆尾曲线，点击迸发气孔喷泉，等待态呈环状潜泳。",
        "short_desc": "官方深海小蓝鲸，点击气孔喷泉与追尾潜泳",
        "traits": ["水滴破浪尖端", "气孔喷泉反馈", "深海追尾潜泳", "双鳍合抱水珠"],
    },
    {
        "id": "ollama",
        "series": "mascot",
        "group": "opensource",
        "kind": "官方动物 IP",
        "name": "Ollama",
        "cn_name": "开源小羊驼",
        "product": "Ollama Local",
        "accent": "#34D399",
        "ui_light_accent": "#059669",
        "palette": ["#FAFAFC", "#CBD5E1", "#18181B", "#34D399", "#FDA4AF"],
        "tagline": "高反差纯白绒毛羊驼，垂直拉伸时脖子可弹性伸长，等待态连续吐出彩色 Token。",
        "short_desc": "官方纯白绒毛羊驼，垂直拉伸触发长颈彩蛋",
        "traits": ["灵动单耳微颤", "吐彩色 Token", "拉伸长颈彩蛋", "揣手绵羊卷睡"],
    },
    {
        "id": "huggy",
        "series": "mascot",
        "group": "opensource",
        "kind": "官方吉祥物",
        "name": "Huggy",
        "cn_name": "开源抱抱脸",
        "product": "Hugging Face",
        "accent": "#FFD21E",
        "ui_light_accent": "#D97706",
        "palette": ["#FFD21E", "#F59E0B", "#FEF08A", "#1C1917", "#FB7185"],
        "tagline": "围绕标志性双小手设计全套手势交互，严守手背朝上指节内卷遮挡解剖常识。",
        "short_desc": "官方金色抱抱脸，严守手背指节内卷遮挡",
        "traits": ["解剖级指节遮挡", "双臂敞开索抱", "三球权重杂耍", "托腮甜睡气泡"],
    },
    {
        "id": "lechat",
        "series": "mascot",
        "group": "opensource",
        "kind": "官方像素猫",
        "name": "Le Chat",
        "cn_name": "阶梯像素猫",
        "product": "Mistral AI",
        "accent": "#FF7000",
        "ui_light_accent": "#EA580C",
        "palette": ["#FF7000", "#FFB800", "#E11D48", "#FFF7ED", "#18181B"],
        "tagline": "忠于 Mistral 官方金橙红三色阶梯像素猫设计，肉垫猫爪点击，等待态扑抓激光点。",
        "short_desc": "官方金橙红阶梯像素猫，摇尾扑抓激光红点",
        "traits": ["金橙红三色阶梯", "肉垫猫爪轻拍", "扑抓激光红点", "方形猫吐司睡"],
    },

    # Group C: Domestic AI Mascots & Personas (6 items: Qwen Capy, Hailuo Shell, GLM, Yuanbao, Coze, Doubao)
    {
        "id": "qwen_capy",
        "series": "mascot",
        "group": "domestic_ip",
        "kind": "官方社区水豚",
        "name": "Qwen Capy",
        "cn_name": "千问卡皮巴拉",
        "product": "Alibaba Qwen (社区 IP)",
        "accent": "#615CED",
        "ui_light_accent": "#4F46E5",
        "palette": ["#B47B4E", "#615CED", "#D6A172", "#FB923C", "#784B2A"],
        "tagline": "阿里通义千问开源社区标志性佛系水豚吉祥物，身着 #615CED 紫卫衣，推理与休眠头顶叠小橘子。",
        "short_desc": "千问社区紫卫衣卡皮巴拉，休眠头顶小橘子",
        "traits": ["千问紫极客卫衣", "佛系半眯眼神", "头顶叠橘子推理", "温泉顶橘打盹"],
    },
    {
        "id": "hailuo",
        "series": "mascot",
        "group": "domestic_ip",
        "kind": "视频子品牌 IP",
        "name": "Hailuo Shell",
        "cn_name": "幻彩小海螺",
        "product": "海螺视频 (Hailuo AI)",
        "accent": "#06B6D4",
        "ui_light_accent": "#0E7490",
        "palette": ["#06B6D4", "#3B82F6", "#FB7185", "#FDE047", "#FFF1F2"],
        "tagline": "独立拆分的垂直 AI 视频品牌「海螺视频」螺旋贝壳形象，点击与等待态折射海浪水珠与胶片星光。",
        "short_desc": "海螺视频独立螺旋贝壳形象，折射影像星光",
        "traits": ["海洋蓝粉螺壳", "螺尖精准导向", "胶片棱镜星光", "缩壳听海安睡"],
    },
    {
        "id": "glm",
        "series": "mascot",
        "group": "domestic_ip",
        "kind": "拟人带眼图标",
        "name": "GLM / Z.ai",
        "cn_name": "清言气泡眼",
        "product": "智谱清言 / Z.ai",
        "accent": "#3859FF",
        "ui_light_accent": "#1D4ED8",
        "palette": ["#3859FF", "#60A5FA", "#1E3A8A", "#FFFFFF", "#38BDF8"],
        "tagline": "提取智谱 #3859FF 品牌蓝对话气泡与多模态灵动白眼，等待态触发 AutoGLM 触控光圈与 Z 脉冲。",
        "short_desc": "#3859FF 智谱蓝对话气泡，多模态灵动白眼",
        "traits": ["多模态灵动白眼", "对话气泡微倾", "AutoGLM 触控环", "Z.ai 闪电脉冲"],
    },
    {
        "id": "yuanbao",
        "series": "mascot",
        "group": "domestic_ip",
        "kind": "官方带眼新标",
        "name": "Yuanbao",
        "cn_name": "绿白小元宝",
        "product": "腾讯元宝",
        "accent": "#00C268",
        "ui_light_accent": "#059669",
        "palette": ["#00C268", "#FFFFFF", "#6EE7B7", "#047857", "#091E14"],
        "tagline": "同步腾讯元宝焕新绿白配色与眨眼微笑双眸设计，等待态如不倒翁轻摇并舒展太极流光。",
        "short_desc": "焕新绿白配色带眨眼双眸，不倒翁轻摇推理",
        "traits": ["绿白纯粹配色", "灵动眨眼微笑", "不倒翁元宝摇摆", "元宝敛翼甜睡"],
    },
    {
        "id": "coze",
        "series": "mascot",
        "group": "domestic_ip",
        "kind": "官方机器人 IP",
        "name": "Coze Bot",
        "cn_name": "扣子幽灵机",
        "product": "扣子 Coze",
        "accent": "#4D53E8",
        "ui_light_accent": "#4338CA",
        "palette": ["#4D53E8", "#A855F7", "#EC4899", "#F8FAFC", "#131629"],
        "tagline": "还原扣子官方蓝紫粉渐变电脑幽灵小机器人，等待态自动拼装三色工作流积木节点。",
        "short_desc": "官方蓝紫粉电脑幽灵 Bot，拼装工作流节点",
        "traits": ["悬浮幽灵机裙摆", "蓝紫粉流光边", "拼装工作流积木", "待机微光悬浮"],
    },
    {
        "id": "doubao",
        "series": "mascot",
        "group": "domestic_ip",
        "kind": "国民拟人助手",
        "name": "Doubao",
        "cn_name": "软萌小豆包",
        "product": "字节豆包",
        "accent": "#1E37FC",
        "ui_light_accent": "#1D4ED8",
        "palette": ["#1E37FC", "#FFFBEB", "#93C5FD", "#FB7185", "#172554"],
        "tagline": "采用豆包官方 #1E37FC 高饱和活力蓝耳机帽配软萌白团子造型，等待态切换百变互动表情。",
        "short_desc": "#1E37FC 活力蓝耳机豆包团，百变互动微表情",
        "traits": ["豆包蓝耳机帽", "软萌弹性团子", "百变社群表情", "歪头气泡打盹"],
    },

    # Group D: Global Frontier 2026 Brand Kinetic Symbols (4 items)
    {
        "id": "gemini",
        "series": "symbol",
        "group": "frontier_vi",
        "kind": "2026 四色新标",
        "name": "Gemini",
        "cn_name": "四原色星芒",
        "product": "Google Gemini",
        "accent": "#4285F4",
        "ui_light_accent": "#1D4ED8",
        "palette": ["#4285F4", "#EA4335", "#FBBC04", "#34A853", "#F8FAFC"],
        "tagline": "同步 Google 最新蓝·红·黄·绿四原色无缝流光星芒（无官方动物吉祥物，休眠态藏 Nano Banana 彩蛋）。",
        "short_desc": "Google 最新蓝红黄绿四色流光星芒 + 香蕉彩蛋",
        "traits": ["蓝红黄绿四色流光", "柔化有机四芒曲率", "顺时针光谱流转", "Nano Banana 彩蛋"],
    },
    {
        "id": "chatgpt",
        "series": "symbol",
        "group": "frontier_vi",
        "kind": "2026 黑白重塑",
        "name": "ChatGPT",
        "cn_name": "黑白花结与语音球",
        "product": "OpenAI ChatGPT",
        "accent": "#64748B",
        "ui_light_accent": "#1E293B",
        "palette": ["#0F0F0F", "#FAFAFA", "#38BDF8", "#BAE6FD", "#94A3B8"],
        "tagline": "彻底摒弃早年绿底！采用 2025 重塑后 #0F0F0F 纯黑白单色 Blossom，等待态化为蓝白水彩语音球。",
        "short_desc": "最新纯黑白单色花结，等待态化为蓝天语音球",
        "traits": ["告别旧版绿底", "纯黑白宽心花结", "蓝白水彩语音球", "极简圆点休眠"],
    },
    {
        "id": "grok_build",
        "series": "symbol",
        "group": "frontier_vi",
        "kind": "2026.11 更名",
        "name": "Grok Build",
        "cn_name": "等轴几何立方",
        "product": "Grok Build (ex-Cursor)",
        "accent": "#94A3B8",
        "ui_light_accent": "#334155",
        "palette": ["#111318", "#F8FAFC", "#94A3B8", "#38BDF8", "#475569"],
        "tagline": "同步 2026.11.30 Cursor 更名 Grok Build 最新动态：延续黑白等轴折纸立方图标并融入并行轨道切层。",
        "short_desc": "2026.11 原 Cursor 更名，黑白立方并行切层",
        "traits": ["延续黑白几何立方", "@Build 并行切层", "无五官极客纯形", "SpaceX 轨道光缝"],
    },
    {
        "id": "grok",
        "series": "symbol",
        "group": "frontier_vi",
        "kind": "极简品牌符号",
        "name": "Grok",
        "cn_name": "黑洞斜切视界",
        "product": "xAI Grok",
        "accent": "#E2E8F0",
        "ui_light_accent": "#334155",
        "palette": ["#0F1117", "#F8FAFC", "#94A3B8", "#F59E0B", "#38BDF8"],
        "tagline": "纯粹黑曜奇点圆环配 45° 银白斜切吸积盘光刃（无虚构五官），等待态相对论光子沿环加速掠过。",
        "short_desc": "纯粹黑曜奇点 + 45° 银白斜切吸积盘光子环",
        "traits": ["纯粹黑洞单色环", "45° 吸积盘斜刃", "相对论光子掠行", "引力红移阻断"],
    },

    # Group E: Minimalist Geometric Brand Marks (Qwen Official Emblem, MiniMax Wave, Kimi, Perplexity)
    {
        "id": "qwen_logo",
        "series": "symbol",
        "group": "modern_vi",
        "kind": "官方正式主标",
        "name": "Qwen Emblem",
        "cn_name": "千问紫晶纹章",
        "product": "通义千问 (官方主标)",
        "accent": "#615CED",
        "ui_light_accent": "#4F46E5",
        "palette": ["#615CED", "#A78BFA", "#3730A3", "#EDE9FE", "#1E1B4B"],
        "tagline": "通义千问 App 与官网正式 #615CED 紫色六角交织几何主商标（无动物五官），多维星环呼吸流转。",
        "short_desc": "通义千问 #615CED 六角交织正式几何主商标",
        "traits": ["六角交织莫比乌斯", "#615CED 纯正千问紫", "无五官几何纯形", "星环顺时针流转"],
    },
    {
        "id": "minimax",
        "series": "symbol",
        "group": "modern_vi",
        "kind": "官方正式主标",
        "name": "MiniMax Wave",
        "cn_name": "霓虹律动声波",
        "product": "MiniMax (通用主品牌)",
        "accent": "#E73562",
        "ui_light_accent": "#BE123C",
        "palette": ["#FF5530", "#E73562", "#7657FF", "#F4F55C", "#0F1117"],
        "tagline": "遵循 MiniMax 统一更名后的现代抽象几何视觉（无海螺外壳），以橙红、品红、电光紫与荧光黄绿声波柱律动。",
        "short_desc": "MiniMax 现代抽象霓虹四色几何声波主商标",
        "traits": ["告别海螺独立纯形", "橙红品红紫黄霓虹", "五柱几何声波律动", "高频脉冲频谱"],
    },
    {
        "id": "kimi",
        "series": "symbol",
        "group": "modern_vi",
        "kind": "极简品牌符号",
        "name": "Kimi",
        "cn_name": "天青 K 积木",
        "product": "Moonshot Kimi",
        "accent": "#38BDF8",
        "ui_light_accent": "#0284C7",
        "palette": ["#0F172A", "#38BDF8", "#F8FAFC", "#1E293B", "#7DD3FC"],
        "tagline": "严格遵循 Kimi 极简品牌规范：无卡通五官，以纯粹 K 字几何积木配天青圆点长文本扫描动效。",
        "short_desc": "纯粹 K 字几何积木 + 天青圆点长文本扫描",
        "traits": ["官方 K 字积木", "天青圆点信标", "长文本行扫描", "静默呼吸休眠"],
    },
    {
        "id": "perplexity",
        "series": "symbol",
        "group": "modern_vi",
        "kind": "极简品牌符号",
        "name": "Perplexity",
        "cn_name": "青碧书页星盘",
        "product": "Perplexity AI",
        "accent": "#20B8CD",
        "ui_light_accent": "#0E7490",
        "palette": ["#20B8CD", "#99F6E4", "#134E5E", "#0F172A", "#FBBF24"],
        "tagline": "纯粹 #20B8CD 青碧八角立体折页星盘（无虚构五官），等待态书页扇面翻阅并闪烁引用角标。",
        "short_desc": "#20B8CD 纯粹八角立体折页，翻页检索闪角标",
        "traits": ["纯粹几何折页", "扇面翻页检索", "引用信标脉冲", "收拢折页待机"],
    },

    # Group F: Chiikawa Family Complete 8-Character Golden Cast (`chiikawa_family` · 8 items · Native 64x64 Pixel Art)
    {
        "id": "chiikawa",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "chiikawa_family",
        "kind": "吉伊卡哇八小只",
        "name": "Chiikawa",
        "cn_name": "吉伊",
        "product": "吉伊卡哇 (Chiikawa)",
        "accent": "#F472B6",
        "ui_light_accent": "#DB2777",
        "palette": ["#FFFFFF", "#F48FB1", "#F472B6", "#38BDF8", "#2B211E"],
        "tagline": "1.4 头身顺滑圆糯米团比例吉伊，手持粉色宽叉 Y 字讨伐棒导向，悬停竖直双叉棒点按，点击挤眼飙泪花，繁忙卖力挥棒除草。",
        "short_desc": "1.4 头身糯米团子吉伊 + 粉色 Y 字讨伐棒，悬停竖棒点按",
        "traits": ["粉色宽叉讨伐棒", "1.4头身糯米团", "挤眼泪花脉冲", "卖力挥棒除草"],
    },
    {
        "id": "hachiware",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "chiikawa_family",
        "kind": "吉伊卡哇八小只",
        "name": "Hachiware",
        "cn_name": "小八",
        "product": "吉伊卡哇 (Chiikawa)",
        "accent": "#6CA6D9",
        "ui_light_accent": "#2563EB",
        "palette": ["#6CA6D9", "#FFFFFF", "#93C5FD", "#F48FB1", "#2B211E"],
        "tagline": "头顶连通天蓝宽猫耳与圆拱八字分缝刘海小八，开口小粉舌猫笑，手持蓝色讨伐棒点按，悬停纯白粉垫猫爪轻拍，繁忙弹唱音符。",
        "short_desc": "头顶连通蓝猫耳八字刘海小八，悬停白猫爪，繁忙音符弹唱",
        "traits": ["圆拱八字蓝刘海", "蓝色宽叉讨伐棒", "粉垫白猫爪悬停", "音符弹唱循环"],
    },
    {
        "id": "usagi",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "chiikawa_family",
        "kind": "吉伊卡哇八小只",
        "name": "Usagi",
        "cn_name": "乌萨奇",
        "product": "吉伊卡哇 (Chiikawa)",
        "accent": "#EAB308",
        "ui_light_accent": "#CA8A04",
        "palette": ["#FDF0C4", "#F3C77E", "#F48FB1", "#FFFFFF", "#2B211E"],
        "tagline": "浅香草奶白 1.4 头身配窄距修长竖兔耳与酒窝坏笑乌萨奇，悬停竖橙黄圆头讨伐棍冒金星，繁忙高频狂飙转圈，休眠抱大海苔饭团。",
        "short_desc": "浅香草奶白修长竖耳乌萨奇，悬停圆头讨伐棍，休眠抱大饭团",
        "traits": ["窄距修长竖兔耳", "悬停圆头讨伐棍", "高频狂飙转圈", "抱大海苔饭团睡"],
    },
    {
        "id": "momonga",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "chiikawa_family",
        "kind": "吉伊卡哇八小只",
        "name": "Momonga",
        "cn_name": "飞鼠小桃",
        "product": "吉伊卡哇 (Chiikawa)",
        "accent": "#8FB2D9",
        "ui_light_accent": "#4B76A8",
        "palette": ["#FFFFFF", "#A8CBEB", "#76A3CE", "#FCA5B8", "#231D1E"],
        "tagline": "两眼间浅蓝毛斑、内蓝折线圆耳、双侧炸毛腮帮与双眼皮水汪汪大圆眼配背后蓬松锯齿大蓝尾，点击抬手装可爱讨夸，悬停举饱满粉水蜜桃。",
        "short_desc": "眼间浅蓝毛斑与蓬松大蓝尾飞鼠小桃，抬手装可爱，悬停粉水蜜桃",
        "traits": ["两眼间浅蓝毛斑", "双眼皮心机大眼", "蓬松锯齿大蓝尾", "悬停饱满水蜜桃"],
    },
    {
        "id": "kurimanju",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "chiikawa_family",
        "kind": "吉伊卡哇八小只",
        "name": "Kurimanju",
        "cn_name": "栗子馒头",
        "product": "吉伊卡哇 (Chiikawa)",
        "accent": "#8A5A3B",
        "ui_light_accent": "#6E4328",
        "palette": ["#7D5438", "#F5E2BA", "#F59E0B", "#F497A9", "#231D1E"],
        "tagline": "深棕烤栗子圆弧顶盖配奶黄小圆脸与耳缝迷你小圆耳的硬汉前辈，悬停端起泡沫冰镇生啤杯，点击与繁忙挤眼发出「哈啊」舒爽感叹。",
        "short_desc": "烤栗子深棕圆顶硬汉前辈，悬停端泡沫生啤杯，按下挤眼哈啊",
        "traits": ["烤栗子深棕圆顶", "悬停泡沫生啤杯", "挤眼微醺哈啊脸", "沉稳硬汉小圆耳"],
    },
    {
        "id": "rakko",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "chiikawa_family",
        "kind": "吉伊卡哇八小只",
        "name": "Rakko",
        "cn_name": "海獭勇者",
        "product": "吉伊卡哇 (Chiikawa)",
        "accent": "#C89B6E",
        "ui_light_accent": "#94683E",
        "palette": ["#EFE0C4", "#F8FAFC", "#475569", "#D97706", "#FB7185"],
        "tagline": "讨伐榜第一海獭师父，燕麦奶棕毛色配额头十字星疤、白色勇者披风与背后佩剑柄，悬停竖金色勇者圣剑，繁忙偷吃草莓奶油芭菲冒爱心。",
        "short_desc": "额头十字疤披风海獭师父，悬停竖勇者圣剑，繁忙吃草莓芭菲",
        "traits": ["额头十字勇者疤", "白披风背负佩剑", "悬停金色勇者剑", "反差萌草莓芭菲"],
    },
    {
        "id": "shisa",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "chiikawa_family",
        "kind": "吉伊卡哇八小只",
        "name": "Shisa",
        "cn_name": "狮萨",
        "product": "吉伊卡哇 (Chiikawa)",
        "accent": "#D98245",
        "ui_light_accent": "#B45E24",
        "palette": ["#F8E8B8", "#D98245", "#A85B28", "#FDE047", "#EF4444"],
        "tagline": "冲绳风狮爷拉面学徒狮萨，奶黄圆脸两侧环绕橘棕卷曲鬃毛并配标志性粗浓橘棕大眉，悬停竹筷挑起「郎」字黄碗热拉面。",
        "short_desc": "橘棕卷曲鬃毛与粗浓大眉风狮爷，悬停竹筷挑起郎拉面",
        "traits": ["橘棕卷曲狮鬃毛", "粗浓上扬风狮眉", "悬停竹筷挑拉面", "元气礼貌打工魂"],
    },
    {
        "id": "furuhonya",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "chiikawa_family",
        "kind": "吉伊卡哇八小只",
        "name": "Furuhonya",
        "cn_name": "古本屋",
        "product": "吉伊卡哇 (Chiikawa)",
        "accent": "#F07D92",
        "ui_light_accent": "#C94A63",
        "palette": ["#FBEAE7", "#F07D92", "#4ADE80", "#F43F5E", "#231D1E"],
        "tagline": "温柔害羞的古书店店主小螃蟹，暖白粉团子脸头戴飞鼠送的珊瑚粉双钳螃蟹发箍，悬停展开夹红书签的翠绿《古本》书卷。",
        "short_desc": "头戴珊瑚粉双钳螃蟹发箍的古本屋，悬停展开红书签古书卷",
        "traits": ["珊瑚粉双蟹钳箍", "温柔暖粉糯米脸", "悬停红书签古书", "安静包容治愈笑"],
    },

    # Group G: Siamese Lipu Family Complete 5-Character "四荤一素" Cast (`lipu_family` · 5 items · Native 64x64 Pixel Art)
    {
        "id": "lipu",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "lipu_family",
        "kind": "暹罗厘普家族",
        "name": "Siamese Lipu",
        "cn_name": "暹罗厘普",
        "product": "暹罗厘普家族",
        "accent": "#F97316",
        "ui_light_accent": "#C2410C",
        "palette": ["#EFE3D3", "#463D38", "#FF7A1A", "#4ADE80", "#FFFFFF"],
        "tagline": "米白梯形猫头配高耸炭黑尖耳与中央挖煤黑脸硕大白眼珠斜眉暹罗猫厘普，悬停由黑眼圈胡萝卜张田中直立探头点按，繁忙双人蹦迪。",
        "short_desc": "挖煤黑脸大白眼暹罗厘普 + 胡萝卜张田中悬停与同屏蹦迪",
        "traits": ["挖煤黑脸大白眼", "悬停张田中探头", "炭黑暹罗尖耳爪", "双人高频震动舞"],
    },
    {
        "id": "duodong",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "lipu_family",
        "kind": "暹罗厘普家族",
        "name": "Beagle Duodong",
        "cn_name": "比格多栋",
        "product": "暹罗厘普家族",
        "accent": "#D2965A",
        "ui_light_accent": "#9C642E",
        "palette": ["#D2965A", "#C7894E", "#FFFFFF", "#181512", "#38BDF8"],
        "tagline": "厘普家族邪恶坏小狗比格多栋，暖棕宽肩大垂耳配半圆白鼻梁、半圆下眶斜切上睑与右上斜瞥黑眼仁坏笑，悬停竖卡通大肉骨头。",
        "short_desc": "宽肩大垂耳配右上斜瞥坏笑比格多栋，悬停竖卡通大肉骨头",
        "traits": ["右上斜瞥坏笑眼", "宽肩暖棕大垂耳", "悬停卡通肉骨头", "比格甩耳狂飙"],
    },
    {
        "id": "xiuzhen",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "lipu_family",
        "kind": "暹罗厘普家族",
        "name": "Rabbit Xiuzhen",
        "cn_name": "兔子秀珍",
        "product": "暹罗厘普家族",
        "accent": "#EC7399",
        "ui_light_accent": "#C23B68",
        "palette": ["#F2B6C6", "#EC7399", "#FCE4EC", "#F28526", "#171315"],
        "tagline": "外热内冷「粉切黑」粉色长耳兔秀珍，硕大纯黑双高光圆眼配外翘眼睫毛与鼓腮双圆吻部圈，胡萝卜尖导向，悬停举粉切黑尖刺爱心锤。",
        "short_desc": "粉切黑大黑眼长睫毛鼓腮粉兔秀珍，悬停举尖刺爱心魔法锤",
        "traits": ["外翘睫毛大黑眼", "双圆鼓腮兔子嘴", "悬停粉切黑心锤", "反差萌胡萝卜标"],
    },
    {
        "id": "tianzhong",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "lipu_family",
        "kind": "暹罗厘普家族",
        "name": "Zhang Tianzhong",
        "cn_name": "胡萝卜张田中",
        "product": "暹罗厘普家族",
        "accent": "#EE7B30",
        "ui_light_accent": "#C25514",
        "palette": ["#EE7B30", "#76B833", "#B85318", "#E2E8F0", "#181512"],
        "tagline": "家族唯一素菜担当「厌世社畜胡萝卜」张田中独立出道，平顶三簇绿叶配纤细火柴棍黑手脚与黑眼圈死鱼眼，悬停端续命冰美式，休眠灵魂出窍。",
        "short_desc": "火柴棍手脚厌世胡萝卜张田中，悬停续命冰美式，休眠灵魂出窍",
        "traits": ["纤细火柴棍手脚", "黑眼圈厌世眯眼", "悬停续命冰美式", "躺平灵魂出窍睡"],
    },
    {
        "id": "xiaohe",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "lipu_family",
        "kind": "暹罗厘普家族",
        "name": "Pelican Xiaohe",
        "cn_name": "鹈鹕小河",
        "product": "暹罗厘普家族",
        "accent": "#F5C76B",
        "ui_light_accent": "#C28822",
        "palette": ["#FFFFFF", "#F5C76B", "#D99B38", "#38BDF8", "#F472B6"],
        "tagline": "没有心眼子的快乐笨蛋大嘴鹈鹕小河，纯白鹅身配超长金黄大扁嘴与深喉囊，悬停追逐天蓝小鱼，点击与繁忙张开巨嘴把大粉心一口吞下。",
        "short_desc": "超大金黄喉囊大嘴鹈鹕小河，悬停追小蓝鱼，按下巨嘴吞粉心",
        "traits": ["超大金黄鹈鹕嘴", "巨嘴一口吞粉心", "悬停追逐小蓝鱼", "零内耗呆萌侧颜"],
    },

    # Group H: Viral Cute Pets, Office Memes & Designer Toys (`meme_pop` · 7 items · Native 64x64 Pixel Art)
    {
        "id": "lulu_capy",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "meme_pop",
        "kind": "治愈萌宠 IP",
        "name": "Capybara Lulu",
        "cn_name": "水豚噜噜",
        "product": "水豚噜噜",
        "accent": "#F08C35",
        "ui_light_accent": "#C25E14",
        "palette": ["#FAD355", "#F08C35", "#FF7A1A", "#B87A44", "#FFFFFF"],
        "tagline": "明亮奶黄头身配头顶饱满蜜橘、宽大橙黄大吻部、单颗小白侧牙与棕色小短裤的水豚噜噜，悬停翠叶小蜜橘尖点按，繁忙泡温泉，休眠冒鼻涕泡。",
        "short_desc": "奶黄头身顶蜜橘 + 宽大橙黄吻部与棕短裤，温泉鼻涕泡",
        "traits": ["头顶饱满小蜜橘", "宽大橙黄大吻部", "悬停翠叶小蜜橘", "棕短裤泡温泉睡"],
    },
    {
        "id": "loopy",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "meme_pop",
        "kind": "顶流女明星 IP",
        "name": "Zanmang Loopy",
        "cn_name": "赞萌露比",
        "product": "Loopy",
        "accent": "#EC4899",
        "ui_light_accent": "#DB2777",
        "palette": ["#F4B2C4", "#5C1E33", "#FAD6E0", "#FFFFFF", "#F43F5E"],
        "tagline": "柔雾浅粉饱满梨形下腮配头顶纤细单根呆毛、宽距极小豆豆眼、中央硕大深紫红椭圆鼻与单颗小白门牙，悬停挥舞女明星爱心仙女棒。",
        "short_desc": "柔粉梨形腮配纤细呆毛、大紫红鼻与单颗白牙，挥爱心棒",
        "traits": ["纤细单根小呆毛", "小豆眼配大紫鼻", "单颗方形白门牙", "悬停爱心仙女棒"],
    },
    {
        "id": "butterbear",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "meme_pop",
        "kind": "烘焙甜心 IP",
        "name": "Butterbear",
        "cn_name": "黄油小熊",
        "product": "Butterbear",
        "accent": "#D99B52",
        "ui_light_accent": "#B45309",
        "palette": ["#E5B170", "#F2C991", "#7CC6A6", "#FFFFFF", "#F472B6"],
        "tagline": "一体式烘焙蜂蜜黄油金棕毛绒脸配圆亮高光深棕眼与白底薄荷绿咖啡店小围兜，悬停银质甜品叉挑金黄融化黄油块，繁忙跳起扭胯爱心舞。",
        "short_desc": "蜂蜜黄油毛绒小熊配白底薄荷绿小围兜，悬停银叉挑黄油块",
        "traits": ["白底薄荷绿围兜", "一体焦糖黄油绒", "悬停甜品黄油叉", "女团扭胯爱心舞"],
    },
    {
        "id": "bearisbug",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "meme_pop",
        "kind": "打工人嘴替 IP",
        "name": "BearisBug",
        "cn_name": "小熊虫",
        "product": "小熊虫 (BearisBug)",
        "accent": "#E8874E",
        "ui_light_accent": "#B85E2B",
        "palette": ["#F9E2A8", "#E8874E", "#ECA08A", "#F48FB1", "#1D1714"],
        "tagline": "奶油鹅黄宽圆熊脸配双耳间低矮三尖橘棕小皇冠、圆豆眼椭圆黑熊鼻与肚皮柔棕小短爪，悬停举投降小粉旗，4 秒休眠秒速躺平。",
        "short_desc": "奶油黄宽圆熊脸配低矮三尖小皇冠与黑熊鼻，悬停举粉旗，休眠秒躺",
        "traits": ["耳间三尖小皇冠", "宽圆熊脸黑熊鼻", "悬停投降小粉旗", "秒速平铺躺平睡"],
    },
    {
        "id": "salary_cat",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "meme_pop",
        "kind": "热门表情包 IP",
        "name": "Salary Cat",
        "cn_name": "月薪猫",
        "product": "月薪喵",
        "accent": "#3578E5",
        "ui_light_accent": "#1D5BC6",
        "palette": ["#FFFFFF", "#B6A18E", "#3578E5", "#593E31", "#F5B895"],
        "tagline": "粗可可棕描边、两侧灰褐炸毛三角腮帮配纯白倒 V 脸与标志性双竖条天蓝胶囊眼（| ω |），悬停竖金黄小鱼干，繁忙还原捏鼻扇风散味舞。",
        "short_desc": "灰褐炸毛腮帮配双竖条天蓝胶囊眼，悬停小鱼干，繁忙捏鼻散味",
        "traits": ["双竖条天蓝胶囊眼", "灰褐炸毛三角腮", "悬停金黄小鱼干", "出圈捏鼻散味舞"],
    },
    {
        "id": "maltese_dog",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "meme_pop",
        "kind": "情侣萌宠 IP",
        "name": "Maltese & Golden",
        "cn_name": "线条小狗",
        "product": "线条小狗",
        "accent": "#F59E0B",
        "ui_light_accent": "#D97706",
        "palette": ["#FFFFFF", "#DDB882", "#E15353", "#FDE047", "#18181B"],
        "tagline": "矮胖宽腮白团子身配头顶两角短圆外翘小狗软耳与极简笑脸，悬停递出五瓣小黄花，繁忙与休眠态红项圈小金毛同框贴贴。",
        "short_desc": "矮胖宽腮短翘软耳线条小狗，悬停递小黄花，繁忙红圈金毛贴贴",
        "traits": ["矮胖宽腮白团子", "短圆外翘小狗耳", "悬停递五瓣黄花", "红圈金毛双狗贴"],
    },
    {
        "id": "labubu",
        "pack": "trendy_ip",
        "pixelGrid": 64,
        "series": "mascot",
        "group": "meme_pop",
        "kind": "潮玩顶流 IP",
        "name": "Labubu",
        "cn_name": "拉布布",
        "product": "THE MONSTERS",
        "accent": "#785642",
        "ui_light_accent": "#5A3D2C",
        "palette": ["#785642", "#FAD7BA", "#FFFFFF", "#D9483B", "#261914"],
        "tagline": "高耸分叉毛绒尖耳与深棕锯齿毛边头套紧裹横向宽桃粉脸，V 字眉下大竖椭圆眼配满口锯齿白牙坏笑，悬停伸出棕色毛绒精灵尖爪。",
        "short_desc": "深棕锯齿毛边头套配满口锯齿白牙坏笑，悬停棕色毛绒精灵尖爪",
        "traits": ["高耸分叉精灵耳", "锯齿毛边棕头套", "满口锯齿白牙笑", "悬停毛绒精灵爪"],
    },
]

STATES = [
    {"id": "default", "css": "default", "name": "常规指向", "en": "Normal Select", "hotspot": [2, 2], "fps": 4, "desc": "尖端零漂移，副体微呼吸待机"},
    {"id": "click", "css": "active", "name": "按下瞬态", "en": "Click Impulse", "hotspot": [2, 2], "fps": 12, "desc": "蓄力下压 + 专属粒子迸发"},
    {"id": "pointer", "css": "pointer", "name": "链接悬停", "en": "Link Select", "hotspot": [7, 2], "fps": 6, "desc": "指尖/钳尖预激活轻敲"},
    {"id": "help", "css": "help", "name": "帮助探询", "en": "Help Select", "hotspot": [2, 2], "fps": 5, "desc": "微倾探询 + 浮动问号气泡"},
    {"id": "text", "css": "text", "name": "文本工字", "en": "Text I-Beam", "hotspot": [9, 16], "fps": 4, "desc": "横梁伴随，随输入状态响应"},
    {"id": "progress", "css": "progress", "name": "后台思考", "en": "Working in BG", "hotspot": [2, 2], "fps": 7, "desc": "保留点击 + 副件异步旋转"},
    {"id": "wait", "css": "wait", "name": "全局繁忙", "en": "Busy Loop", "hotspot": [16, 16], "fps": 8, "desc": "专属主循环，替代系统菊花"},
    {"id": "crosshair", "css": "crosshair", "name": "精准准星", "en": "Precision HUD", "hotspot": [16, 16], "fps": 5, "desc": "中心 1px 净空 + 侧翼伴随"},
    {"id": "grab", "css": "grab", "name": "可抓悬停", "en": "Open Grab", "hotspot": [15, 15], "fps": 4, "desc": "五指/双螯自然舒展待命"},
    {"id": "grabbing", "css": "grabbing", "name": "紧握拖拽", "en": "Closed Drag", "hotspot": [15, 15], "fps": 6, "desc": "四指内卷遮挡，发力拖拽"},
    {"id": "move", "css": "move", "name": "四向平移", "en": "4-Way Pan", "hotspot": [16, 16], "fps": 5, "desc": "核心坐镇 + 四向箭头呼吸"},
    {"id": "ew_resize", "css": "ew-resize", "name": "水平拉伸", "en": "Resize E-W", "hotspot": [16, 16], "fps": 6, "desc": "横向双向箭头弹性伸缩"},
    {"id": "ns_resize", "css": "ns-resize", "name": "垂直拉伸", "en": "Resize N-S", "hotspot": [16, 16], "fps": 6, "desc": "纵向拉伸，含羊驼长颈彩蛋"},
    {"id": "nwse_resize", "css": "nwse-resize", "name": "对角缩放", "en": "Resize Diag", "hotspot": [16, 16], "fps": 6, "desc": "45° 斜向双向标尺拉伸"},
    {"id": "not_allowed", "css": "not-allowed", "name": "禁用阻断", "en": "Forbidden", "hotspot": [15, 15], "fps": 9, "desc": "阻尼震动 + 高对比禁行环"},
    {"id": "sleep", "css": "idle-sleep", "name": "静止休眠", "en": "AFK Sleep", "hotspot": [16, 16], "fps": 3, "desc": "停驻超时待机，冒 Zzz 彩蛋"},
]

EXTRA_OS_STATES = [
    {"id": "nesw_resize", "css": "nesw-resize", "name": "反对角缩放", "en": "Resize NESW", "hotspot": [16, 16], "fps": 6, "desc": "135° 反对角拉伸标尺"},
]


# ---------------------------------------------------------------------------
# 32×32 Pixel Canvas with Dual-Contrast Outline Pass
# ---------------------------------------------------------------------------

class PixCanvas:
    def __init__(self, w: int = 32, h: int = 32):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()
        self.protect_holes: set[tuple[int, int]] = set()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]):
        if 0 <= x < self.w and 0 <= y < self.h and (x, y) not in self.protect_holes:
            self.px[x, y] = c

    def rect(self, x: int, y: int, w: int, h: int, c: tuple[int, int, int, int]):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x1: int, x2: int, y: int, c: tuple[int, int, int, int]):
        if x1 > x2:
            x1, x2 = x2, x1
        for xx in range(x1, x2 + 1):
            self.set(xx, y, c)

    def vline(self, x: int, y1: int, y2: int, c: tuple[int, int, int, int]):
        if y1 > y2:
            y1, y2 = y2, y1
        for yy in range(y1, y2 + 1):
            self.set(x, yy, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx: int, cy: int, r: float, c: tuple[int, int, int, int]):
        ir = int(math.ceil(r))
        for yy in range(cy - ir, cy + ir + 1):
            for xx in range(cx - ir, cx + ir + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r + 0.25:
                    self.set(xx, yy, c)

    def pattern(self, ox: int, oy: int, rows: list[str], cmap: dict[str, tuple[int, int, int, int]]):
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in cmap:
                    self.set(ox + dx, oy + dy, cmap[ch])

    def finalize(self) -> Image.Image:
        src = self.img.load()
        step1 = self.img.copy()
        p1 = step1.load()

        for y in range(self.h):
            for x in range(self.w):
                if (x, y) in self.protect_holes or src[x, y][3] > 0:
                    continue
                hit = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < self.w and 0 <= ny < self.h and src[nx, ny][3] > 0:
                        hit = True
                        break
                if not hit and x == 2 and y == 2 and src[3, 3][3] > 0:
                    hit = True
                if hit:
                    p1[x, y] = INK

        step2 = step1.copy()
        p2 = step2.load()
        for y in range(self.h):
            for x in range(self.w):
                if (x, y) in self.protect_holes or p1[x, y][3] > 0:
                    continue
                hit = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < self.w and 0 <= ny < self.h and p1[nx, ny][3] > 0:
                        hit = True
                        break
                if not hit and x == 1 and y == 1 and p1[2, 2][3] > 0:
                    hit = True
                if hit:
                    p2[x, y] = HALO

        return step2


# ---------------------------------------------------------------------------
# Shared Precision Cursor Primitives
# ---------------------------------------------------------------------------

def draw_pointer_dart(cv: PixCanvas, main_c, hi_c, dark_c, pulse: bool = False):
    pts = [
        "M.......",
        "MH......",
        "MHHM....",
        "MHHMM...",
        "MHHHMM..",
        "MHHDDMM.",
        "MHDD....",
        "MD......",
    ]
    cv.pattern(3, 3, pts, {"M": hi_c if pulse else main_c, "H": hi_c, "D": dark_c})


def draw_click_sparks(cv: PixCanvas, f: int, spark_c, alt_c):
    if f == 0:
        for sx, sy in ((2, 7), (7, 2), (1, 4), (4, 1), (8, 5), (5, 8)):
            cv.set(sx, sy, spark_c)
    elif f == 1:
        for sx, sy in ((1, 9), (9, 1), (2, 11), (11, 2), (7, 7)):
            cv.set(sx, sy, alt_c)
        for sx, sy in ((4, 9), (9, 4)):
            cv.set(sx, sy, spark_c)
    elif f == 2:
        for sx, sy in ((1, 12), (12, 1), (9, 9)):
            cv.set(sx, sy, alt_c)


def draw_dorsal_hand_pointer(cv: PixCanvas, glove_c, hi_c, shade_c, cuff_c, badge_c, tap_dy: int = 0):
    rows = [
        "....HH........",
        "...HMM........",
        "...HMM........",
        "...HMM........",
        "...HMM........",
        "...HMM.KK.....",
        "...HMMsMMKK...",
        "..THMMsMMsMKK.",
        ".THHMMsMMsMMMK",
        ".THMMMMMMMMMMM",
        "..TMMMMMMMMMMM",
        "...MMMMMMMMMMS",
        "...SMMMMMMMMMS",
        "....SSSSSSSSS.",
        "....CCCCBCCCC.",
        "....CCCCCCCCC.",
    ]
    cv.pattern(3, 3 + tap_dy, rows, {"H": hi_c, "M": glove_c, "K": hi_c, "s": shade_c, "S": shade_c, "T": shade_c, "C": cuff_c, "B": badge_c})


def draw_dorsal_hand_open(cv: PixCanvas, glove_c, hi_c, shade_c, cuff_c, badge_c, breathe: int = 0):
    rows = [
        "......HH...HH.......",
        "......HM...HM...HH..",
        "..HH..HM...HM...HM..",
        "..HM..HM...HM...HM.H",
        "..HM..HM...HM...HM.M",
        "..HM..HM...HM...HM.M",
        "...HM.HMM.HMM..HMM.M",
        "HH..HMMMMMMMMMMMMMMM",
        "THM..MMMMMMMMMMMMMMS",
        ".THMMMMMMMMMMMMMMMMS",
        "..TMMMMMMMMMMMMMMMMS",
        "...SMMMMMMMMMMMMMMS.",
        "....SSSSSSSSSSSSSS..",
        ".....CCCCBBCCCCCC...",
        ".....CCCCCCCCCCCC...",
    ]
    cv.pattern(5, 5 + breathe, rows, {"H": hi_c, "M": glove_c, "S": shade_c, "T": shade_c, "C": cuff_c, "B": badge_c})


def draw_dorsal_hand_closed(cv: PixCanvas, glove_c, hi_c, shade_c, cuff_c, badge_c, dx: int = 0):
    rows = [
        "....HH..HH..HH......",
        "..HHMMHHMMHHMMHH....",
        ".HMMMMsMMMsMMMsMH...",
        ".HMMMMsMMMsMMMsMM...",
        ".HMMMMMMMMMMMMMMMS..",
        ".TMMMMMMMMMMMMMMMS..",
        "..TMMMMMMMMMMMMMMS..",
        "..SMMMMMMMMMMMMMSS..",
        "...SSSSSSSSSSSSSS...",
        "....CCCCBBCCCCCC....",
        "....CCCCCCCCCCCC....",
    ]
    cv.pattern(6 + dx, 9, rows, {"H": hi_c, "M": glove_c, "s": shade_c, "S": shade_c, "T": shade_c, "C": cuff_c, "B": badge_c})


def draw_cat_paw_pointer(cv: PixCanvas, main_c, hi_c, dark_c, pad_c, tap_dy: int = 0):
    rows = [
        "...HH.......",
        "..HMMH......",
        "..HMMM......",
        "..HMMM.HH...",
        ".HHMMMHMMH..",
        ".HMMMMMMMH..",
        ".HMMMMPMMMS.",
        "..MMMMPMMMS.",
        "..SMMMMMMMS.",
        "...DDDDDDD..",
        "...DDHHHDD..",
    ]
    cv.pattern(4, 3 + tap_dy, rows, {"H": hi_c, "M": main_c, "S": dark_c, "D": dark_c, "P": pad_c})


def draw_ibeam(cv: PixCanvas, accent_c, hi_c):
    cv.hline(6, 12, 8, accent_c)
    cv.hline(6, 12, 27, accent_c)
    cv.vline(9, 8, 27, hi_c)
    cv.set(9, 16, accent_c)


def draw_forbidden_badge(cv: PixCanvas, cx: int = 23, cy: int = 23, flash: bool = False):
    red = hx("#F87171") if flash else hx("#EF4444")
    dark_red = hx("#991B1B")
    for yy in range(cy - 5, cy + 6):
        for xx in range(cx - 5, cx + 6):
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            if 11 <= d2 <= 27:
                cv.set(xx, yy, red)
            elif d2 < 11 and abs((xx - cx) - (yy - cy)) <= 1:
                cv.set(xx, yy, red)
    cv.set(cx + 3, cy + 3, dark_red)


def draw_question_bubble(cv: PixCanvas, x: int, y: int, main_c, hi_c):
    q = [".HHHH.", "HM..MH", "....MH", "..HMM.", "..HM..", "......", "..HM.."]
    cv.pattern(x, y, q, {"H": hi_c, "M": main_c})


def draw_zzz(cv: PixCanvas, f: int, c1, c2):
    z_small = ["HHH", "..H", ".H.", "HHH"]
    z_big = ["MMMM", "...M", "..M.", ".M..", "MMMM"]
    if f >= 1:
        cv.pattern(20, 10 - (f % 2), z_small, {"H": c1})
    if f >= 2:
        cv.pattern(24, 4 - (f == 3), z_big, {"M": c2})
    if f == 0:
        cv.pattern(21, 11, z_small, {"H": c1})


def draw_small_arrow_left(cv: PixCanvas, x: int, y: int, c):
    for i in range(4):
        cv.vline(x + i, y - i, y + i, c)


def draw_small_arrow_right(cv: PixCanvas, x: int, y: int, c):
    for i in range(4):
        cv.vline(x - i, y - i, y + i, c)


def draw_small_arrow_up(cv: PixCanvas, x: int, y: int, c):
    for i in range(4):
        cv.hline(x - i, x + i, y + i, c)


def draw_small_arrow_down(cv: PixCanvas, x: int, y: int, c):
    for i in range(4):
        cv.hline(x - i, x + i, y - i, c)


def draw_precision_crosshair(cv: PixCanvas, accent_c, hi_c, pulse: int = 0):
    cv.protect_holes.update({(16, 16), (15, 16), (17, 16), (16, 15), (16, 17)})
    arm_out = 4 - pulse
    cv.vline(16, arm_out, 12, hi_c)
    cv.vline(16, 20, 32 - arm_out, hi_c)
    cv.hline(arm_out, 12, 16, hi_c)
    cv.hline(20, 32 - arm_out, 16, hi_c)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1)):
        bx = 16 + sx * (8 + pulse)
        by = 16 + sy * (8 + pulse)
        cv.set(bx, by, accent_c)
        cv.set(bx - sx, by, accent_c)
        cv.set(bx, by - sy, accent_c)


# ---------------------------------------------------------------------------
# All 20 Mascot & Brand Kinetic Renderers (Verified Dec 2026 Visuals!)
# ---------------------------------------------------------------------------

def draw_clawd_sprite(cv: PixCanvas, ox: int, oy: int, eye: str = "normal", arms: str = "wide", legs: int = 0, compact: bool = False):
    C, H, D, E = hx("#DA7758"), hx("#F29B7E"), hx("#B35336"), hx("#090B10")
    if compact:
        rows = ["..HHHHHH..", ".CCCCCCCC.", "CCCECCCECC", "CCCCCCCCCC", "..CCCCCC..", "..DDDDDD..", "..D.D..D.D"]
        if eye == "left":
            rows[2] = "CCECCCCECC"
        elif eye == "right":
            rows[2] = "CCCCECCCEC"
        cv.pattern(ox, oy, rows, {"C": C, "H": H, "D": D, "E": E})
        return
    body = [
        "...HHHHHHHH...",
        "..HCCCCCCCCH..",
        "..CCECCCCECC..",
        "CCCCECCCCECCCC",
        "CCCCCCCCCCCCCC",
        "DDDDCCCCCCCCDD",
        "..CCCCCCCCCC..",
        "..DDDDDDDDDD..",
    ]
    if eye in ("blink", "sleep"):
        body[2] = "..CCCCCCCCCC.."
        body[3] = "CCCCHCCCCHCCCC" if eye == "blink" else "CCCEECCCCEECCC"
    elif eye == "happy":
        body[2] = "..CCEECCEECC.."
        body[3] = "CCCCCCCCCCCCCC"
    elif eye == "cross":
        body[2] = "..CECECCECEC.."
        body[3] = "CCCECCCCCECCCC"
    cv.pattern(ox, oy, body, {"C": C, "H": H, "D": D, "E": E})
    if arms == "up":
        cv.rect(ox, oy - 2, 2, 4, H)
        cv.rect(ox + 12, oy - 2, 2, 4, H)
    if eye != "sleep":
        offs = [0, 1, 0, -1] if legs == 1 else ([-1, 0, 1, 0] if legs == 2 else [0, 0, 0, 0])
        for lx, ldy in zip((ox + 3, ox + 5, ox + 8, ox + 10), offs):
            cv.vline(lx, oy + 8, oy + 9 + max(0, ldy), D)


def draw_codex_sprite(cv: PixCanvas, ox: int, oy: int, mode: str = "prompt", frame: int = 0, compact: bool = False):
    B, H, D, S, C, G, R = hx("#2563EB"), hx("#60A5FA"), hx("#1E3A8A"), hx("#0B1324"), hx("#38BDF8"), hx("#4ADE80"), hx("#F43F5E")
    if compact:
        cv.vline(ox + 4, oy, oy + 1, C)
        cv.rect(ox + 1, oy + 2, 8, 7, B)
        cv.hline(ox + 1, ox + 8, oy + 2, H)
        cv.rect(ox + 2, oy + 3, 6, 4, S)
        cv.set(ox + 3, oy + 4, C)
        cv.set(ox + 4, oy + 5, C)
        if frame % 2 == 0:
            cv.hline(ox + 5, ox + 6, oy + 6, G)
        return
    cv.set(ox + 6, oy, R if mode == "error" else (G if frame % 2 else C))
    cv.vline(ox + 6, oy + 1, oy + 2, H)
    chassis = [
        ".HHHHHHHHHHH.",
        "HBBBBBBBBBBBH",
        "BBSSSSSSSSSBB",
        "BBSSSSSSSSSBB",
        "BBSSSSSSSSSBB",
        "BBSSSSSSSSSBB",
        "BBSSSSSSSSSBB",
        "DBBBBBBBBBBBD",
        ".DDDDDDDDDDD.",
    ]
    cv.pattern(ox, oy + 2, chassis, {"B": B, "H": H, "D": D, "S": S})
    cv.vline(ox - 1, oy + 5, oy + 7, D)
    cv.vline(ox + 13, oy + 5, oy + 7, D)
    sx, sy = ox + 3, oy + 4
    if mode == "prompt":
        cv.set(sx, sy, C)
        cv.set(sx + 1, sy + 1, C)
        cv.set(sx, sy + 2, C)
        if frame % 3 != 2:
            cv.hline(sx + 3, sx + 5, sy + 2, G if frame == 1 else C)
    elif mode == "ok":
        cv.vline(sx, sy, sy + 2, G)
        cv.vline(sx + 2, sy, sy + 2, G)
        cv.set(sx + 1, sy, G)
        cv.set(sx + 1, sy + 2, G)
        cv.vline(sx + 4, sy, sy + 2, G)
        cv.set(sx + 5, sy + 1, G)
        cv.set(sx + 6, sy, G)
        cv.set(sx + 6, sy + 2, G)
    elif mode == "matrix":
        for col in range(0, 7, 2):
            cv.set(sx + col, sy + ((frame + col) % 4), G)
            cv.set(sx + col, sy + ((frame + col + 2) % 4), C)
    elif mode == "error":
        cv.rect(ox + 2, oy + 4, 9, 5, hx("#450A0A"))
        for d in range(3):
            cv.set(sx + d, sy + d, R)
            cv.set(sx + 2 - d, sy + d, R)
            cv.set(sx + 4 + d, sy + d, R)
            cv.set(sx + 6 - d, sy + d, R)
    elif mode == "sleep":
        cv.hline(sx, sx + 1, sy + 2, hx("#475569"))
        cv.hline(sx + 5, sx + 6, sy + 2, hx("#475569"))
    if mode != "sleep":
        cv.hline(ox + 3, ox + 4, oy + 11, D)
        cv.hline(ox + 8, ox + 9, oy + 11, D)
        if frame % 2 == 0:
            cv.set(ox + 6, oy + 11, C)


def draw_molty_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "normal", frame: int = 0, compact: bool = False):
    R, H, D, G, E = hx("#E11D48"), hx("#FB7185"), hx("#9F1239"), hx("#FBBF24"), hx("#090B10")
    if compact:
        rows = [".H....H.", "..RRRR..", "HRERRERH", "RRRRRRRR", "..RRRR..", "..DDDD..", ".D.DD.D."]
        cv.pattern(ox, oy, rows, {"R": R, "H": H, "D": D, "E": E})
        return
    ant_dy = frame % 2
    cv.line(ox + 4, oy + 2, ox + 1, oy - 1 + ant_dy, H)
    cv.line(ox + 8, oy + 2, ox + 11, oy - 1 + (1 - ant_dy), H)
    rows = [
        "HH..HHHHH..HH",
        "HRH.HRRRH.HRH",
        "HRR.RERER.RRH",
        ".RRHRRRRRHRR.",
        "..RRRRRRRRR..",
        "...RRRRRRR...",
        "...DDDDDDD...",
        "....RRRRR....",
        "...DDRRRDD...",
        "..DD.DDD.DD..",
    ]
    if mood == "sleep":
        rows[2] = ".RR.RRRRR.RR."
        rows[3] = "..RHEEREEHR.."
    elif mood == "happy":
        rows[0] = "GG..HHHHH..GG"
    elif mood == "cross":
        rows[2] = ".RR.EEREE.RR."
    cv.pattern(ox, oy + 2, rows, {"R": R, "H": H, "D": D, "E": E, "G": G})


def draw_copilot_sprite(cv: PixCanvas, ox: int, oy: int, mode: str = "normal", frame: int = 0, compact: bool = False):
    P, L, D, V, T, W = hx("#6E40C9"), hx("#A78BFA"), hx("#4C1D95"), hx("#0F172A"), hx("#2DD4BF"), hx("#CCFBF1")
    if compact:
        rows = ["..LLLL..", ".PTWWTP.", "PPPPPPPP", "PVVTTVVP", ".PVVVVP."]
        cv.pattern(ox, oy, rows, {"P": P, "L": L, "V": V, "T": T, "W": W})
        return
    if mode == "sleep":
        helmet = ["...LLLLLL...", "..LTTWWTTL..", ".PPPPPPPPPP.", ".PVVVVVVVVP.", "DPVVVVVVVVPD", "DPVTTVVTTVPD", ".PVVVVVVVVP.", "..DDDDDDDD.."]
    else:
        helmet = ["...LLLLLL...", "..LPPPPPPPL.", ".PPPPPPPPPP.", ".PVVVVVVVVP.", "DPVTTVVTTVPD", "DPVTWVVTWVPD", ".PVVVVVVVVP.", "..DDDDDDDD.."]
    cv.pattern(ox, oy, helmet, {"P": P, "L": L, "D": D, "V": V, "T": T, "W": W})
    if mode == "scan":
        cv.rect(ox + 3 + ([0, 2, 4, 2][frame % 4]), oy + 4, 2, 2, W)
    elif mode == "error":
        cv.rect(ox + 3, oy + 4, 2, 2, hx("#F43F5E"))
        cv.rect(ox + 7, oy + 4, 2, 2, hx("#F43F5E"))


def draw_deepseek_sprite(cv: PixCanvas, ox: int, oy: int, eye: str = "normal", tail_dy: int = 0, spout: int = 0, compact: bool = False):
    B, H, D, W, E = hx("#4D6BFE"), hx("#7DD3FC"), hx("#2B44C7"), hx("#EEF4FF"), hx("#0F172A")
    if compact:
        rows = ["..HHHHH...", ".BBBBBBB..", "BBBEBBBB.B", "BBBBBBBBBB", ".WWWWWWW.."]
        cv.pattern(ox, oy, rows, {"B": B, "H": H, "W": W, "E": E})
        if spout:
            cv.set(ox + 4, oy - 2, H)
        return
    rows = [
        "...HHHHHHH.....",
        "..HBBBBBBBH....",
        ".HBBBBBBBBBB...",
        ".BBBEBBBBBBBB..",
        "BBBBBBBBBBBBBB.",
        "BBBBBBBBBBBBB..",
        ".WWWWWWWWBBB...",
        "..WWWWWWWWDD...",
        "...DDDDDDDD....",
    ]
    if eye == "sleep":
        rows[3] = ".BBBBBBBBBBBB.."
        rows[4] = "BBBEEBBBBBBBBB."
    elif eye == "cross":
        rows[3] = ".BBEEBBBBBBBB.."
    cv.pattern(ox, oy, rows, {"B": B, "H": H, "D": D, "W": W, "E": E})
    ty = oy + 4 + tail_dy
    cv.rect(ox + 13, ty, 2, 2, B)
    cv.set(ox + 15, ty - 1, H)
    cv.set(ox + 15, ty + 2, D)
    cv.rect(ox + 6, oy + 7, 3, 2, D)
    if spout == 1:
        cv.vline(ox + 6, oy - 3, oy - 1, H)
        cv.set(ox + 5, oy - 3, H)
        cv.set(ox + 7, oy - 3, H)
    elif spout == 2:
        cv.set(ox + 4, oy - 4, H)
        cv.set(ox + 8, oy - 4, H)
        cv.set(ox + 6, oy - 2, H)


def draw_ollama_sprite(cv: PixCanvas, ox: int, oy: int, eye: str = "normal", ear_twitch: int = 0, neck_extra: int = 0, compact: bool = False):
    W, S, E, P = hx("#FAFAFC"), hx("#CBD5E1"), hx("#18181B"), hx("#FDA4AF")
    if compact:
        rows = [".W....W.", ".WW..WW.", ".WWWWWW.", "WWEWWEWW", "WWWWWWWW", ".SSSSSS."]
        if eye == "left":
            rows[3] = "WEWWWEWW"
        elif eye == "right":
            rows[3] = "WWWEWWEW"
        cv.pattern(ox, oy, rows, {"W": W, "S": S, "E": E})
        return
    cv.rect(ox + 2, oy + (1 if ear_twitch else 0), 2, 3, W)
    cv.rect(ox + 8, oy, 2, 3, W)
    cv.set(ox + 3, oy + 2, P)
    cv.set(ox + 8, oy + 2, P)
    head = ["..WWWWWWWW..", ".WWWWWWWWWW.", ".WWEWWWWWEW.", ".WWWWEEWWWW.", ".WWPWWWWPWW.", "..WWWWWWWW.."]
    if eye == "sleep":
        head[2] = ".WWWWWWWWWW."
        head[3] = ".WWEEWWEEWW."
    elif eye == "happy":
        head[4] = ".PPWWWWWWPP."
    elif eye == "stubborn":
        head[2] = ".WWWWWWEEWW."
        head[3] = ".WWWWWWWWEE."
    cv.pattern(ox, oy + 3, head, {"W": W, "S": S, "E": E, "P": P})
    ny = oy + 9
    for i in range(2 + neck_extra):
        cv.hline(ox + 3, ox + 8, ny + i, W if i % 2 == 0 else S)
    by = ny + 2 + neck_extra
    if eye == "sleep":
        cv.rect(ox + 1, by - 1, 11, 3, W)
        cv.hline(ox + 2, ox + 11, by + 2, S)
    else:
        cv.rect(ox + 2, by, 9, 3, W)
        cv.hline(ox + 2, ox + 10, by + 2, S)
        cv.set(ox + 3, by + 3, S)
        cv.set(ox + 9, by + 3, S)


def draw_huggy_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "smile", hands: str = "wave", frame: int = 0, compact: bool = False):
    Y, H, D, E, P = hx("#FFD21E"), hx("#FEF08A"), hx("#F59E0B"), hx("#1C1917"), hx("#FB7185")
    if compact:
        rows = ["..HHHH..", ".YYYYYY.", "YYEYYEYY", "YPYYYYPY", ".YYEEYY.", "..DDDD.."]
        cv.pattern(ox, oy, rows, {"Y": Y, "H": H, "D": D, "E": E, "P": P})
        return
    face = [
        "...HHHHHH...",
        "..HYYYYYYH..",
        ".HYYYYYYYYH.",
        "YYYYYYYYYYYY",
        "YYEYYYYYYEYY",
        "YYYYYYYYYYYY",
        "YPPYEYYEYPPY",
        "YYYYYEEYYYYY",
        ".YYYYYYYYYY.",
        "..DDDDDDDD..",
    ]
    if mood == "wink":
        face[4] = "YYEEYYYYEEYY"
    elif mood == "sleep":
        face[4] = "YYYYYYYYYYYY"
        face[5] = "YYEEYYYYEEYY"
        face[6] = "YPPYYYYYYPPY"
    elif mood == "shy":
        face[6] = "YPPYYYYYYPPY"
        face[7] = "YYYYEEEEYYYY"
    cv.pattern(ox, oy, face, {"Y": Y, "H": H, "D": D, "E": E, "P": P})
    if hands == "wave":
        cv.rect(ox - 2, oy + 6, 3, 3, H)
        cv.rect(ox + 11, oy + 5 - (frame % 2), 3, 3, H)
    elif hands == "open":
        cv.rect(ox - 3, oy + 4, 3, 4, H)
        cv.rect(ox + 12, oy + 4, 3, 4, H)
    elif hands == "clasp":
        cv.rect(ox + 2, oy + 6, 3, 3, H)
        cv.rect(ox + 7, oy + 6, 3, 3, H)
    elif hands == "juggle":
        cv.rect(ox - 2, oy + (3 if frame % 2 == 0 else 5), 3, 3, H)
        cv.rect(ox + 11, oy + (5 if frame % 2 == 0 else 3), 3, 3, H)


def draw_lechat_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "normal", frame: int = 0, compact: bool = False):
    G, O, R, W, E = hx("#FFB800"), hx("#FF7000"), hx("#E11D48"), hx("#FFF7ED"), hx("#18181B")
    if compact:
        rows = ["G......G", "GG....GG", "GGGGGGGG", "OOEOOEOO", "OOOOOOOO", ".RRRRRR."]
        cv.pattern(ox, oy, rows, {"G": G, "O": O, "R": R, "E": E})
        return
    cat = [
        "GG.......GG.",
        "GGG.....GGG.",
        "GGGGGGGGGGG.",
        "GGGGGGGGGGG.",
        "OOEEOOOEEOO.",
        "OOOOOWOOOOO.",
        "OOOOOOOOOOO.",
        "RRRRRRRRRRR.",
        ".RRRRRRRRR..",
        "..RR...RR...",
    ]
    if mood == "sleep":
        cat[4] = "OOOOOOOOOOO."
        cat[5] = "OOEEOOOEEOO."
        cat[9] = "..RRRRRRR..."
    elif mood == "happy":
        cat[5] = "OOWOOWOOWOO."
    cv.pattern(ox, oy, cat, {"G": G, "O": O, "R": R, "W": W, "E": E})
    tx = ox + 11 + (frame % 2)
    cv.vline(tx, oy + 3, oy + 7, R)
    cv.set(tx + 1, oy + 2, G)


def draw_qwen_capy_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "normal", frame: int = 0, compact: bool = False):
    """
    Alibaba Qwen Official Mascot: Chill Brown Capybara wearing signature #615CED Qwen Purple Hoodie!
    Includes head-balanced tangerine orange in busy/sleep poses!
    """
    B, H, S, Q, L, O, G, E = (
        hx("#B47B4E"),
        hx("#D6A172"),
        hx("#784B2A"),
        hx("#615CED"),
        hx("#A78BFA"),
        hx("#FB923C"),
        hx("#4ADE80"),
        hx("#18181B"),
    )
    if compact:
        rows = [
            ".SS....SS.",
            ".HHHHHHHH.",
            "BBEEBBSSBB",
            "BBBBBBSSBB",
            ".QQQQQQQQ.",
            ".QQLQQLQQ.",
        ]
        cv.pattern(ox, oy, rows, {"B": B, "H": H, "S": S, "Q": Q, "L": L, "E": E})
        return

    # Optional tangerine orange balanced on flat capybara head!
    if mood in ("sleep", "busy", "happy"):
        cv.set(ox + 5, oy - 2, G)
        cv.rect(ox + 4, oy - 1, 3, 2, O)

    capy = [
        ".SS......SS..",
        ".SHHHHHHHHS..",
        "HBBBBBBBBBBH.",
        "BBEEBBBBSSBB.",
        "BBBBBBBBSSSSB",
        "BBBBBBBBESSSB",
        ".BBBBBBBSSBB.",
        ".QQQQQQQQQQ..",
        "QQQLQQQQLQQQ.",
        "QQQQQQQQQQQQ.",
        ".SS......SS..",
    ]
    if mood == "sleep":
        capy[3] = "BBBBBBBBSSBB."
        capy[4] = "BBEEBBBBSSSSB"
    elif mood == "error":
        capy[3] = "BBEBBBBESSBB."
    cv.pattern(ox, oy + 1, capy, {"B": B, "H": H, "S": S, "Q": Q, "L": L, "E": E})


def draw_hailuo_shell_sprite(cv: PixCanvas, ox: int, oy: int, mode: str = "normal", frame: int = 0, compact: bool = False):
    """
    Hailuo Video (海螺视频):
    Dedicated marine spiral conch shell in Ocean Cyan (#06B6D4) -> Cobalt (#3B82F6) -> Coral Pearl (#FB7185) -> Cinema Gold (#FDE047),
    with peeking pearl spirit eyes & film-prism sparkles!
    """
    C, B, P, G, W, E = hx("#06B6D4"), hx("#3B82F6"), hx("#FB7185"), hx("#FDE047"), hx("#FFF1F2"), hx("#0F172A")
    if compact:
        rows = ["...CC...", "..CBBC..", ".CBPPBC.", "CBPWWPBC", "BBBBPPPP", ".BBBBPP."]
        cv.pattern(ox, oy, rows, {"C": C, "B": B, "P": P, "W": W})
        return

    conch = [
        ".....CC.....",
        "....CBBC....",
        "...CBPPBC...",
        "..CBPPPPBC..",
        ".CBPWWWWPBC.",
        "CBPBBBBBBPBC",
        "BBPBWWWWBPBB",
        "BBPWEWWEWPBB",
        ".BBWWWWWWPP.",
        "..BBBBPPPP..",
    ]
    if mode == "sleep":
        conch[7] = "BBPWWWWWWPBB"
        conch[8] = ".BBWEEWEEPP."
    elif mode == "error":
        W = hx("#FECDD3")
    cv.pattern(ox, oy, conch, {"C": C, "B": B, "P": P, "W": W, "E": E})
    if mode in ("wave", "busy"):
        # Cinema star sparkle beside shell
        sx, sy = ox + 13, oy + 2 + (frame % 2)
        cv.set(sx, sy, G)
        cv.set(sx - 1, sy, C)
        cv.set(sx + 1, sy, P)
        cv.set(sx, sy - 1, W)
        cv.set(sx, sy + 1, G)


def draw_qwen_emblem_symbol(cv: PixCanvas, ox: int, oy: int, mode: str = "normal", frame: int = 0, compact: bool = False):
    """
    Alibaba Qwen Official Geometric Brand Emblem (#615CED):
    Pure 6-sided interlocking Mobius ribbon star-ring (NO cartoon eyes!).
    """
    Q, L, D, K = hx("#615CED"), hx("#A78BFA"), hx("#3730A3"), hx("#121026")
    if mode == "error":
        Q, L = hx("#EF4444"), hx("#FCA5A5")
    elif mode == "sleep":
        L = Q
    if compact:
        rows = ["..LLQQ..", ".LQQKKQ.", "LQKKLLQD", "DQLLKKQD", ".DQKKQD.", "..QQDD.."]
        cv.pattern(ox, oy, rows, {"Q": Q, "L": L, "D": D, "K": K})
        return

    emblem = [
        "...LLLQQQ...",
        "..LLQQQQDD..",
        ".LLQKKKKQDD.",
        "LLQKKLLKKQDD",
        "LQKKLKKLKKQD",
        "LQKKKKKKKKQD",
        "DQKKLKKLKKQL",
        "DDQKKLLKKQLL",
        ".DDQKKKKQLL.",
        "..DDQQQQLL..",
        "...QQQLLL...",
    ]
    cmap = {"Q": L if frame == 1 else Q, "L": Q if frame == 2 else L, "D": D, "K": K}
    cv.pattern(ox, oy, emblem, cmap)


def draw_minimax_wave_symbol(cv: PixCanvas, ox: int, oy: int, mode: str = "normal", frame: int = 0, compact: bool = False):
    """
    MiniMax Official Rebranded Geometric Waveform Symbol (NO conch shell, NO eyes!):
    5 dynamic rounded vertical spectrum pillars blending Orange-Red (#FF5530), Magenta (#E73562),
    Electric Violet (#7657FF), and Neon Yellow-Green (#F4F55C) on a dark slate acoustic tile.
    """
    O, R, V, Y, K = hx("#FF5530"), hx("#E73562"), hx("#7657FF"), hx("#F4F55C"), hx("#141722")
    if mode == "error":
        O = R = V = Y = hx("#EF4444")
    if compact:
        rows = [
            ".KKKKKK.",
            "KORVYROK",
            "KORVYROK",
            "KORVYROK",
            "K.R..R.K",
            ".KKKKKK.",
        ]
        cv.pattern(ox, oy, rows, {"O": O, "R": R, "V": V, "Y": Y, "K": K})
        return

    # Rounded dark acoustic badge backing so all 5 neon bars unite into one cohesive icon
    cv.rect(ox + 1, oy + 1, 10, 10, K)
    heights_seq = [
        (4, 8, 6, 8, 4),
        (6, 6, 9, 5, 6),
        (8, 5, 6, 9, 5),
        (5, 9, 7, 6, 7),
    ]
    hs = (2, 4, 3, 4, 2) if mode == "sleep" else heights_seq[frame % 4]
    cols = [O, R, V, Y, R]
    for i, bh in enumerate(hs):
        bx = ox + 2 + i * 2
        y_top = oy + 6 - bh // 2
        y_bot = y_top + bh - 1
        cv.vline(bx, y_top, y_bot, cols[(i + (frame if mode == "wave" else 0)) % 5])


def draw_glm_bubble_sprite(cv: PixCanvas, ox: int, oy: int, mode: str = "normal", frame: int = 0, compact: bool = False):
    """
    Zhipu AI / ChatGLM (智谱清言 / Z.ai):
    Official #3859FF tech-blue rounded chat-bubble companion with lively white multimodal eyes + Z.ai spark!
    """
    B, H, D, W, C = hx("#3859FF"), hx("#60A5FA"), hx("#1E3A8A"), hx("#FFFFFF"), hx("#38BDF8")
    if compact:
        rows = [
            ".HHHHHH.",
            "HBBBBBBH",
            "BBWBBWBB",
            "BBWBBWBB",
            "BBBBBBBB",
            "BBDDDD..",
        ]
        cv.pattern(ox, oy, rows, {"B": B, "H": H, "D": D, "W": W})
        return

    bubble = [
        "..HHHHHHHH..",
        ".HBBBBBBBBH.",
        "HBBBBBBBBBBH",
        "BBBBBBBBBBBB",
        "BBBWBBBBWBBB",
        "BBBWBBBBWBBB",
        "BBBBBBBBBBBB",
        "DBBBBBBBBBBD",
        ".DBBBBBBBBD.",
        ".DBBBDDDDD..",
        ".DD.........",
    ]
    if mode == "sleep":
        bubble[4] = "BBBBBBBBBBBB"
        bubble[5] = "BBBWWBBWWBBB"
    elif mode == "scan":
        # Multimodal vision eye shift
        if frame % 2 == 0:
            bubble[4] = "BBWBBBBWBBBB"
            bubble[5] = "BBWBBBBWBBBB"
        else:
            bubble[4] = "BBBBWBBBBWBB"
            bubble[5] = "BBBBWBBBBWBB"
    elif mode == "error":
        W = hx("#F43F5E")
    cv.pattern(ox, oy, bubble, {"B": B, "H": H, "D": D, "W": W})

    # Subtle Z.ai mini lightning Z crest on busy/happy
    if mode in ("scan", "happy"):
        zx, zy = ox + 10, oy - 2
        cv.hline(zx, zx + 2, zy, C)
        cv.set(zx + 1, zy + 1, W)
        cv.hline(zx, zx + 2, zy + 2, C)


def draw_yuanbao_sprite(cv: PixCanvas, ox: int, oy: int, mode: str = "normal", frame: int = 0, compact: bool = False):
    """
    Tencent Yuanbao (腾讯元宝):
    Refreshed pure Emerald-Green (#00C268) & White (#FFFFFF) boat-shaped Tai-Chi ingot with expressive blinking/smiling big eyes!
    """
    G, H, D, W, E = hx("#00C268"), hx("#6EE7B7"), hx("#059669"), hx("#FFFFFF"), hx("#091E14")
    if compact:
        rows = [
            "..HHHH..",
            "WWGGGGWW",
            "WWGEGEWW",
            ".GGGGGG.",
            "..DDDD..",
        ]
        cv.pattern(ox, oy, rows, {"G": G, "H": H, "D": D, "W": W, "E": E})
        return

    ingot = [
        "....HHHH....",
        "...HGGGGH...",
        "WW.GGGGGG.WW",
        "WWWGGGGGGWWW",
        "WWWGWGGWGWWW",
        ".WWGEGGEGWW.",
        ".GGGGGGGGGG.",
        "..GGGGGGGG..",
        "...DDDDDD...",
    ]
    if mode == "sleep":
        ingot[4] = "WWWGGGGGGWWW"
        ingot[5] = ".WWGEEGEEWW."
    elif mode == "wink" or (mode == "normal" and frame == 3):
        ingot[4] = "WWWGGGGGGWWW"
        ingot[5] = ".WWGEEGEGWW."
    elif mode == "error":
        E = hx("#F43F5E")
    cv.pattern(ox, oy + 1, ingot, {"G": G, "H": H, "D": D, "W": W, "E": E})


def draw_coze_sprite(cv: PixCanvas, ox: int, oy: int, mode: str = "normal", frame: int = 0, compact: bool = False):
    """
    ByteDance Coze Bot (扣子):
    Playful blue-purple-pink gradient computer ghost-robot with dark visor face & wavy hovering skirt!
    """
    B, P, K, W, V, C = hx("#4D53E8"), hx("#A855F7"), hx("#EC4899"), hx("#F8FAFC"), hx("#131629"), hx("#38BDF8")
    if compact:
        rows = [
            "..BBBB..",
            ".BWWWWB.",
            "BWVCCVWB",
            "BWWWWWWB",
            "PPPPPPPP",
            "P.PP.PP.",
        ]
        cv.pattern(ox, oy, rows, {"B": B, "P": P, "W": W, "V": V, "C": C})
        return

    ghost = [
        "....BBBB....",
        "..BBWWWWBB..",
        ".BWWWWWWWWB.",
        "BWWVVVVVVWWB",
        "BWWVCVVCVWWB",
        "BWWVVVVVVWWB",
        "PWWWWWWWWWWP",
        "PPWWWWWWWWPP",
        "PPKKKKKKKKPP",
        "PKK.KKKK.KKP",
    ]
    if mode == "sleep":
        ghost[4] = "BWWVVVVVVWWB"
        ghost[5] = "BWWVCCVCCWWB"
    elif mode == "error":
        C = hx("#F43F5E")
    elif frame % 2 == 1:
        ghost[9] = ".KKP.KK.PKK."
    cv.pattern(ox, oy, ghost, {"B": B, "P": P, "K": K, "W": W, "V": V, "C": C})


def draw_doubao_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "normal", frame: int = 0, compact: bool = False):
    """
    ByteDance Doubao (豆包):
    Soft cream steamed-bun buddy wearing Doubao's #1E37FC vibrant blue beret/headset cap & rosy cheeks!
    """
    B, H, W, S, P, E = hx("#1E37FC"), hx("#60A5FA"), hx("#FFFBEB"), hx("#FDE68A"), hx("#FB7185"), hx("#172554")
    if compact:
        rows = [
            "..HHHH..",
            ".BBBBBB.",
            "WWWWWWWW",
            "WWEWWEWW",
            "WPWWWWPW",
            ".SSSSSS.",
        ]
        cv.pattern(ox, oy, rows, {"B": B, "H": H, "W": W, "S": S, "P": P, "E": E})
        return

    bun = [
        "...HHHHHH...",
        "..HBBBBBBH..",
        ".BBBBBBBBBB.",
        ".WWWWWWWWWW.",
        "BWWWWWWWWWWB",
        "BWWEYYYYWEWB",
        "WWPPWWWWPPWW",
        "WWWWYEEYWWWW",
        ".WWWWWWWWWW.",
        "..SSSSSSSS..",
    ]
    bun[5] = "BWWEWWWWWEWB"
    bun[7] = "WWWWWWWWWWWW"
    if mood == "happy":
        bun[5] = "BWWEEWWWEEWB"
        bun[7] = "WWWW.EE.WWWW".replace(".", "W")
        bun[6] = "WWPPWEEWPPWW"
    elif mood == "sleep":
        bun[5] = "BWWWWWWWWWWB"
        bun[6] = "WWPPEWWEEPWW"
    elif mood == "error":
        bun[5] = "BWWEWWWWWEWB"
        bun[7] = "WWWWEEEEWWWW"
    cv.pattern(ox, oy, bun, {"B": B, "H": H, "W": W, "S": S, "P": P, "E": E})


# --- Pure 2026 Kinetic Brand Symbols (NO Fake Cartoon Eyes!) ---

def draw_kimi_symbol(cv: PixCanvas, ox: int, oy: int, mode: str = "normal", frame: int = 0, compact: bool = False):
    """
    Moonshot Kimi Official Minimalist Mark:
    Pure dark rounded tile with crisp white 'K' building-block glyph + signature Kimi Sky-Blue dot (#38BDF8)!
    """
    K, B, W, C = hx("#0F172A"), hx("#1E293B"), hx("#F8FAFC"), hx("#38BDF8")
    if mode == "error":
        C = hx("#F43F5E")
    elif mode == "sleep":
        W = hx("#64748B")
    if compact:
        rows = [
            ".KKKKKK.",
            "KKWKKCKK",
            "KKWWKKKK",
            "KKWKWKKK",
            "KKWKKWKK",
            ".KKKKKK.",
        ]
        cv.pattern(ox, oy, rows, {"K": K, "W": W, "C": C})
        return

    tile = [
        "..BBBBBBBB..",
        ".BKKKKKKKKB.",
        "BKKWWKKKCCKB",
        "BKKWWKKKCCKB",
        "BKKWWKWWKKKB",
        "BKKWWWWKKKKB",
        "BKKWWKWWKKKB",
        "BKKWWKKWWKKB",
        "BKKKKKKKKKKB",
        ".BBBBBBBBBB.",
    ]
    cv.pattern(ox, oy, tile, {"K": K, "B": B, "W": W, "C": W if frame == 1 else C})


def draw_perplexity_symbol(cv: PixCanvas, ox: int, oy: int, mode: str = "normal", frame: int = 0, compact: bool = False):
    """Pure #20B8CD Perplexity 8-point isometric folded-book asterisk (NO fake eyes)."""
    T, H, D, K = hx("#20B8CD"), hx("#99F6E4"), hx("#134E5E"), hx("#0F172A")
    if mode == "error":
        T, H = hx("#EF4444"), hx("#FCA5A5")
    elif mode == "sleep":
        H = T
    if compact:
        rows = ["...HH...", "H.HTTH.H", ".HTKKTH.", "HTTKKTTH", ".HTKKTH.", "D.DTTD.D", "...DD..."]
        cv.pattern(ox, oy, rows, {"T": T, "H": H, "D": D, "K": K})
        return
    compass = [
        ".....HH.....",
        ".H...TT...H.",
        ".HH.HTTH.HH.",
        "..HHTKKTHH..",
        "..TTKKKKTT..",
        "HTTTKKKKTTTH",
        "..TTKKKKTT..",
        "..DDTKKTDD..",
        ".DD.DTTD.DD.",
        ".D...DD...D.",
        ".....DD.....",
    ]
    cv.pattern(ox, oy, compass, {"T": H if frame == 2 else T, "H": T if frame == 1 else H, "D": D, "K": K})


def draw_gemini_2026_spark(cv: PixCanvas, ox: int, oy: int, mode: str = "normal", frame: int = 0, compact: bool = False):
    """
    Google Gemini 2025-2026 Official 4-Color Gradient Spark!
    Seamless blend of Google Blue (#4285F4), Red (#EA4335), Yellow (#FBBC04), and Green (#34A853).
    NO fake eyes. Rotates color spectrum smoothly across frames!
    """
    palette_cycle = [
        hx("#EA4335"),  # Red (top)
        hx("#FBBC04"),  # Yellow (right)
        hx("#34A853"),  # Green (bottom)
        hx("#4285F4"),  # Blue (left)
    ]
    rot = frame % 4 if mode != "sleep" else 0
    C_TOP = palette_cycle[(0 + rot) % 4]
    C_RIGHT = palette_cycle[(1 + rot) % 4]
    C_BOT = palette_cycle[(2 + rot) % 4]
    C_LEFT = palette_cycle[(3 + rot) % 4]
    C_CORE = hx("#F8FAFC") if mode != "error" else hx("#F43F5E")

    if compact:
        rows = [
            "...T...",
            "..TTT..",
            ".LTCTR.",
            "LLCCCRR",
            ".LBCBR.",
            "..BBB..",
            "...B...",
        ]
        cv.pattern(ox, oy, rows, {"T": C_TOP, "R": C_RIGHT, "B": C_BOT, "L": C_LEFT, "C": C_CORE})
        return

    spark = [
        ".....T.....",
        "....TTT....",
        "....TTT....",
        "...LTTTR...",
        ".LLLTTTRRR.",
        "LLLLCCCRRRR",
        ".LLLBBBRRR.",
        "...LBBBR...",
        "....BBB....",
        "....BBB....",
        ".....B.....",
    ]
    cv.pattern(ox, oy, spark, {"T": C_TOP, "R": C_RIGHT, "B": C_BOT, "L": C_LEFT, "C": C_CORE})


def draw_nano_banana_easter_egg(cv: PixCanvas, ox: int, oy: int):
    """Tiny glowing pixel 'Nano Banana' tribute for Gemini's AFK Sleep Easter egg!"""
    Y, H, D = hx("#FACC15"), hx("#FEF08A"), hx("#CA8A04")
    banana = [
        ".....HH",
        "....HY.",
        "...HYY.",
        ".HHYYD.",
        "HYYYD..",
        ".DDD...",
    ]
    cv.pattern(ox, oy, banana, {"Y": Y, "H": H, "D": D})


def draw_chatgpt_2026_symbol(cv: PixCanvas, ox: int, oy: int, mode: str = "normal", frame: int = 0, compact: bool = False):
    """
    OpenAI ChatGPT Feb 2025-2026 Rebrand:
    - Normal: Pure Monochrome OpenAI Black (#0F0F0F) & Off-White (#FAFAFA) Blossom knot with open center (ZERO green, ZERO fake eyes!)
    - Voice / Busy / Click: Fluid Sky-Blue Watercolor Voice Orb (#38BDF8 / #7DD3FC / #E0F2FE)!
    """
    K, W, S = hx("#0F0F0F"), hx("#FAFAFA"), hx("#CBD5E1")
    B1, B2, B3 = hx("#0284C7"), hx("#38BDF8"), hx("#BAE6FD")

    if compact:
        rows = ["..WWSS..", ".WKKKKW.", "WKKWWKKW", "WKKWWKKW", ".WKKKKW.", "..SSWW.."]
        cv.pattern(ox, oy, rows, {"K": K, "W": W, "S": S})
        return

    if mode in ("voice", "busy", "happy"):
        # ChatGPT Advanced Voice Sky-Blue Watercolor Fluid Orb!
        orb = [
            "...BBBBBB...",
            "..BCCCCCCB..",
            ".BCCCCWWWWB.",
            "BCCCWWWWWWCB",
            "BCCWWWWCCCCB",
            "BCWWWCCCCCCB",
            "BCCCCCCCCDDB",
            ".BCCCCCCDBB.",
            "..BDDDDDBB..",
            "...BBBBBB...",
        ]
        cols = [B1, B2, B3]
        cv.pattern(
            ox,
            oy + 1,
            orb,
            {
                "B": cols[frame % 3],
                "C": cols[(frame + 1) % 3],
                "W": B3 if frame % 2 else W,
                "D": B1,
            },
        )
        return

    if mode == "sleep":
        # Minimalist ChatGPT breathing monochrome dot
        cv.disc(ox + 5, oy + 6, 3.5, W)
        cv.disc(ox + 5, oy + 6, 1.5, K)
        return

    # Pure Monochrome 6-Petal Interlocking Blossom Knot (6 distinct outer lobes, OpenAI Black & Off-White)
    blossom = [
        "..WWW.WWW..",
        ".WWWWKWWWW.",
        ".WWKKKKKWW.",
        "WWKKWWWKKWW",
        "WWKWWKKWKWW",
        ".KKWKKKWKK.",
        "WWKWKKWWKWW",
        "WWKKWWWKKWW",
        ".WWKKKKKWW.",
        ".WWWWKWWWW.",
        "..WWW.WWW..",
    ]
    # Keep top/bottom middle notch (0,5) and (10,5) filled with K so there is zero inner outline hole
    blossom[0] = "..WWWKWWW.."
    blossom[10] = "..WWWKWWW.."
    if mode == "error":
        W = hx("#FCA5A5")
    cv.pattern(ox, oy, blossom, {"W": S if frame == 2 else W, "K": K})


def draw_grok_build_cube(cv: PixCanvas, ox: int, oy: int, mode: str = "normal", frame: int = 0, compact: bool = False):
    """
    Grok Build (Nov 30, 2026 Rebrand of Cursor under SpaceXSI):
    Retains the iconic geometric monochrome isometric origami cube (NO fake eyes!) + SpaceX/Grok orbital seam pulse.
    """
    W, S, K, C, D = hx("#F8FAFC"), hx("#94A3B8"), hx("#111318"), hx("#38BDF8"), hx("#475569")
    if compact:
        rows = ["...WW...", ".WWWWWW.", "KKKWWSSS", "KKKKKSSS", "KKKKKSSS", ".KKKSSS.", "...KS..."]
        cv.pattern(ox, oy, rows, {"W": W, "S": S, "K": K})
        return

    shift = (frame % 2) if mode == "spin" else 0
    top = [".....WW.....", "...WWWWWW...", ".WWWWWWWWWW.", "WWWWWWWWWWWW"]
    bottom = [
        "KKKKKWWSSSSS",
        "KKKKKWWSSSSS",
        "KKKKKWSSSSSD",
        "KKKKKSSSSDDD",
        ".KKKKSSSDDD.",
        "...KKSSDD...",
        ".....KD.....",
    ]
    cv.pattern(ox + shift, oy, top, {"W": W})
    if mode == "spin":
        cv.hline(ox + 1, ox + 10, oy + 4, C)
    elif mode == "error":
        cv.hline(ox + 1, ox + 10, oy + 4, hx("#F43F5E"))
    cv.pattern(ox, oy + 4 + (1 if mode == "spin" and frame == 1 else 0), bottom, {"W": W, "S": S, "K": K, "D": D})


def draw_grok_singularity(cv: PixCanvas, ox: int, oy: int, mode: str = "normal", frame: int = 0, compact: bool = False):
    """
    xAI Grok Pure Minimalist Black-Hole Singularity & 45-degree Accretion Slash (NO fake eyes!).
    """
    K, W, S, A = hx("#0F1117"), hx("#F8FAFC"), hx("#94A3B8"), hx("#F59E0B")
    if compact:
        rows = [".....WW", "..KKKKW", ".KKKWKK", ".KKWKK.", "WKKKK..", "WW....."]
        cv.pattern(ox, oy, rows, {"K": K, "W": W})
        return

    ring = [
        "...SSSSSS...",
        "..SKKKKKKS..",
        ".SKKKKKKKKS.",
        "SKKKKKKKKKKS",
        "SKKKKKKKKKKS",
        "SKKKKKKKKKKS",
        "SKKKKKKKKKKS",
        ".SKKKKKKKKS.",
        "..SKKKKKKS..",
        "...SSSSSS...",
    ]
    cv.pattern(ox, oy + 1, ring, {"K": K, "S": hx("#F43F5E") if mode == "error" else S})
    # Razor-sharp 45-degree accretion slash
    cv.line(ox, oy + 11, ox + 11, oy, W)
    cv.line(ox + 1, oy + 11, ox + 12, oy, W)
    if mode != "sleep":
        px = ox + 2 + (frame * 3) % 9
        py = oy + 10 - (frame * 3) % 9
        cv.rect(px, py, 2, 2, A if frame % 2 else hx("#38BDF8"))


# ---------------------------------------------------------------------------
# Pack 2 (`trendy_ip`): 12 Trending Cute & Pop IP Pixel Renderers
# ---------------------------------------------------------------------------

def draw_sasumata_dart(cv: PixCanvas, prong_c, hi_c, shaft_c, pulse: bool = False):
    """Y-forked Chiikawa / Hachiware Sasumata (讨伐棒) spearhead pointing at (2, 2) hotspot!"""
    pts = [
        "PH...P..",
        "PH...PH.",
        ".PH.PH..",
        "..PHH...",
        "...PMM..",
        "....PMM.",
        ".....MD.",
        "......D.",
    ]
    cv.pattern(3, 3, pts, {"P": hi_c if pulse else prong_c, "H": hi_c, "M": prong_c, "D": shaft_c})


def draw_carrot_dart(cv: PixCanvas, pulse: bool = False):
    """Orange Carrot 'Zhang Tianzhong' (厌世胡萝卜张田中) pointer dart for Siamese Lipu!"""
    O, H, D, G = hx("#F97316"), hx("#FDBA74"), hx("#C2410C"), hx("#22C55E")
    pts = [
        "O.......",
        "OH......",
        "OHHO....",
        ".OHHOO..",
        "..OHDOO.",
        "...ODDG.",
        "....OGGG",
        ".....G.G",
    ]
    cv.pattern(3, 3, pts, {"O": H if pulse else O, "H": H, "D": D, "G": G})


def draw_pixel_heart(cv: PixCanvas, ox: int, oy: int, c1, c2):
    rows = [
        ".HH.MM.",
        "HHHMMMM",
        "HHMMMMM",
        ".HMMMM.",
        "..MMM..",
        "...M...",
    ]
    cv.pattern(ox, oy, rows, {"H": c1, "M": c2})


def draw_chiikawa_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "normal", frame: int = 0, compact: bool = False):
    """Chiikawa (吉伊): Snow-white round cub, tiny round ears, rosy blush, teary/squeezed eyes on click."""
    W, S, P, E, T = hx("#FFFFFF"), hx("#CBD5E1"), hx("#FDA4AF"), hx("#18181B"), hx("#38BDF8")
    if compact:
        rows = [
            "WW....WW",
            ".WWWWWW.",
            "WWEWWEWW",
            "WPPWWPPW",
            "WWWWWWWW",
            ".SSSSSS.",
        ]
        cv.pattern(ox, oy, rows, {"W": W, "S": S, "P": P, "E": E})
        return

    cub = [
        ".WW......WW.",
        "WWPW....WPWW",
        ".WWWWWWWWWW.",
        "WWWWWWWWWWWW",
        "WWWEWWWWWEWW",
        "WWWWWWWWWWWW",
        "WPPWWEEWWPPW",
        "WWWWWWWWWWWW",
        ".WWWWWWWWWW.",
        "..SSSSSSSS..",
    ]
    if mood == "happy":
        cub[4] = "WWETWWWWTEWW"
        cub[5] = "WWWWEEWEEWWW"
        cv.rect(ox - 1, oy + 5 - (frame % 2), 2, 2, W)
        cv.rect(ox + 11, oy + 5 - ((frame + 1) % 2), 2, 2, W)
    elif mood == "sleep":
        cub[4] = "WWWWWWWWWWWW"
        cub[5] = "WWWEEWWEEWWW"
    elif mood == "error":
        cub[4] = "WWTEWWWWETWW"
        cub[6] = "WPPWEEEEWPPW"
    cv.pattern(ox, oy, cub, {"W": W, "S": S, "P": P, "E": E, "T": T})


def draw_hachiware_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "normal", frame: int = 0, compact: bool = False):
    """Hachiware (小八): Pointed cat ears + signature sky-blue split V-bangs (八字蓝刘海) over white face."""
    B, L, W, S, P, E = hx("#5B9BD5"), hx("#93C5FD"), hx("#FFFFFF"), hx("#CBD5E1"), hx("#FDA4AF"), hx("#18181B")
    if compact:
        rows = [
            "BB....BB",
            "BBBWWBBB",
            "BWEWWEWB",
            "WPPWWPPW",
            "WWWWWWWW",
            ".SSSSSS.",
        ]
        cv.pattern(ox, oy, rows, {"B": B, "W": W, "S": S, "P": P, "E": E})
        return

    cat = [
        ".BB......BB.",
        "BLBB....BBLB",
        "BBBBWWWWBBBB",
        "BBBWWWWWWBBB",
        "BBWEWWWWWEBB",
        "WWWWWWWWWWWW",
        "WPPWWEEWWPPW",
        "WWWWWWWWWWWW",
        ".WWWWWWWWWW.",
        "..SSSSSSSS..",
    ]
    if mood == "happy":
        cat[4] = "BBWEEWWWEEBB"
    elif mood == "sleep":
        cat[4] = "BBWWWWWWWWBB"
        cat[5] = "WWWEEWWEEWWW"
    elif mood == "error":
        cat[6] = "WPPWEEEEWPPW"
    cv.pattern(ox, oy, cat, {"B": B, "L": L, "W": W, "S": S, "P": P, "E": E})
    if mood != "sleep":
        cv.rect(ox + 11, oy + 7 + (frame % 2), 2, 2, B)


def draw_usagi_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "normal", frame: int = 0, compact: bool = False):
    """Usagi (乌萨奇): Tall upright rabbit ears, cream-yellow fur, hyper energetic bounce."""
    Y, M, P, W, E = hx("#FEF08A"), hx("#FACC15"), hx("#FB7185"), hx("#FFFFFF"), hx("#18181B")
    if compact:
        rows = [
            ".YY..YY.",
            ".YP..PY.",
            "YYYYYYYY",
            "YYEYYEYY",
            "YPPYYPPY",
            ".MMMMMM.",
        ]
        cv.pattern(ox, oy, rows, {"Y": Y, "M": M, "P": P, "E": E})
        return

    ear_shift = (frame % 2) if mood in ("happy", "busy") else 0
    ears = [
        "..YY....YY..",
        "..YP....PY..",
        "..YP....PY..",
        "..YY....YY..",
    ]
    body = [
        ".YYYYYYYYYY.",
        "YYYYYYYYYYYY",
        "YYYEYYYYEYYY",
        "YPPYYEEYYPPY",
        "YYYYYYYYYYYY",
        ".YYYYYYYYYY.",
        "..MMMMMMMM..",
    ]
    if mood == "happy":
        body[2] = "YYYEEYYEEYYY"
        body[3] = "YPPYYPPYYPPY"
    elif mood == "sleep":
        body[2] = "YYYYYYYYYYYY"
        body[3] = "YYYEEYYEEYYY"
    elif mood == "error":
        body[3] = "YPPYEEEEYPPY"
    cv.pattern(ox + ear_shift, oy, ears, {"Y": Y, "P": P})
    cv.pattern(ox, oy + 4, body, {"Y": Y, "M": M, "P": P, "W": W, "E": E})


def draw_lulu_capy_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "normal", frame: int = 0, compact: bool = False):
    """Capybara Lulu (水豚噜噜): Round caramel-brown capybara, darker oval snout + 2 white front buck teeth!"""
    B, H, M, W, P, E = hx("#C68B59"), hx("#E6B88A"), hx("#8C5830"), hx("#FFFFFF"), hx("#FB7185"), hx("#1C1917")
    if compact:
        rows = [
            "MM....MM",
            "HBBBBBBH",
            "BEBBBBEB",
            "BPMMMMPB",
            "BBMWWMBB",
            ".MMMMMM.",
        ]
        cv.pattern(ox, oy, rows, {"B": B, "H": H, "M": M, "W": W, "P": P, "E": E})
        return

    lulu = [
        ".MM......MM.",
        ".MHBBBBBBHM.",
        "HBBBBBBBBBBH",
        "BBEBBBBBBBEB",
        "BPPBMMMMBPPB",
        "BBBBMWWMBBBB",
        "BBBBBBBBBBBB",
        "BBBBBBBBBBBB",
        ".BBBBBBBBBB.",
        "..MM....MM..",
    ]
    if mood == "happy":
        lulu[3] = "BBEEBBBBEEBB"
    elif mood == "sleep":
        lulu[3] = "BBBBBBBBBBBB"
        lulu[4] = "BPPEMMMMEPPB"
        # Expanding/shrinking cyan sleep snot-bubble!
        bx = ox + 11
        cv.rect(bx, oy + 3, 2 + (frame % 2), 2 + (frame % 2), hx("#7DD3FC"))
    elif mood == "error":
        lulu[5] = "BBBBMEEMBBBB"
    cv.pattern(ox, oy, lulu, {"B": B, "H": H, "M": M, "W": W, "P": P, "E": E})


def draw_loopy_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "normal", frame: int = 0, compact: bool = False):
    """Zanmang Loopy (赞萌露比): Single curled pink top hair tuft + puffy white cheeks + dark nose + 2 white beaver teeth!"""
    L, H, D, W, N = hx("#F472B6"), hx("#FBCFE8"), hx("#DB2777"), hx("#FFFFFF"), hx("#3B0A20")
    if compact:
        rows = [
            "...LL...",
            "DLLLLLLD",
            "LNLLLLNL",
            "LWWNNWWL",
            "LLDWWDDL",
            ".DDDDDD.",
        ]
        cv.pattern(ox, oy, rows, {"L": L, "D": D, "W": W, "N": N})
        return

    tuft_dx = (frame % 2) if mood in ("happy", "busy") else 0
    cv.hline(ox + 5 + tuft_dx, ox + 6 + tuft_dx, oy, L)
    cv.hline(ox + 4 + tuft_dx, ox + 6 + tuft_dx, oy + 1, H)

    beaver = [
        ".DD.LLLL.DD.",
        "DLLHLLLLHLLD",
        "LLNLLLLLLNLL",
        "LLWWWNNWWWLL",
        "LLLDDWWDDLLL",
        "LLLLLLLLLLLL",
        ".LLLLLLLLLL.",
        "..DDDDDDDD..",
    ]
    if mood == "happy":
        beaver[2] = "LLNNLLLLNNLL"
    elif mood == "sleep":
        beaver[2] = "LLLLLLLLLLLL"
        beaver[3] = "LLNWWNNWWNLL"
    elif mood == "error":
        beaver[4] = "LLLNNNNNNLLL"
    cv.pattern(ox, oy + 2, beaver, {"L": L, "H": H, "D": D, "W": W, "N": N})


def draw_butterbear_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "normal", frame: int = 0, compact: bool = False):
    """Butterbear (黄油小熊): Golden bakery bear, creamy butter muzzle, bright red neck ribbon bow."""
    B, H, D, M, R, P, E = hx("#D99B52"), hx("#F3C078"), hx("#9A6324"), hx("#FEF3C7"), hx("#EF4444"), hx("#FB7185"), hx("#1C1917")
    if compact:
        rows = [
            "DD....DD",
            "HBBBBBBH",
            "BEBMMBEB",
            "BBMEEMBB",
            ".BRRRRB.",
            ".BBBBBB.",
        ]
        cv.pattern(ox, oy, rows, {"B": B, "H": H, "D": D, "M": M, "R": R, "E": E})
        return

    bear = [
        ".DD......DD.",
        "DHHB....BHHD",
        ".HBBBBBBBBH.",
        "BBBBBBBBBBBB",
        "BBEBBBBBBBEB",
        "BBPBMEEMBPBB",
        "BBBBMMMMBBBB",
        ".BBRRRRRRBB.",
        ".BBBBBBBBBB.",
        "..DD....DD..",
    ]
    if mood == "happy":
        bear[4] = "BBEEBBBBEEBB"
    elif mood == "sleep":
        bear[4] = "BBBBBBBBBBBB"
        bear[5] = "BBPEMEEMEPBB"
    elif mood == "error":
        bear[5] = "BBPBEEEEBPBB"
    cv.pattern(ox, oy, bear, {"B": B, "H": H, "D": D, "M": M, "R": R, "P": P, "E": E})


def draw_lipu_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "normal", frame: int = 0, compact: bool = False):
    """Siamese Lipu (暹罗厘普): Cream body + dark espresso coal-black face mask & ears + wide bright eyes."""
    C, S, K, W, B = hx("#EFE5D1"), hx("#D6C7AE"), hx("#2B211B"), hx("#FFFFFF"), hx("#38BDF8")
    if compact:
        rows = [
            "KK....KK",
            "KKCCCCKK",
            "CKWKKWKC",
            "CKKKKKKC",
            "CCCCCCCC",
            ".KK..KK.",
        ]
        cv.pattern(ox, oy, rows, {"C": C, "K": K, "W": W})
        return

    cat = [
        "KK........KK",
        "KKK......KKK",
        "KKKCCCCCCKKK",
        "CCKKKKKKKKCC",
        "CKKWBKKWBKKC",
        "CKKKKKKKKKKC",
        ".CCKKKKKKCC.",
        ".CCCCCCCCCC.",
        "..SSSSSSSS..",
        "..KK....KK..",
    ]
    if mood == "happy":
        cat[4] = "CKKWWKKWWKKC"
    elif mood == "sleep":
        cat[4] = "CKKKKKKKKKKC"
        cat[5] = "CKKWWKKWWKKC"
    elif mood == "error":
        R = hx("#F43F5E")
        cat[4] = "CKKRRKKRRKKC"
        cv.pattern(ox, oy, cat, {"C": C, "S": S, "K": K, "W": W, "B": B, "R": R})
        return
    cv.pattern(ox, oy, cat, {"C": C, "S": S, "K": K, "W": W, "B": B})


def draw_carrot_tianzhong(cv: PixCanvas, ox: int, oy: int, dy: int = 0):
    """Sidekick Carrot 'Zhang Tianzhong' (厌世胡萝卜张田中) for Lipu wait/sleep animations!"""
    O, D, G, E = hx("#F97316"), hx("#C2410C"), hx("#22C55E"), hx("#18181B")
    rows = [
        ".G.G.",
        "..G..",
        ".OOO.",
        "OEOEO",
        "OOOOO",
        ".OOO.",
        "..D..",
    ]
    cv.pattern(ox, oy + dy, rows, {"O": O, "D": D, "G": G, "E": E})


def draw_duodong_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "normal", frame: int = 0, compact: bool = False):
    """Beagle Duodong (比格多栋): Tan & white blaze face + large floppy dark-brown hound ears hanging down sides."""
    W, T, D, P, E = hx("#FFFFFF"), hx("#D98A3C"), hx("#4A3222"), hx("#FB7185"), hx("#18181B")
    if compact:
        rows = [
            ".TTWWTT.",
            "DTWWWWTD",
            "DWEWWWED",
            "DWWEEWWD",
            ".WWWWWW.",
            "..W..W..",
        ]
        cv.pattern(ox, oy, rows, {"W": W, "T": T, "D": D, "E": E})
        return

    dog = [
        "..TTTWWTTT..",
        ".DTTTWWTTTD.",
        "DDTTWWWWTTDD",
        "DDWEWWWWWEWD",
        "DDWWWWWWWWDD",
        "DDWWWEEWWWDD",
        ".DWWWWPPWWD.",
        "..TTWWWWTT..",
        "..WWWWWWWW..",
        "...WW..WW...",
    ]
    if mood == "happy" or (mood == "normal" and frame == 2):
        # Sly beagle side-eye!
        dog[3] = "DDWWEWWWWEDD"
    elif mood == "sleep":
        dog[3] = "DDWWWWWWWWDD"
        dog[4] = "DDWEEWWEEWDD"
    elif mood == "error":
        dog[6] = ".DWWEEEEWWD."
    cv.pattern(ox, oy, dog, {"W": W, "T": T, "D": D, "P": P, "E": E})
    if mood in ("happy", "busy") and frame % 2 == 1:
        # Flapping beagle ears outward!
        cv.vline(ox - 1, oy + 2, oy + 5, D)
        cv.vline(ox + 12, oy + 2, oy + 5, D)


def draw_bearisbug_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "normal", frame: int = 0, compact: bool = False):
    """BearisBug (小熊虫): Milk-tea brown 6-limbed tardigrade-bear; flops completely flat on belly when sleeping!"""
    B, H, D, P, E = hx("#D6B28D"), hx("#EAD0B3"), hx("#9E7650"), hx("#FDA4AF"), hx("#1C1917")
    if compact:
        rows = [
            "BB....BB",
            "BHHHHHHB",
            "BEBBBBEB",
            "DBPEEPBD",
            "DBBBBBBD",
            ".DD..DD.",
        ]
        cv.pattern(ox, oy, rows, {"B": B, "H": H, "D": D, "P": P, "E": E})
        return

    if mood == "sleep":
        # Iconic 极速躺平 (flat horizontal pancake bear-bug with 6 stubby limbs splayed out!)
        flat = [
            "..BB........BB..",
            ".BHHHHHHHHHHHHB.",
            "DBBEEPBBBBBBBBBD",
            "DBBBBBBBBBBBBBBD",
            ".DDDDDDDDDDDDDD.",
            "..DD...DD...DD..",
        ]
        cv.pattern(ox - 1, oy + 4, flat, {"B": B, "H": H, "D": D, "P": P, "E": E})
        return

    bug = [
        ".BB......BB.",
        ".BHHHHHHHHB.",
        "BBBBBBBBBBBB",
        "BBEBBBBBBBEB",
        ".BPBBEEBBPB.",
        ".BBBBBBBBBB.",
        ".BBBBBBBBBB.",
        ".BBBBBBBBBB.",
        "..BBBBBBBB..",
        "...DD..DD...",
    ]
    if mood == "happy":
        bug[3] = "BBEEBBBBEEBB"
    elif mood == "error":
        bug[4] = ".BPBEEEEBPB."
    cv.pattern(ox, oy, bug, {"B": B, "H": H, "D": D, "P": P, "E": E})

    # Pair 1 & Pair 2 side tardigrade arms (plus Pair 3 bottom legs = 6 limbs total!)
    wiggle = frame % 2
    cv.rect(ox - 1, oy + 4 + wiggle, 2, 2, D)
    cv.rect(ox + 11, oy + 5 - wiggle, 2, 2, D)
    cv.rect(ox - 1, oy + 7 - wiggle, 2, 2, D)
    cv.rect(ox + 11, oy + 6 + wiggle, 2, 2, D)


def draw_salary_cat_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "normal", frame: int = 0, compact: bool = False):
    """Salary Cat (月薪猫): Ragdoll cream & cocoa patches + large bright sky-blue pupil-less eyes!"""
    W, M, D, B, C, P = hx("#FAF6F0"), hx("#B8926A"), hx("#8C6746"), hx("#38BDF8"), hx("#7DD3FC"), hx("#FDA4AF")
    if compact:
        rows = [
            "DD....DD",
            "MMWWWWMM",
            "MWBBWWBB",
            "WWWWPPWW",
            "WWWWWWWW",
            ".MM..MM.",
        ]
        rows[2] = "MBBWWBBM"
        cv.pattern(ox, oy, rows, {"W": W, "M": M, "D": D, "B": B, "P": P})
        return

    ragdoll = [
        "DD........DD",
        "DMM......MMD",
        "MMMMWWWWMMMM",
        "MMWWWWWWWWMM",
        "MWCCWWWWCCWM",
        "MWBBWWWWBBWM",
        "WWWWWPPWWWWW",
        ".WWWWWWWWWW.",
        ".MWWWWWWWWM.",
        "..MM....MM..",
    ]
    if mood == "sleep":
        ragdoll[4] = "MWWWWWWWWWWM"
        ragdoll[5] = "MWBBWWWWBBWM"
    elif mood == "error":
        R = hx("#F43F5E")
        ragdoll[4] = "MWRRWWWWRRWM"
        ragdoll[5] = "MWRRWWWWRRWM"
        cv.pattern(ox, oy, ragdoll, {"W": W, "M": M, "D": D, "B": B, "C": C, "P": P, "R": R})
        return
    cv.pattern(ox, oy, ragdoll, {"W": W, "M": M, "D": D, "B": B, "C": C, "P": P})

    if mood == "busy":
        # Viral "捏鼻扇风散味舞": one paw pinching nose, other paw waving breeze!
        cv.rect(ox + 4, oy + 6, 2, 2, M)
        wave_y = oy + 4 + (frame % 2) * 2
        cv.rect(ox + 12, wave_y, 2, 2, W)
        cv.set(ox + 14, wave_y - 1, C)
        cv.set(ox + 14, wave_y + 2, B)


def draw_maltese_dog_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "normal", frame: int = 0, compact: bool = False, golden: bool = False):
    """Maltese & Golden (线条小狗): Pure white Maltese puppy (or warm Golden Retriever buddy when golden=True!)."""
    if golden:
        W, S = hx("#FDE68A"), hx("#F59E0B")
    else:
        W, S = hx("#FFFFFF"), hx("#CBD5E1")
    P, E = hx("#FB7185"), hx("#18181B")

    if compact:
        rows = [
            ".WWWWWW.",
            "SWEWWEWS",
            "SWWEEWWS",
            ".WWPPWW.",
            ".WWWWWW.",
            "..W..W..",
        ]
        cv.pattern(ox, oy, rows, {"W": W, "S": S, "P": P, "E": E})
        return

    pup = [
        "..WWWWWWWW..",
        ".WWWWWWWWWW.",
        "SSWWWWWWWWSS",
        "SSWEWWWWEWSS",
        "SSWWWEEWWWSS",
        ".WWWWPPWWWW.",
        ".WWWWWWWWWW.",
        "..WWWWWWWW..",
        "...WW..WW...",
    ]
    if mood == "happy":
        pup[3] = "SSWEEWWEEWSS"
    elif mood == "sleep":
        pup[3] = "SSWWWWWWWWSS"
        pup[4] = "SSWEEWWEEWSS"
        pup[5] = ".WWWWWWWWWW."
    elif mood == "error":
        pup[5] = ".WWWEEEEWWW."
    cv.pattern(ox, oy, pup, {"W": W, "S": S, "P": P, "E": E})
    if mood != "sleep":
        cv.set(ox + (10 if not golden else 1), oy + 6 - (frame % 2), S)


def draw_labubu_sprite(cv: PixCanvas, ox: int, oy: int, mood: str = "normal", frame: int = 0, compact: bool = False):
    """Labubu (拉布布): Tall pointed monster-bunny ears + fuzzy brown hood + wide serrated white toothy grin!"""
    B, D, F, W, P, E = hx("#9A7152"), hx("#6E4D35"), hx("#FDE2C8"), hx("#FFFFFF"), hx("#FB7185"), hx("#18181B")
    if compact:
        rows = [
            ".BB..BB.",
            ".BF..FB.",
            "BBFFFFBB",
            "BFEFFEFB",
            "BFWEWEFB",
            ".BBBBBB.",
        ]
        cv.pattern(ox, oy, rows, {"B": B, "F": F, "W": W, "E": E})
        return

    monster = [
        "..BB....BB..",
        "..BFB..BFB..",
        "..BFB..BFB..",
        ".BBBBBBBBBB.",
        "BBFFFFFFFFBB",
        "BFEEFFFFEEFB",
        "BFPFFPPFFPFB",
        "BFWEWEWEWEFB",
        ".BBBBBBBBBB.",
        "..DD....DD..",
    ]
    if mood == "happy":
        monster[5] = "BFEFFFFFFEFB"
        monster[7] = "BWEWEWEWEWEB"
    elif mood == "sleep":
        monster[5] = "BBFFFFFFFFBB"
        monster[6] = "BFEEFFFFEEFB"
    elif mood == "error":
        R = hx("#F43F5E")
        monster[5] = "BFRRFFFFRRFB"
        cv.pattern(ox, oy, monster, {"B": B, "D": D, "F": F, "W": W, "P": P, "E": E, "R": R})
        return
    cv.pattern(ox, oy + (frame % 2 if mood == "busy" else 0), monster, {"B": B, "D": D, "F": F, "W": W, "P": P, "E": E})


# ---------------------------------------------------------------------------
# Unified Frame Synthesis across All 20 AI Themes × 17 Roles × 4 Frames
# ---------------------------------------------------------------------------

ACCENT_TABLE = {
    "clawd": ("#DA7758", "#F29B7E", "#B35336", "#FBBF24", "#12151C"),
    "codex": ("#2563EB", "#60A5FA", "#1E3A8A", "#4ADE80", "#0B1324"),
    "molty": ("#E11D48", "#FB7185", "#9F1239", "#FBBF24", "#18181B"),
    "copilot": ("#7C3AED", "#C4B5FD", "#4C1D95", "#2DD4BF", "#0F172A"),
    "deepseek": ("#4D6BFE", "#7DD3FC", "#2B44C7", "#38BDF8", "#0F172A"),
    "ollama": ("#FAFAFC", "#FFFFFF", "#94A3B8", "#34D399", "#18181B"),
    "huggy": ("#FFD21E", "#FEF08A", "#D97706", "#FB7185", "#1C1917"),
    "lechat": ("#FF7000", "#FFB800", "#C2410C", "#E11D48", "#18181B"),
    "qwen_capy": ("#615CED", "#A78BFA", "#3730A3", "#FB923C", "#B47B4E"),
    "qwen_logo": ("#615CED", "#A78BFA", "#3730A3", "#EDE9FE", "#1E1B4B"),
    "hailuo": ("#06B6D4", "#67E8F9", "#1D4ED8", "#FB7185", "#0F172A"),
    "minimax": ("#E73562", "#FF5530", "#7657FF", "#F4F55C", "#141722"),
    "glm": ("#3859FF", "#60A5FA", "#1E3A8A", "#38BDF8", "#0F172A"),
    "yuanbao": ("#00C268", "#FFFFFF", "#047857", "#6EE7B7", "#091E14"),
    "coze": ("#4D53E8", "#A855F7", "#312E81", "#EC4899", "#131629"),
    "doubao": ("#1E37FC", "#93C5FD", "#1E3A8A", "#FB7185", "#FFFBEB"),
    "kimi": ("#1E293B", "#38BDF8", "#0F172A", "#F8FAFC", "#090D16"),
    "perplexity": ("#20B8CD", "#99F6E4", "#134E5E", "#FBBF24", "#0F172A"),
    "gemini": ("#4285F4", "#FBBC04", "#EA4335", "#34A853", "#0F172A"),
    "chatgpt": ("#18181B", "#FAFAFA", "#475569", "#38BDF8", "#0F0F0F"),
    "grok_build": ("#94A3B8", "#F8FAFC", "#334155", "#38BDF8", "#111318"),
    "grok": ("#334155", "#F8FAFC", "#0F1117", "#F59E0B", "#0F1117"),
    # Pack 2 (`trendy_ip`): 12 Trending Cute & Pop IP Accents
    "chiikawa": ("#F472B6", "#FFFFFF", "#DB2777", "#38BDF8", "#FDA4AF"),
    "hachiware": ("#5B9BD5", "#FFFFFF", "#2563EB", "#FDA4AF", "#3B82F6"),
    "usagi": ("#FACC15", "#FEF08A", "#CA8A04", "#FB7185", "#EAB308"),
    "lulu_capy": ("#C68B59", "#E6B88A", "#8C5830", "#FB7185", "#5C3A21"),
    "loopy": ("#F472B6", "#FBCFE8", "#DB2777", "#FFFFFF", "#831843"),
    "butterbear": ("#D99B52", "#FEF3C7", "#9A6324", "#EF4444", "#B91C1C"),
    "lipu": ("#F97316", "#EFE5D1", "#2B211B", "#22C55E", "#2B211B"),
    "duodong": ("#D98A3C", "#FFFFFF", "#4A3222", "#FB7185", "#4A3222"),
    "bearisbug": ("#D6B28D", "#EAD0B3", "#9E7650", "#FDA4AF", "#78573A"),
    "salary_cat": ("#38BDF8", "#FAF6F0", "#8C6746", "#7DD3FC", "#B8926A"),
    "maltese_dog": ("#F59E0B", "#FFFFFF", "#CBD5E1", "#F43F5E", "#D97706"),
    "labubu": ("#9A7152", "#FDE2C8", "#6E4D35", "#FB7185", "#4A3222"),
}


def draw_actor(cv: PixCanvas, mid: str, ox: int, oy: int, pose: str = "normal", f: int = 0, compact: bool = False):
    if mid == "clawd":
        eye = "sleep" if pose == "sleep" else ("happy" if pose == "happy" else ("cross" if pose == "error" else ("blink" if f == 3 and pose == "normal" else (pose if pose in ("left", "right") else "normal"))))
        arms = "up" if pose == "happy" else ("tucked" if pose in ("sleep", "error") else "wide")
        draw_clawd_sprite(cv, ox, oy, eye=eye, arms=arms, legs=f % 3, compact=compact)
    elif mid == "codex":
        mode = "sleep" if pose == "sleep" else ("ok" if pose == "happy" else ("error" if pose == "error" else ("matrix" if pose == "busy" else "prompt")))
        draw_codex_sprite(cv, ox, oy, mode=mode, frame=f, compact=compact)
    elif mid == "molty":
        mood = "sleep" if pose == "sleep" else ("happy" if pose in ("happy", "busy") else ("cross" if pose == "error" else "normal"))
        draw_molty_sprite(cv, ox, oy, mood=mood, frame=f, compact=compact)
    elif mid == "copilot":
        mode = "sleep" if pose == "sleep" else ("scan" if pose in ("happy", "busy") else ("error" if pose == "error" else "normal"))
        draw_copilot_sprite(cv, ox, oy, mode=mode, frame=f, compact=compact)
    elif mid == "deepseek":
        eye = "sleep" if pose == "sleep" else ("cross" if pose == "error" else "normal")
        spout = (1 if f == 0 else 2) if pose in ("happy", "busy") and f < 2 else 0
        draw_deepseek_sprite(cv, ox, oy, eye=eye, tail_dy=[-1, 0, 1, 0][f % 4], spout=spout, compact=compact)
    elif mid == "ollama":
        eye = "sleep" if pose == "sleep" else ("happy" if pose in ("happy", "busy") else ("stubborn" if pose == "error" else (pose if pose in ("left", "right") else "normal")))
        draw_ollama_sprite(cv, ox, oy, eye=eye, ear_twitch=(f == 2), compact=compact)
    elif mid == "huggy":
        mood = "sleep" if pose == "sleep" else ("wink" if pose == "happy" else ("shy" if pose == "error" else "smile"))
        hands = "juggle" if pose == "busy" else ("clasp" if pose in ("sleep", "error") else ("open" if pose == "happy" else "wave"))
        draw_huggy_sprite(cv, ox, oy, mood=mood, hands=hands, frame=f, compact=compact)
    elif mid == "lechat":
        mood = "sleep" if pose == "sleep" else ("happy" if pose == "happy" else "normal")
        draw_lechat_sprite(cv, ox, oy, mood=mood, frame=f, compact=compact)
    elif mid == "qwen_capy":
        mood = "sleep" if pose == "sleep" else ("happy" if pose in ("happy", "busy") else ("error" if pose == "error" else "normal"))
        draw_qwen_capy_sprite(cv, ox, oy, mood=mood, frame=f, compact=compact)
    elif mid == "qwen_logo":
        mode = "sleep" if pose == "sleep" else ("error" if pose == "error" else "normal")
        draw_qwen_emblem_symbol(cv, ox, oy, mode=mode, frame=f, compact=compact)
    elif mid == "hailuo":
        mode = "sleep" if pose == "sleep" else ("wave" if pose in ("happy", "busy") else ("error" if pose == "error" else "normal"))
        draw_hailuo_shell_sprite(cv, ox, oy, mode=mode, frame=f, compact=compact)
    elif mid == "minimax":
        mode = "sleep" if pose == "sleep" else ("wave" if pose in ("happy", "busy") else ("error" if pose == "error" else "normal"))
        draw_minimax_wave_symbol(cv, ox, oy, mode=mode, frame=f, compact=compact)
    elif mid == "glm":
        mode = "sleep" if pose == "sleep" else ("scan" if pose in ("busy", "left", "right") else ("happy" if pose == "happy" else ("error" if pose == "error" else "normal")))
        draw_glm_bubble_sprite(cv, ox, oy, mode=mode, frame=f, compact=compact)
    elif mid == "yuanbao":
        mode = "sleep" if pose == "sleep" else ("wink" if pose == "happy" else ("error" if pose == "error" else "normal"))
        draw_yuanbao_sprite(cv, ox, oy, mode=mode, frame=f, compact=compact)
    elif mid == "coze":
        mode = "sleep" if pose == "sleep" else ("error" if pose == "error" else "normal")
        draw_coze_sprite(cv, ox, oy, mode=mode, frame=f, compact=compact)
    elif mid == "doubao":
        mood = "sleep" if pose == "sleep" else ("happy" if pose in ("happy", "busy") else ("error" if pose == "error" else "normal"))
        draw_doubao_sprite(cv, ox, oy, mood=mood, frame=f, compact=compact)
    elif mid == "kimi":
        mode = "sleep" if pose == "sleep" else ("error" if pose == "error" else "normal")
        draw_kimi_symbol(cv, ox, oy, mode=mode, frame=f, compact=compact)
    elif mid == "perplexity":
        mode = "sleep" if pose == "sleep" else ("error" if pose == "error" else "normal")
        draw_perplexity_symbol(cv, ox, oy, mode=mode, frame=f, compact=compact)
    elif mid == "gemini":
        mode = "sleep" if pose == "sleep" else ("error" if pose == "error" else "normal")
        draw_gemini_2026_spark(cv, ox, oy, mode=mode, frame=f, compact=compact)
    elif mid == "chatgpt":
        mode = "sleep" if pose == "sleep" else ("voice" if pose in ("busy", "happy") else ("error" if pose == "error" else "normal"))
        draw_chatgpt_2026_symbol(cv, ox, oy, mode=mode, frame=f, compact=compact)
    elif mid == "grok_build":
        mode = "sleep" if pose == "sleep" else ("spin" if pose in ("busy", "happy") else ("error" if pose == "error" else "normal"))
        draw_grok_build_cube(cv, ox, oy, mode=mode, frame=f, compact=compact)
    elif mid == "grok":
        mode = "sleep" if pose == "sleep" else ("error" if pose == "error" else "normal")
        draw_grok_singularity(cv, ox, oy, mode=mode, frame=f, compact=compact)
    elif mid == "chiikawa":
        mood = "sleep" if pose == "sleep" else ("happy" if pose in ("happy", "busy") else ("error" if pose == "error" else "normal"))
        draw_chiikawa_sprite(cv, ox, oy, mood=mood, frame=f, compact=compact)
    elif mid == "hachiware":
        mood = "sleep" if pose == "sleep" else ("happy" if pose in ("happy", "busy") else ("error" if pose == "error" else "normal"))
        draw_hachiware_sprite(cv, ox, oy, mood=mood, frame=f, compact=compact)
    elif mid == "usagi":
        mood = "sleep" if pose == "sleep" else ("happy" if pose in ("happy", "busy") else ("error" if pose == "error" else "normal"))
        draw_usagi_sprite(cv, ox, oy, mood=mood, frame=f, compact=compact)
    elif mid == "lulu_capy":
        mood = "sleep" if pose == "sleep" else ("happy" if pose in ("happy", "busy") else ("error" if pose == "error" else "normal"))
        draw_lulu_capy_sprite(cv, ox, oy, mood=mood, frame=f, compact=compact)
    elif mid == "loopy":
        mood = "sleep" if pose == "sleep" else ("happy" if pose in ("happy", "busy") else ("error" if pose == "error" else "normal"))
        draw_loopy_sprite(cv, ox, oy, mood=mood, frame=f, compact=compact)
    elif mid == "butterbear":
        mood = "sleep" if pose == "sleep" else ("happy" if pose in ("happy", "busy") else ("error" if pose == "error" else "normal"))
        draw_butterbear_sprite(cv, ox, oy, mood=mood, frame=f, compact=compact)
    elif mid == "lipu":
        mood = "sleep" if pose == "sleep" else ("happy" if pose in ("happy", "busy") else ("error" if pose == "error" else "normal"))
        draw_lipu_sprite(cv, ox, oy, mood=mood, frame=f, compact=compact)
    elif mid == "duodong":
        mood = "sleep" if pose == "sleep" else ("happy" if pose in ("happy", "busy") else ("error" if pose == "error" else "normal"))
        draw_duodong_sprite(cv, ox, oy, mood=mood, frame=f, compact=compact)
    elif mid == "bearisbug":
        mood = "sleep" if pose == "sleep" else ("happy" if pose in ("happy", "busy") else ("error" if pose == "error" else "normal"))
        draw_bearisbug_sprite(cv, ox, oy, mood=mood, frame=f, compact=compact)
    elif mid == "salary_cat":
        mood = "sleep" if pose == "sleep" else ("busy" if pose == "busy" else ("happy" if pose == "happy" else ("error" if pose == "error" else "normal")))
        draw_salary_cat_sprite(cv, ox, oy, mood=mood, frame=f, compact=compact)
    elif mid == "maltese_dog":
        mood = "sleep" if pose == "sleep" else ("happy" if pose in ("happy", "busy") else ("error" if pose == "error" else "normal"))
        draw_maltese_dog_sprite(cv, ox, oy, mood=mood, frame=f, compact=compact)
    elif mid == "labubu":
        mood = "sleep" if pose == "sleep" else ("busy" if pose == "busy" else ("happy" if pose == "happy" else ("error" if pose == "error" else "normal")))
        draw_labubu_sprite(cv, ox, oy, mood=mood, frame=f, compact=compact)


def render_frame(mid: str, sid: str, f: int) -> Image.Image:
    cv = PixCanvas(32, 32)
    bob = [0, 0, 1, 0][f % 4]
    alt = f % 2
    m_hex, h_hex, d_hex, s_hex, c_hex = ACCENT_TABLE[mid]
    main_c, hi_c, dark_c, spark_c, cuff_c = hx(m_hex), hx(h_hex), hx(d_hex), hx(s_hex), hx(c_hex)

    ax = 13 if mid in ("clawd", "deepseek", "qwen_capy", "yuanbao", "bearisbug") else (15 if mid == "ollama" else 14)
    ay = 11 if mid in ("ollama", "usagi") else (13 if mid in ("codex", "molty", "qwen_capy", "glm", "coze", "loopy", "labubu") else 14)

    if sid == "default":
        if mid == "gemini":
            cols = [hx("#4285F4"), hx("#EA4335"), hx("#FBBC04"), hx("#34A853")]
            draw_pointer_dart(cv, cols[f % 4], cols[(f + 1) % 4], cols[(f + 3) % 4])
        elif mid in ("chiikawa", "hachiware"):
            draw_sasumata_dart(cv, main_c, hi_c, dark_c, pulse=(f == 1))
        elif mid == "lipu":
            draw_carrot_dart(cv, pulse=(f == 1))
        else:
            draw_pointer_dart(cv, main_c, hi_c, dark_c, pulse=(f == 1))
        draw_actor(cv, mid, ax, ay + bob, pose="normal", f=f)

    elif sid == "click":
        p_dy = [2, 1, -1, 0][f]
        if mid in ("chiikawa", "hachiware"):
            draw_sasumata_dart(cv, main_c, hi_c, dark_c, pulse=(f < 2))
        elif mid == "lipu":
            draw_carrot_dart(cv, pulse=(f < 2))
        else:
            draw_pointer_dart(cv, spark_c if f == 0 else main_c, hi_c, dark_c, pulse=(f < 2))
        draw_click_sparks(cv, f, spark_c, hi_c)
        draw_actor(cv, mid, ax, ay + p_dy, pose="happy", f=f)

    elif sid == "pointer":
        tap = 1 if f == 1 else 0
        if mid in ("clawd", "molty"):
            pincer = ["....HH......", "...HCC.HH...", "...HCC.HC...", "...HCCCC....", "....CCCC....", ".....CCC...."]
            if f % 2 == 1:
                pincer[1] = "...HCCHH...."
            cv.pattern(3, 3 + tap, pincer, {"H": hi_c, "C": main_c})
            draw_actor(cv, mid, 12, 14, pose="normal", f=f)
        elif mid == "deepseek":
            cv.disc(7, 4 + tap, 1.5, hi_c)
            draw_deepseek_sprite(cv, 9, 12 + tap, tail_dy=[-1, 1, -1, 0][f], spout=alt)
        elif mid in ("lechat", "chiikawa", "hachiware", "usagi", "lulu_capy", "loopy", "butterbear", "bearisbug", "labubu"):
            paw_main = hx("#FFFFFF") if mid in ("chiikawa", "hachiware") else (hx("#FEF08A") if mid == "usagi" else main_c)
            paw_hi = hx("#F8FAFC") if mid in ("chiikawa", "hachiware") else hi_c
            paw_dark = main_c if mid in ("chiikawa", "hachiware") else dark_c
            paw_pad = hx("#FDA4AF") if mid in ("chiikawa", "hachiware", "bearisbug") else (hx("#FFFFFF") if mid == "loopy" else spark_c)
            draw_cat_paw_pointer(cv, paw_main, paw_hi, paw_dark, paw_pad, tap)
            draw_actor(cv, mid, 17, 19, pose="normal", f=f, compact=True)
        elif mid == "duodong":
            draw_cat_paw_pointer(cv, hx("#FFFFFF"), hx("#F8FAFC"), hx("#4A3222"), hx("#D98A3C"), tap)
            draw_actor(cv, mid, 17, 19, pose="normal", f=f, compact=True)
        elif mid == "lipu":
            draw_cat_paw_pointer(cv, hx("#2B211B"), hx("#EFE5D1"), hx("#18181B"), hx("#FDA4AF"), tap)
            draw_actor(cv, mid, 17, 19, pose="normal", f=f, compact=True)
        elif mid == "salary_cat":
            draw_cat_paw_pointer(cv, hx("#FAF6F0"), hx("#FFFFFF"), hx("#B8926A"), hx("#38BDF8"), tap)
            draw_actor(cv, mid, 17, 19, pose="normal", f=f, compact=True)
        elif mid == "maltese_dog":
            draw_cat_paw_pointer(cv, hx("#FFFFFF"), hx("#F8FAFC"), hx("#CBD5E1"), hx("#FB7185"), tap)
            draw_maltese_dog_sprite(cv, 17, 19, compact=True, golden=True)
        else:
            draw_dorsal_hand_pointer(cv, main_c, hi_c, dark_c, cuff_c, spark_c, tap)

    elif sid == "help":
        draw_pointer_dart(cv, main_c, hi_c, dark_c)
        draw_question_bubble(cv, 22, 3 + alt, spark_c, hi_c)
        draw_actor(cv, mid, ax - 1, ay + 2, pose="normal", f=f)

    elif sid == "text":
        draw_ibeam(cv, main_c, hi_c)
        look = ["left", "normal", "right", "normal"][f]
        draw_actor(cv, mid, 14, 4, pose=look, f=f, compact=True)

    elif sid == "progress":
        draw_pointer_dart(cv, main_c, hi_c, dark_c)
        cx, cy = 23, 8
        g_cols = [hx("#4285F4"), hx("#EA4335"), hx("#FBBC04"), hx("#34A853")] if mid == "gemini" else [spark_c, hi_c, main_c, dark_c]
        for i in range(4):
            ang = (i + f) * (math.pi / 2)
            px = int(round(cx + math.cos(ang) * 4))
            py = int(round(cy + math.sin(ang) * 4))
            cv.rect(px, py, 2, 2, g_cols[i % 4])
        draw_actor(cv, mid, 13, 17, pose="normal", f=f, compact=True)

    elif sid == "wait":
        if mid == "clawd":
            dx, dy = [-2, 0, 2, 0][f], [0, -1, 0, -2][f]
            draw_clawd_sprite(cv, 9 + dx, 11 + dy, eye="happy" if f == 3 else "normal", arms="up", legs=(f % 2) + 1)
            cv.hline(14, 18, 5 - alt, spark_c)
            cv.vline(16, 3 - alt, 7 - alt, hi_c)
        elif mid == "ollama":
            draw_ollama_sprite(cv, 7, 8 + alt, eye="happy", ear_twitch=alt)
            cols = [hx("#34D399"), hx("#60A5FA"), hx("#FBBF24")]
            for ti in range(2):
                cv.rect(20 + ((f * 2 + ti * 4) % 8), 13 + ti * 3, 3, 3, cols[(f + ti) % 3])
        elif mid == "huggy":
            draw_huggy_sprite(cv, 10, 13, mood="smile", hands="juggle", frame=f)
            for idx, (oxx, oyy) in enumerate(((8, 8), (15, 4), (22, 8))):
                cv.disc(oxx, oyy + ((f + idx) % 2), 1.6, [hx("#FB7185"), hx("#38BDF8"), hx("#A78BFA")][(idx + f) % 3])
        elif mid == "lechat":
            dx = [-2, 0, 2, 0][f]
            draw_lechat_sprite(cv, 9 + dx, 11, mood="happy", frame=f)
            cv.disc([23, 18, 8, 15][f], 22 - alt * 2, 1.5, hx("#E11D48"))
        elif mid == "qwen_capy":
            draw_qwen_capy_sprite(cv, 9, 12 + alt, mood="busy", frame=f)
            cv.rect(13, 6 + alt, 3, 2, hx("#FB923C"))
            cv.rect(13, 4 + alt, 3, 2, hx("#615CED"))
        elif mid == "coze":
            draw_coze_sprite(cv, 10, 12, mode="normal", frame=f)
            # Snapping 3 workflow blocks together overhead
            for idx, col in enumerate((hx("#4D53E8"), hx("#A855F7"), hx("#EC4899"))):
                cv.rect(8 + idx * 6, 5 + ((f + idx) % 2), 4, 3, col)
        elif mid == "yuanbao":
            dx = [-1, 0, 1, 0][f]
            draw_yuanbao_sprite(cv, 10 + dx, 11, mode="wink" if f == 2 else "normal", frame=f)
            for i in range(4):
                ang = (i + f) * (math.pi / 2)
                cv.set(int(16 + math.cos(ang) * 10), int(16 + math.sin(ang) * 9), hx("#00C268") if i % 2 == 0 else hx("#FFFFFF"))
        elif mid == "gemini":
            draw_gemini_2026_spark(cv, 10, 10, mode="normal", frame=f)
            g_cols = [hx("#4285F4"), hx("#EA4335"), hx("#FBBC04"), hx("#34A853")]
            for i in range(4):
                ang = (i + f) * (math.pi / 2) + 0.78
                cv.disc(int(15 + math.cos(ang) * 9), int(15 + math.sin(ang) * 9), 1.3, g_cols[(i + f) % 4])
        elif mid == "chiikawa":
            dx = [-1, 0, 1, 0][f]
            draw_chiikawa_sprite(cv, 11 + dx, 12, mood="happy", frame=f)
            # Waving pink Sasumata on left + green weed tufts at bottom!
            sx = 5 + alt
            cv.vline(sx + 1, 10, 20, hx("#F472B6"))
            cv.set(sx, 9, hx("#F472B6"))
            cv.set(sx + 2, 9, hx("#F472B6"))
            cv.vline(24, 19 - alt, 21, hx("#4ADE80"))
            cv.vline(26, 18 + alt, 21, hx("#22C55E"))
        elif mid == "hachiware":
            draw_hachiware_sprite(cv, 9, 12 + alt, mood="happy", frame=f)
            # Floating blue musical notes ♪
            ny = 7 - alt * 2
            cv.rect(22, ny + 3, 2, 2, hx("#60A5FA"))
            cv.vline(23, ny, ny + 3, hx("#93C5FD"))
            cv.hline(23, 25, ny, hx("#93C5FD"))
        elif mid == "usagi":
            dx, dy = [-2, 1, 2, -1][f], [-2, 0, -1, 1][f]
            draw_usagi_sprite(cv, 10 + dx, 9 + dy, mood="happy", frame=f)
            for sx, sy in ((5, 9 + alt * 3), (25, 8 + (1 - alt) * 4), (16, 4 + alt)):
                cv.rect(sx, sy, 2, 2, hx("#FACC15") if (sx + f) % 2 == 0 else hx("#FB7185"))
        elif mid == "lulu_capy":
            draw_lulu_capy_sprite(cv, 10, 10 + alt, mood="happy", frame=f)
            # Persimmon on head + cyan hot-spring water line & bubbles!
            cv.rect(14, 7 + alt, 4, 2, hx("#FB923C"))
            cv.hline(7, 24, 21, hx("#38BDF8"))
            cv.hline(8, 23, 22, hx("#7DD3FC"))
            cv.rect(6 + (f % 3), 15 - alt * 2, 2, 2, hx("#BAE6FD"))
        elif mid == "loopy":
            dx = [-1, 0, 1, 0][f]
            draw_loopy_sprite(cv, 10 + dx, 11, mood="happy", frame=f)
            draw_pixel_heart(cv, 21, 5 + alt, hx("#FBCFE8"), hx("#EC4899"))
        elif mid == "butterbear":
            dx = [-1, 1, -1, 1][f]
            draw_butterbear_sprite(cv, 10 + dx, 12, mood="happy", frame=f)
            draw_pixel_heart(cv, 12, 4 + alt, hx("#FCA5A5"), hx("#EF4444"))
        elif mid == "lipu":
            shake = [-1, 1, -1, 1][f]
            draw_lipu_sprite(cv, 6 + shake, 12, mood="normal", frame=f)
            draw_carrot_tianzhong(cv, 20, 13, dy=-alt * 2)
        elif mid == "maltese_dog":
            # Dual Puppy Snuggle: White Maltese + Golden Retriever bouncing together with a heart!
            draw_maltese_dog_sprite(cv, 4, 13 + alt, mood="happy", frame=f, golden=False)
            draw_maltese_dog_sprite(cv, 16, 13 + (1 - alt), mood="happy", frame=f, golden=True)
            draw_pixel_heart(cv, 13, 5 - alt, hx("#FDA4AF"), hx("#F43F5E"))
        else:
            draw_actor(cv, mid, 10, 10 + alt, pose="busy", f=f)
            for i in range(4):
                ang = (i + f) * (math.pi / 2)
                cv.set(int(16 + math.cos(ang) * 10), int(16 + math.sin(ang) * 10), spark_c if i == 0 else hi_c)

    elif sid == "crosshair":
        draw_precision_crosshair(cv, main_c, hi_c, pulse=alt)
        draw_actor(cv, mid, 20, 21, pose="normal", f=f, compact=True)

    elif sid == "grab":
        if mid in ("clawd", "molty"):
            cv.rect(6, 5 + alt, 3, 5, hi_c)
            cv.rect(9, 7 + alt, 2, 3, main_c)
            cv.rect(22, 5 + alt, 3, 5, hi_c)
            cv.rect(20, 7 + alt, 2, 3, main_c)
            draw_actor(cv, mid, 9, 13, pose="normal", f=f)
        elif mid == "deepseek":
            cv.disc(16, 7 + alt, 1.5, hi_c)
            draw_deepseek_sprite(cv, 8, 14, tail_dy=alt)
            cv.rect(5, 13, 3, 4, hi_c)
            cv.rect(22, 13, 3, 4, hi_c)
        else:
            draw_dorsal_hand_open(cv, main_c, hi_c, dark_c, cuff_c, spark_c, alt)

    elif sid == "grabbing":
        tug = [0, 1, 0, -1][f]
        if mid in ("clawd", "molty"):
            cv.rect(10 + tug, 7, 5, 4, hi_c)
            cv.rect(16 + tug, 7, 5, 4, main_c)
            cv.rect(14 + tug, 9, 3, 2, spark_c)
            draw_actor(cv, mid, 9 + tug, 13, pose="happy", f=f)
        elif mid == "deepseek":
            draw_deepseek_sprite(cv, 8 + tug, 13, tail_dy=tug)
            cv.disc(14 + tug, 17, 2.0, spark_c)
            cv.rect(10 + tug, 16, 3, 3, dark_c)
            cv.rect(16 + tug, 16, 3, 3, dark_c)
        else:
            draw_dorsal_hand_closed(cv, main_c, hi_c, dark_c, cuff_c, spark_c, tug)

    elif sid == "move":
        draw_small_arrow_up(cv, 16, 2 + alt, hi_c)
        draw_small_arrow_down(cv, 16, 29 - alt, hi_c)
        draw_small_arrow_left(cv, 2 + alt, 16, hi_c)
        draw_small_arrow_right(cv, 29 - alt, 16, hi_c)
        draw_actor(cv, mid, 12, 12, pose="normal", f=f, compact=True)

    elif sid == "ew_resize":
        d = [0, 1, 2, 1][f]
        draw_small_arrow_left(cv, 4 - (d // 2), 16, hi_c)
        draw_small_arrow_right(cv, 27 + (d // 2), 16, hi_c)
        cv.hline(7, 10, 16, main_c)
        cv.hline(21, 24, 16, main_c)
        draw_actor(cv, mid, 12, 12, pose="normal", f=f, compact=True)

    elif sid == "ns_resize":
        d = [0, 1, 2, 1][f]
        draw_small_arrow_up(cv, 16, 3 - (d // 2), hi_c)
        draw_small_arrow_down(cv, 16, 28 + (d // 2), hi_c)
        if mid == "ollama":
            draw_ollama_sprite(cv, 10, 8 - (d // 2), neck_extra=1 + d)
        else:
            cv.vline(16, 6, 10, main_c)
            cv.vline(16, 21, 25, main_c)
            draw_actor(cv, mid, 12, 12, pose="normal", f=f, compact=True)

    elif sid == "nwse_resize":
        cv.hline(4 - alt, 8 - alt, 4 - alt, hi_c)
        cv.vline(4 - alt, 4 - alt, 8 - alt, hi_c)
        cv.line(5 - alt, 5 - alt, 9, 9, main_c)
        cv.hline(23 + alt, 27 + alt, 27 + alt, hi_c)
        cv.vline(27 + alt, 23 + alt, 27 + alt, hi_c)
        cv.line(22, 22, 26 + alt, 26 + alt, main_c)
        draw_actor(cv, mid, 12, 12, pose="normal", f=f, compact=True)

    elif sid == "nesw_resize":
        cv.hline(23 + alt, 27 + alt, 4 - alt, hi_c)
        cv.vline(27 + alt, 4 - alt, 8 - alt, hi_c)
        cv.line(26 + alt, 5 - alt, 22, 9, main_c)
        cv.hline(4 - alt, 8 - alt, 27 + alt, hi_c)
        cv.vline(4 - alt, 23 + alt, 27 + alt, hi_c)
        cv.line(9, 22, 5 - alt, 26 + alt, main_c)
        draw_actor(cv, mid, 12, 12, pose="normal", f=f, compact=True)

    elif sid == "not_allowed":
        shake = [-1, 1, -1, 0][f]
        draw_actor(cv, mid, 6 + shake, 8, pose="error", f=f)
        draw_forbidden_badge(cv, 23, 23, flash=(alt == 1))

    elif sid == "sleep":
        if mid == "gemini":
            draw_gemini_2026_spark(cv, 4, 13, mode="sleep", frame=f)
            draw_nano_banana_easter_egg(cv, 15, 19)
            draw_zzz(cv, f, hx("#FBBC04"), hx("#4285F4"))
        elif mid == "usagi":
            draw_usagi_sprite(cv, 5, 11, mood="sleep", frame=f)
            # Giant riceball (海苔饭团) beside sleeping Usagi!
            onigiri = ["..WW..", ".WWWW.", "WWWWWW", "WWEEWW"]
            cv.pattern(18, 20, onigiri, {"W": hx("#FFFFFF"), "E": hx("#18181B")})
            draw_zzz(cv, f, hx("#FEF08A"), hx("#FB7185"))
        elif mid == "maltese_dog":
            # Two puppies cuddled together sleeping!
            draw_maltese_dog_sprite(cv, 3, 15, mood="sleep", frame=f, golden=False)
            draw_maltese_dog_sprite(cv, 14, 15, mood="sleep", frame=f, golden=True)
            draw_zzz(cv, f, hx("#FFFFFF"), hx("#F59E0B"))
        elif mid == "lipu":
            draw_lipu_sprite(cv, 5, 14, mood="sleep", frame=f)
            draw_carrot_tianzhong(cv, 18, 17, dy=0)
            draw_zzz(cv, f, hx("#EFE5D1"), hx("#F97316"))
        else:
            draw_actor(cv, mid, 6, 14, pose="sleep", f=f)
            draw_zzz(cv, f, hi_c, spark_c)

    return cv.finalize()


# ---------------------------------------------------------------------------
# Design Sheets Renderer (All-20 Overview + 5 Group Boards + 20 Spec Sheets + GIF)
# ---------------------------------------------------------------------------

def checker_tile(w: int, h: int, cell: int = 12, dark: bool = True) -> Image.Image:
    c1 = (24, 29, 39, 255) if dark else (241, 245, 249, 255)
    c2 = (31, 37, 50, 255) if dark else (226, 232, 240, 255)
    img = Image.new("RGBA", (w, h), c1)
    dr = ImageDraw.Draw(img)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if ((x // cell) + (y // cell)) % 2 == 1:
                dr.rectangle([x, y, x + cell - 1, y + cell - 1], fill=c2)
    return img


def paste_scaled_sprite(board: Image.Image, sprite: Image.Image, x: int, y: int, scale: int, hotspot: list[int] | None = None, show_grid: bool = False):
    target_px = 32 * scale
    if sprite.width == 64:
        if scale == 1:
            big = downsample_64_to_32(sprite)
        elif target_px == 64:
            big = sprite
        else:
            big = sprite.resize((target_px, target_px), Image.Resampling.NEAREST)
        grid_step = max(2, target_px // 64)
        hs_half = max(1, scale // 4)
    else:
        big = sprite.resize((target_px, target_px), Image.Resampling.NEAREST)
        grid_step = scale
        hs_half = scale // 2

    sw, sh = big.size
    board.alpha_composite(big, (x, y))
    dr = ImageDraw.Draw(board)
    if show_grid and scale >= 6:
        gc = (255, 255, 255, 20)
        for gx in range(0, sw + 1, grid_step):
            dr.line([(x + gx, y), (x + gx, y + sh)], fill=gc, width=1)
        for gy in range(0, sh + 1, grid_step):
            dr.line([(x, y + gy), (x + sw, y + gy)], fill=gc, width=1)
    if hotspot is not None:
        hx_px = x + hotspot[0] * scale + hs_half
        hy_px = y + hotspot[1] * scale + hs_half
        rc = (244, 63, 94, 235)
        dr.line([(hx_px - 6, hy_px), (hx_px + 6, hy_px)], fill=rc, width=2)
        dr.line([(hx_px, hy_px - 6), (hx_px, hy_px + 6)], fill=rc, width=2)


def render_pack_overview(
    all_frames: dict[str, dict[str, list[Image.Image]]],
    pack_mascots: list[dict],
    title_text: str,
    subtitle_text: str,
    out_filename: str,
) -> Path:
    """2480-wide 2-Column Bento Overview Poster for a theme pack + Dark/Light Contrast Test Bar."""
    rows_total = (len(pack_mascots) + 1) // 2
    row_h = 220
    W, H = 2480, 152 + rows_total * (row_h + 14) + 240
    board = Image.new("RGBA", (W, H), hx("#0C0F16"))
    dr = ImageDraw.Draw(board)

    f_title = load_cjk_font(42, bold=True)
    f_sub = load_cjk_font(19, bold=False)
    f_h2 = load_cjk_font(20, bold=True)
    f_body = load_cjk_font(15, bold=False)
    f_small = load_cjk_font(13, bold=False)
    f_mono = load_mono_font(12, bold=False)

    dr.text((60, 42), title_text, font=f_title, fill=hx("#F8FAFC"))
    dr.text((60, 98), subtitle_text, font=f_sub, fill=hx("#94A3B8"))

    preview_states = [
        ("default", 0, "default"),
        ("click", 0, "active"),
        ("pointer", 1, "pointer"),
        ("text", 0, "text"),
        ("wait", 1, "wait"),
        ("grabbing", 1, "grab"),
        ("sleep", 2, "sleep"),
    ]
    state_lookup = {s["id"]: s for s in STATES}

    col_w = (W - 144) // 2
    gx0, gy0 = 60, 152

    for idx, m in enumerate(pack_mascots):
        col = idx % 2
        row = idx // 2
        cx = gx0 + col * (col_w + 24)
        cy = gy0 + row * (row_h + 14)

        dr.rounded_rectangle([cx, cy, cx + col_w, cy + row_h], radius=14, fill=hx("#131822"), outline=hx("#242D3F"), width=1)

        ht = checker_tile(128, 128, cell=16, dark=True)
        board.alpha_composite(ht, (cx + 16, cy + 16))
        dr.rectangle([cx + 16, cy + 16, cx + 144, cy + 144], outline=hx("#2B354A"))
        paste_scaled_sprite(board, all_frames[m["id"]]["default"][0], cx + 16, cy + 16, scale=4, hotspot=[2, 2])

        dr.text((cx + 156, cy + 18), m["name"], font=f_h2, fill=hx("#F8FAFC"))
        dr.text((cx + 156, cy + 48), f"{m['cn_name']} · {m['kind']}", font=f_small, fill=hx("#CBD5E1"))
        dr.text((cx + 156, cy + 72), m["product"], font=f_small, fill=hx("#94A3B8"))
        for si, sw_hex in enumerate(m["palette"]):
            sx = cx + 156 + si * 28
            dr.rounded_rectangle([sx, cy + 98, sx + 22, cy + 118], radius=5, fill=hx(sw_hex), outline=hx("#334155"))

        dr.text((cx + 18, cy + 156), m["short_desc"], font=f_small, fill=hx("#94A3B8"))
        dr.text((cx + 18, cy + 182), " · ".join(m["traits"][:3]), font=f_small, fill=hx("#64748B"))

        sx0 = cx + 412
        for pi, (sid, fi, slabel) in enumerate(preview_states):
            px = sx0 + pi * 106
            py = cy + 26
            pt = checker_tile(96, 96, cell=12, dark=True)
            board.alpha_composite(pt, (px, py))
            dr.rectangle([px, py, px + 96, py + 96], outline=hx("#232C3E"))
            paste_scaled_sprite(board, all_frames[m["id"]][sid][fi], px + 16, py + 16, scale=2, hotspot=state_lookup[sid]["hotspot"])
            dr.text((px + 12, py + 106), state_lookup[sid]["name"], font=f_small, fill=hx("#CBD5E1"))
            dr.text((px + 12, py + 128), slabel, font=f_mono, fill=hx("#64748B"))

    fy = gy0 + rows_total * (row_h + 14) + 8
    fh = H - fy - 34
    dr.rounded_rectangle([60, fy, W - 60, fy + fh], radius=14, fill=hx("#131822"), outline=hx("#242D3F"))
    dr.text((84, fy + 14), f"{len(pack_mascots)} 款形象双底色反差护边实测：左侧纯黑终端 (#090C10) vs 右侧纯白桌面 (#F8FAFC)", font=f_body, fill=hx("#E2E8F0"))

    half = (W - 188) // 2
    dr.rounded_rectangle([84, fy + 46, 84 + half, fy + fh - 14], radius=10, fill=hx("#090C10"), outline=hx("#262F40"))
    dr.rounded_rectangle([104 + half, fy + 46, W - 84, fy + fh - 14], radius=10, fill=hx("#F8FAFC"), outline=hx("#CBD5E1"))
    step_x = (half - 24) // max(1, len(pack_mascots))
    for idx, m in enumerate(pack_mascots):
        sp = all_frames[m["id"]]["default"][0]
        paste_scaled_sprite(board, sp, 96 + idx * step_x, fy + 64, scale=2)
        paste_scaled_sprite(board, sp, 116 + half + idx * step_x, fy + 64, scale=2)

    out_path = SHEET_DIR / out_filename
    board.convert("RGB").save(out_path, "PNG", optimize=True)
    return out_path


def render_group_sheet(g_idx: int, group: dict, all_frames: dict[str, dict[str, list[Image.Image]]]) -> Path:
    g_mascots = [m for m in MASCOTS if m["group"] == group["id"]]
    W, H = 2400, 240 + len(g_mascots) * 258
    board = Image.new("RGBA", (W, H), hx("#0C0F16"))
    dr = ImageDraw.Draw(board)

    f_title = load_cjk_font(36, bold=True)
    f_sub = load_cjk_font(18, bold=False)
    f_h2 = load_cjk_font(20, bold=True)
    f_body = load_cjk_font(15, bold=False)
    f_small = load_cjk_font(13, bold=False)
    f_mono = load_mono_font(13, bold=False)

    grid_label = "原生 64×64 高密像素网格" if any(m.get("pixelGrid") == 64 for m in g_mascots) else "原生 32×32 像素网格"
    dr.text((56, 40), f"PixCape 主题包设定图 · {group['title']}", font=f_title, fill=hx("#F8FAFC"))
    dr.text((56, 88), f"{group['en']}   |   {grid_label} · 双层反差护边 · 红十字为精确点击热点 Hotspot", font=f_sub, fill=hx("#94A3B8"))

    cols = [
        ("default", 0, "常规指向"),
        ("click", 0, "按下脉冲"),
        ("pointer", 1, "链接悬停"),
        ("text", 0, "文本工字"),
        ("wait", 1, "全局繁忙"),
        ("crosshair", 0, "精准准星"),
        ("grab", 0, "可抓悬停"),
        ("grabbing", 1, "紧握拖拽"),
        ("not_allowed", 1, "禁用阻断"),
        ("sleep", 2, "静止打盹"),
    ]
    state_lookup = {s["id"]: s for s in STATES}

    tx, ty = 56, 138
    id_w = 420
    cell_w = (W - 112 - id_w) // len(cols)
    row_h = 244

    dr.rounded_rectangle([tx, ty, W - 56, ty + 52], radius=10, fill=hx("#141923"), outline=hx("#242C3D"))
    dr.text((tx + 20, ty + 15), "角色/符号与色板", font=f_body, fill=hx("#CBD5E1"))
    for ci, (sid, _, cname) in enumerate(cols):
        cx = tx + id_w + ci * cell_w
        dr.text((cx + 16, ty + 8), cname, font=f_body, fill=hx("#F1F5F9"))
        dr.text((cx + 16, ty + 29), state_lookup[sid]["css"], font=f_mono, fill=hx("#64748B"))

    for ri, m in enumerate(g_mascots):
        ry = ty + 66 + ri * (row_h + 14)
        dr.rounded_rectangle([tx, ry, W - 56, ry + row_h], radius=14, fill=hx("#131822"), outline=hx("#232B3B"))

        ht = checker_tile(128, 128, cell=16, dark=True)
        board.alpha_composite(ht, (tx + 20, ry + 24))
        dr.rectangle([tx + 20, ry + 24, tx + 148, ry + 152], outline=hx("#2B354A"))
        paste_scaled_sprite(board, all_frames[m["id"]]["default"][0], tx + 20, ry + 24, scale=4, hotspot=[2, 2])

        dr.text((tx + 164, ry + 22), f"{m['name']} [{m['kind']}]", font=f_h2, fill=hx("#F8FAFC"))
        dr.text((tx + 164, ry + 54), f"{m['cn_name']} · {m['product']}", font=f_body, fill=hx("#CBD5E1"))
        for si, sw_hex in enumerate(m["palette"]):
            sx = tx + 164 + si * 32
            dr.rounded_rectangle([sx, ry + 92, sx + 24, ry + 116], radius=5, fill=hx(sw_hex), outline=hx("#334155"))
        dr.text((tx + 20, ry + 172), m["short_desc"], font=f_small, fill=hx("#94A3B8"))
        dr.text((tx + 20, ry + 198), " · ".join(m["traits"]), font=f_small, fill=hx("#64748B"))

        for ci, (sid, fi, _) in enumerate(cols):
            cx = tx + id_w + ci * cell_w
            bx = cx + (cell_w - 128) // 2
            by = ry + 32
            ct = checker_tile(128, 128, cell=16, dark=True)
            board.alpha_composite(ct, (bx, by))
            dr.rectangle([bx, by, bx + 128, by + 128], outline=hx("#252F42"))
            paste_scaled_sprite(board, all_frames[m["id"]][sid][fi], bx, by, scale=4, hotspot=state_lookup[sid]["hotspot"])
            hs = state_lookup[sid]["hotspot"]
            dr.text((bx + 10, by + 138), f"HS({hs[0]},{hs[1]}) · {state_lookup[sid]['fps']}fps", font=f_mono, fill=hx("#64748B"))

    out_path = SHEET_DIR / f"group-{chr(65 + g_idx)}-{group['id']}.png"
    board.convert("RGB").save(out_path, "PNG", optimize=True)
    return out_path


def render_mascot_sheet(idx: int, m: dict, m_frames: dict[str, list[Image.Image]]) -> Path:
    W, H = 2200, 1620
    board = Image.new("RGBA", (W, H), hx("#0C0F16"))
    dr = ImageDraw.Draw(board)

    f_title = load_cjk_font(36, bold=True)
    f_sub = load_cjk_font(18, bold=False)
    f_h2 = load_cjk_font(20, bold=True)
    f_body = load_cjk_font(16, bold=False)
    f_small = load_cjk_font(14, bold=False)
    f_mono = load_mono_font(13, bold=False)
    f_mono_b = load_mono_font(15, bold=True)

    state_lookup = {s["id"]: s for s in STATES}

    dr.text((56, 42), f"{m['name']}（{m['cn_name']} · {m['kind']}）· 全状态动态鼠标指针设定图", font=f_title, fill=hx("#F8FAFC"))
    dr.text((56, 92), f"产品归属：{m['product']}   |   {m['tagline']}", font=f_sub, fill=hx("#94A3B8"))

    dr.rounded_rectangle([56, 140, 720, 560], radius=14, fill=hx("#131822"), outline=hx("#242D3F"))
    bp_title = (
        "4× 高密像素网格与双层反差描边蓝图 (64×64 Hi-Res Pixel)"
        if m.get("pixelGrid") == 64
        else "8× 像素网格与双层反差描边蓝图 (32×32 Base)"
    )
    dr.text((80, 162), bp_title, font=f_h2, fill=hx("#F1F5F9"))

    bp_tile = checker_tile(256, 256, cell=16, dark=True)
    board.alpha_composite(bp_tile, (80, 206))
    dr.rectangle([80, 206, 336, 462], outline=hx("#334155"))
    paste_scaled_sprite(board, m_frames["default"][0], 80, 206, scale=8, hotspot=[2, 2], show_grid=True)
    dr.text((80, 476), "Hotspot: (2, 2) px   |   1px #12151C + 1px #FFFFFF", font=f_mono, fill=hx("#94A3B8"))

    dr.text((360, 208), "角色色板", font=f_body, fill=hx("#CBD5E1"))
    for si, sw_hex in enumerate(m["palette"]):
        sy = 244 + si * 36
        dr.rounded_rectangle([360, sy, 398, sy + 26], radius=6, fill=hx(sw_hex), outline=hx("#334155"))
        dr.text((410, sy + 4), sw_hex, font=f_mono_b, fill=hx("#E2E8F0"))

    dr.text((520, 208), "核心动态特征", font=f_body, fill=hx("#CBD5E1"))
    for ti, tr in enumerate(m["traits"]):
        dr.text((520, 246 + ti * 36), f"· {tr}", font=f_small, fill=hx("#94A3B8"))

    dr.rounded_rectangle([744, 140, W - 56, 560], radius=14, fill=hx("#131822"), outline=hx("#242D3F"))
    dr.text((772, 162), "关键动态交互逐帧拆解（4-Frame Motion Strips）", font=f_h2, fill=hx("#F1F5F9"))

    strips = [
        ("click", "按下瞬态冲击 · Click Impulse (83ms/f)"),
        ("wait", "全局繁忙循环 · Busy Loop (125ms/f)"),
        ("grabbing", "紧握拖拽发力 · Closed Drag (166ms/f)"),
        ("ns_resize" if m["id"] == "ollama" else "sleep", "长颈拉伸彩蛋 · NS-Resize" if m["id"] == "ollama" else "静止休眠彩蛋 · AFK Sleep (330ms/f)"),
    ]
    for si, (sid, stitle) in enumerate(strips):
        px = 772 + (si % 2) * 684
        py = 208 + (si // 2) * 168
        dr.rounded_rectangle([px, py, px + 656, py + 152], radius=10, fill=hx("#0E121A"), outline=hx("#222B3C"))
        dr.text((px + 16, py + 12), stitle, font=f_small, fill=hx("#CBD5E1"))
        for fi in range(4):
            fx = px + 20 + fi * 156
            fy = py + 42
            ftile = checker_tile(96, 96, cell=12, dark=True)
            board.alpha_composite(ftile, (fx, fy))
            dr.rectangle([fx, fy, fx + 96, fy + 96], outline=hx("#252F42"))
            if m_frames[sid][fi].width == 64:
                paste_scaled_sprite(board, m_frames[sid][fi], fx + 16, fy + 16, scale=2, hotspot=state_lookup[sid]["hotspot"])
            else:
                paste_scaled_sprite(board, m_frames[sid][fi], fx, fy, scale=3, hotspot=state_lookup[sid]["hotspot"])
            dr.text((fx + 104, fy + 38), f"F{fi + 1}", font=f_mono_b, fill=hx("#E2E8F0"))
            if fi < 3:
                dr.text((fx + 128, fy + 38), "→", font=f_mono_b, fill=hx("#475569"))

    dr.rounded_rectangle([56, 586, W - 56, H - 46], radius=14, fill=hx("#131822"), outline=hx("#242D3F"))
    dr.text((80, 610), "操作系统全状态覆盖矩阵（16 Standard & Ambient Cursor Roles）", font=f_h2, fill=hx("#F1F5F9"))

    gx0, gy0 = 80, 658
    cw = (W - 160) // 8
    ch = 436
    for idx_s, st in enumerate(STATES):
        cx = gx0 + (idx_s % 8) * cw
        cy = gy0 + (idx_s // 8) * (ch + 16)
        card_w = cw - 14
        dr.rounded_rectangle([cx, cy, cx + card_w, cy + ch], radius=12, fill=hx("#0E121A"), outline=hx("#222B3C"))
        dr.text((cx + 14, cy + 14), st["name"], font=f_body, fill=hx("#F8FAFC"))
        dr.text((cx + 14, cy + 38), f"{st['css']} · ({st['hotspot'][0]},{st['hotspot'][1]})", font=f_mono, fill=hx("#94A3B8"))

        p_size = 128
        px = cx + (card_w - p_size) // 2
        py = cy + 68
        ptile = checker_tile(p_size, p_size, cell=16, dark=True)
        board.alpha_composite(ptile, (px, py))
        dr.rectangle([px, py, px + p_size, py + p_size], outline=hx("#283246"))
        paste_scaled_sprite(board, m_frames[st["id"]][0], px, py, scale=4, hotspot=st["hotspot"])

        ly = py + p_size + 14
        half_w = (card_w - 34) // 2
        dr.rounded_rectangle([cx + 14, ly, cx + 14 + half_w, ly + 76], radius=8, fill=hx("#090C10"), outline=hx("#232C3D"))
        dr.rounded_rectangle([cx + 20 + half_w, ly, cx + card_w - 14, ly + 76], radius=8, fill=hx("#F8FAFC"), outline=hx("#CBD5E1"))
        paste_scaled_sprite(board, m_frames[st["id"]][1], cx + 14 + (half_w - 64) // 2, ly + 6, scale=2)
        paste_scaled_sprite(board, m_frames[st["id"]][1], cx + 20 + half_w + (half_w - 64) // 2, ly + 6, scale=2)

        my = ly + 90
        for fi in range(4):
            mfx = cx + 16 + fi * 54
            paste_scaled_sprite(board, m_frames[st["id"]][fi], mfx, my, scale=1)
            dr.text((mfx + 8, my + 34), f"f{fi + 1}", font=f_mono, fill=hx("#64748B"))

        dr.text((cx + 14, cy + ch - 34), st["desc"], font=f_small, fill=hx("#94A3B8"))

    out_path = SHEET_DIR / f"{idx + 1:02d}-{m['id']}-design-sheet.png"
    board.convert("RGB").save(out_path, "PNG", optimize=True)
    return out_path


def render_pack_animated_gif(
    all_frames: dict[str, dict[str, list[Image.Image]]],
    pack_mascots: list[dict],
    title_text: str,
    out_filename: str,
    width: int = 1860,
) -> Path:
    """Animated GIF displaying a theme pack (2 rows) animating live!"""
    W, H = width, 620
    f_title = load_cjk_font(26, bold=True)
    f_body = load_cjk_font(13, bold=True)
    f_small = load_cjk_font(11, bold=False)

    gif_frames: list[Image.Image] = []
    cols_n = (len(pack_mascots) + 1) // 2
    col_w = (W - 60) // cols_n
    row_h = 250

    for step in range(8):
        fi = step % 4
        board = Image.new("RGBA", (W, H), hx("#0C0F16"))
        dr = ImageDraw.Draw(board)
        dr.text((30, 22), title_text, font=f_title, fill=hx("#F8FAFC"))

        for mi, m in enumerate(pack_mascots):
            c = mi % cols_n
            r = mi // cols_n
            cx = 30 + c * col_w
            cy = 76 + r * (row_h + 14)
            dr.rounded_rectangle([cx, cy, cx + col_w - 8, cy + row_h], radius=11, fill=hx("#131822"), outline=hx("#252F42"))
            dr.text((cx + 10, cy + 10), m["name"], font=f_body, fill=hx("#F8FAFC"))
            dr.text((cx + 10, cy + 31), m["product"][:18], font=f_small, fill=hx("#94A3B8"))

            ct1 = checker_tile(68, 68, cell=12, dark=True)
            board.alpha_composite(ct1, (cx + 10, cy + 56))
            paste_scaled_sprite(board, all_frames[m["id"]]["default"][fi], cx + 12, cy + 58, scale=2)

            ct2 = checker_tile(68, 68, cell=12, dark=True)
            board.alpha_composite(ct2, (cx + 82, cy + 56))
            paste_scaled_sprite(board, all_frames[m["id"]]["wait"][fi], cx + 84, cy + 58, scale=2)

            for bi, bsid in enumerate(("click", "pointer", "grabbing", "sleep")):
                paste_scaled_sprite(board, all_frames[m["id"]][bsid][fi], cx + 12 + bi * 35, cy + 146, scale=1)
            dr.text((cx + 10, cy + 194), f"{m['cn_name']} · {m['kind']}", font=f_small, fill=hx("#CBD5E1"))
            for si, sw in enumerate(m["palette"][:4]):
                dr.rounded_rectangle([cx + 10 + si * 19, cy + 218, cx + 24 + si * 19, cy + 232], radius=3, fill=hx(sw))

        gif_frames.append(board.convert("P", palette=Image.Palette.ADAPTIVE, colors=255))

    gif_path = SHEET_DIR / out_filename
    gif_frames[0].save(gif_path, save_all=True, append_images=gif_frames[1:], duration=160, loop=0, optimize=True)
    return gif_path


def png_to_data_url(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def main():
    packs = [
        {
            "id": "ai_icons",
            "name": "AI & Agents 首发包",
            "en": "AI & Agents Starter Pack",
            "status": "installed",
            "desc": "22 款知名 AI 官方吉祥物与 2026 最新极简品牌动态符号",
        },
        {
            "id": "trendy_ip",
            "name": "热门萌宠与潮玩包",
            "en": "Trendy Cute & Pop IP Pack",
            "status": "installed",
            "desc": "20 款顶流萌宠与潮玩 IP：吉伊卡哇八小只全员、暹罗厘普四荤一素全员、水豚噜噜、赞萌露比、黄油小熊、小熊虫、月薪猫、线条小狗、拉布布",
        },
        {
            "id": "custom_local",
            "name": "我的自定义主题",
            "en": "My Custom Capes",
            "status": "custom",
            "desc": "本地导入透明 PNG 并自动生成双层反差描边与热点校准的自定义指针包",
        },
        {
            "id": "arcade_game",
            "name": "街机与游戏包",
            "en": "Arcade & Gaming Pack",
            "status": "slot",
            "desc": "可扩展主题包槽位：像素掌机、RPG 道具与独立游戏角色指针",
        },
    ]
    for m in MASCOTS:
        m.setdefault("pack", "ai_icons")

    all_roles = STATES + EXTRA_OS_STATES
    all_frames: dict[str, dict[str, list[Image.Image]]] = {}
    js_bundle = {
        "packs": packs,
        "groups": GROUPS,
        "mascots": MASCOTS,
        "states": STATES,
        "frames2x": {},
    }

    for m in MASCOTS:
        mid = m["id"]
        all_frames[mid] = {}
        js_bundle["frames2x"][mid] = {}
        m_dir = SPRITE_DIR / mid
        m_dir.mkdir(parents=True, exist_ok=True)

        atlas_1x = Image.new("RGBA", (32 * 4, 32 * len(STATES)), TRANSPARENT)
        atlas_2x = Image.new("RGBA", (64 * 4, 64 * len(STATES)), TRANSPARENT)

        for si, st in enumerate(all_roles):
            sid = st["id"]
            if m.get("pack") == "trendy_ip":
                frames_2x = [render_trendy_64(mid, sid, f) for f in range(4)]
                frames_1x = [downsample_64_to_32(fr2) for fr2 in frames_2x]
                all_frames[mid][sid] = frames_2x
            else:
                frames_1x = [render_frame(mid, sid, f) for f in range(4)]
                frames_2x = [fr.resize((64, 64), Image.Resampling.NEAREST) for fr in frames_1x]
                all_frames[mid][sid] = frames_1x

            strip_1x = Image.new("RGBA", (32 * 4, 32), TRANSPARENT)
            strip_2x = Image.new("RGBA", (64 * 4, 64), TRANSPARENT)
            urls_2x = []
            for fi in range(4):
                fr = frames_1x[fi]
                fr2 = frames_2x[fi]
                strip_1x.alpha_composite(fr, (fi * 32, 0))
                strip_2x.alpha_composite(fr2, (fi * 64, 0))
                if si < len(STATES):
                    atlas_1x.alpha_composite(fr, (fi * 32, si * 32))
                    atlas_2x.alpha_composite(fr2, (fi * 64, si * 64))
                    urls_2x.append(png_to_data_url(fr2))

            strip_1x.save(m_dir / f"{sid}_strip_1x.png", "PNG", optimize=True)
            strip_2x.save(m_dir / f"{sid}_strip_2x.png", "PNG", optimize=True)
            if si < len(STATES):
                js_bundle["frames2x"][mid][sid] = urls_2x

        atlas_1x.save(SPRITE_DIR / f"{mid}_atlas_32x32.png", "PNG", optimize=True)
        atlas_2x.save(SPRITE_DIR / f"{mid}_atlas_64x64.png", "PNG", optimize=True)

    manifest = {
        "name": "PixCape — Universal Cross-Platform Dynamic Cursor Platform",
        "version": "0.2.0",
        "nativeGrid": [32, 32],
        "retinaGrid": [64, 64],
        "packs": packs,
        "groups": GROUPS,
        "mascots": MASCOTS,
        "states": STATES,
        "extraOsStates": EXTRA_OS_STATES,
    }
    (SPRITE_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (ROOT_DIR / "cursor_pack_data.js").write_text(
        "window.CURSOR_PACK_DATA = " + json.dumps(js_bundle, ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )

    ai_mascots = [m for m in MASCOTS if m.get("pack") == "ai_icons"]
    trendy_mascots = [m for m in MASCOTS if m.get("pack") == "trendy_ip"]

    print("1/5 Rendering AI & Agents Starter Pack Overview Poster (22 themes)...")
    render_pack_overview(
        all_frames,
        ai_mascots,
        "PixCape · AI & Agents 首发主题包（22 款跨平台动态指针全家福）",
        "双系列主题库：14 款萌宠与拟人角色（千问卡皮巴拉、海螺贝壳、智谱气泡眼、腾讯元宝等）+ 8 款极简品牌几何主标（千问紫晶主标、MiniMax 声波、四色 Gemini、黑白 ChatGPT、Grok Build）",
        "00-ai-mascot-pack-overview.png",
    )

    print("2/5 Rendering Trendy Cute & Pop IP Pack Overview Poster (20 themes)...")
    render_pack_overview(
        all_frames,
        trendy_mascots,
        "PixCape · 热门萌宠与潮玩主题包（20 款顶流家族 IP 动态指针全家福）",
        "吉伊卡哇八小只全员（吉伊/小八/乌萨奇/飞鼠/栗子馒头/海獭/狮萨/古本屋）+ 暹罗厘普四荤一素全员（厘普/多栋/秀珍/张田中/小河）+ 水豚噜噜/露比/黄油小熊/小熊虫/月薪猫/线条小狗/拉布布",
        "00-trendy-ip-pack-overview.png",
    )

    print("3/5 Rendering 8 Group Widescreen Boards...")
    for gi, grp in enumerate(GROUPS):
        render_group_sheet(gi, grp, all_frames)

    print(f"4/5 Rendering {len(MASCOTS)} Individual Full-State Spec Sheets...")
    for idx, m in enumerate(MASCOTS):
        render_mascot_sheet(idx, m, all_frames[m["id"]])

    print("5/5 Rendering Animated Showcase GIFs...")
    render_pack_animated_gif(
        all_frames,
        ai_mascots,
        "PixCape · 首发 AI & Agents 主题包（22 款吉祥物与品牌几何符号实时预览）",
        "00-animated-showcase.gif",
        width=1860,
    )
    render_pack_animated_gif(
        all_frames,
        trendy_mascots,
        "PixCape · 热门萌宠与潮玩包（20 款吉伊卡哇八小只、暹罗厘普家族与潮玩顶流实时动态预览）",
        "00-trendy-animated-showcase.gif",
        width=1760,
    )
    print(f"Done! Generated {len(MASCOTS)} themes × 17 roles × 4 frames = {len(MASCOTS) * 17 * 4} sprite frames.")


if __name__ == "__main__":
    main()
