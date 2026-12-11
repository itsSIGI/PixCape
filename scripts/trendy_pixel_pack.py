#!/usr/bin/env python3
"""
PixCape Pack 2 (`trendy_ip`): Native 64x64 High-Density Authentic Pixel-Art Renderer
Strictly matched against verified original IP visual sheets for all 12 trending IPs across 17 OS cursor states × 4 frames:
- chiikawa (吉伊), hachiware (小八), usagi (乌萨奇), lulu_capy (水豚噜噜), loopy (赞萌露比), butterbear (黄油小熊)
- lipu (暹罗厘普 + 张田中), duodong (比格多栋), bearisbug (小熊虫), salary_cat (月薪猫), maltese_dog (线条小狗), labubu (拉布布)
"""

from __future__ import annotations
import math
from PIL import Image, ImageDraw

INK = (26, 22, 24, 255)
HALO = (255, 255, 255, 246)
TRANSPARENT = (0, 0, 0, 0)


def hx(h: str, a: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


TRENDY_THEME_META = {
    "chiikawa":    ("#F48FB1", "#FCE4EC", "#D81B60", "#38BDF8", INK),
    "hachiware":   ("#6CA6D9", "#BFDBFE", "#3B82F6", "#F9A8B8", INK),
    "usagi":       ("#F59E0B", "#FAE5B0", "#D97706", "#F472B6", INK),
    "momonga":     ("#8FB2D9", "#FFFFFF", "#5C85B5", "#F48FB1", INK),
    "kurimanju":   ("#8A5A3B", "#F5DFB5", "#5C3A24", "#FACC15", INK),
    "rakko":       ("#C89B6E", "#DEC29B", "#7C5333", "#FB7185", INK),
    "shisa":       ("#D98245", "#F8E8B8", "#9E5322", "#FACC15", INK),
    "furuhonya":   ("#F299A6", "#FAD4D8", "#D15A70", "#4ADE80", INK),
    "lulu_capy":   ("#FF7A1A", "#FAD355", "#C25E14", "#38BDF8", INK),
    "loopy":       ("#E86B96", "#F4B2C4", "#B8325A", "#FCE7F3", INK),
    "butterbear":  ("#E5B170", "#F2C991", "#B87E3D", "#7CC6A6", INK),
    "lipu":        ("#F28526", "#EFE3D3", "#463D38", "#22C55E", INK),
    "duodong":     ("#8F5D38", "#FFFFFF", "#5E3A20", "#F59E0B", INK),
    "xiuzhen":     ("#EC7399", "#F2B6C6", "#B83B64", "#FBCFE8", INK),
    "tianzhong":   ("#EE7B30", "#76B833", "#B85318", "#38BDF8", INK),
    "xiaohe":      ("#F5C76B", "#FFFFFF", "#D49B35", "#38BDF8", INK),
    "bearisbug":   ("#C47A53", "#F2CE96", "#9E5E3B", "#FDA4AF", INK),
    "salary_cat":  ("#3578E5", "#FFFFFF", "#B6A18E", "#60A5FA", hx("#593E31")),
    "maltese_dog": ("#F43F5E", "#FFFFFF", "#CBD5E1", "#F59E0B", INK),
    "labubu":      ("#785642", "#FAD7BA", "#4D3527", "#E14D43", INK),
}


class HiPixCanvas:
    def __init__(self, w: int = 64, h: int = 64):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()
        self.protect_holes: set[tuple[int, int]] = set()
        self.post_sprouts: list[tuple[list[tuple[int, int]], tuple[int, int, int, int]]] = []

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

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int], thick: int = 1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            if thick <= 1:
                self.set(x0, y0, c)
            else:
                self.rect(x0, y0, thick, thick, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]):
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                val = ((xx - cx) / max(0.5, rx)) ** 2 + ((yy - cy) / max(0.5, ry)) ** 2
                if val <= 1.0:
                    self.set(xx, yy, c)

    def poly(self, pts: list[tuple[int, int]], c: tuple[int, int, int, int]):
        tmp = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(tmp).polygon(pts, fill=255)
        mp = tmp.load()
        for yy in range(self.h):
            for xx in range(self.w):
                if mp[xx, yy] > 127:
                    self.set(xx, yy, c)

    def finalize(self, outline_ink=INK, halo=HALO) -> Image.Image:
        protected = self.protect_holes

        def dilate_once(base_img: Image.Image, fill_c: tuple[int, int, int, int], diag: bool = False) -> Image.Image:
            src = base_img.load()
            out = base_img.copy()
            dst = out.load()
            dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
            if diag:
                dirs += [(-1, -1), (1, -1), (-1, 1), (1, 1)]
            for y in range(self.h):
                for x in range(self.w):
                    if (x, y) in protected or src[x, y][3] > 0:
                        continue
                    for dx, dy in dirs:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.w and 0 <= ny < self.h and src[nx, ny][3] > 0:
                            dst[x, y] = fill_c
                            break
            return out

        s1 = dilate_once(self.img, outline_ink, diag=True)
        s2 = dilate_once(s1, outline_ink, diag=False)
        s3 = dilate_once(s2, halo, diag=True)
        s4 = dilate_once(s3, halo, diag=False)

        if self.post_sprouts:
            px = s4.load()
            for pts, scol in self.post_sprouts:
                for sx, sy in pts:
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = sx + dx, sy + dy
                        if 0 <= nx < self.w and 0 <= ny < self.h and px[nx, ny][3] == 0:
                            px[nx, ny] = halo
                for sx, sy in pts:
                    if 0 <= sx < self.w and 0 <= sy < self.h:
                        px[sx, sy] = scol
        return s4


def downsample_64_to_32(img64: Image.Image) -> Image.Image:
    """Clean pixel-art 2x downsample for 32x32 1x legacy slots while keeping 1-bit crisp pixel edges."""
    sm = img64.resize((32, 32), Image.Resampling.BOX)
    px = sm.load()
    out = Image.new("RGBA", (32, 32), TRANSPARENT)
    opx = out.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a >= 96:
                opx[x, y] = (r, g, b, 255 if a > 160 else 235)
    return out


# ---------------------------------------------------------------------------
# Shared 64x64 Pixel Cursor Primitives (Exact 2x of 32pt Hotspot Coordinates)
# ---------------------------------------------------------------------------

def draw_mini_pointer_64(cv: HiPixCanvas, main_c, hi_c, pulse: bool = False):
    c = hi_c if pulse else main_c
    cv.poly([(4, 4), (17, 8), (12, 12), (8, 17)], c)
    cv.line(5, 5, 14, 8, hi_c, thick=1)
    cv.set(4, 4, hi_c)


def draw_open_sasumata_64(cv: HiPixCanvas, col_main, col_hi, pulse: bool = False):
    c = col_hi if pulse else col_main
    cv.line(4, 5, 6, 13, c, thick=2)
    cv.line(6, 13, 13, 13, c, thick=2)
    cv.line(13, 6, 13, 13, c, thick=2)
    cv.line(12, 4, 13, 6, c, thick=2)
    cv.line(12, 12, 23, 23, col_main, thick=2)
    cv.set(4, 5, col_hi)
    cv.set(12, 4, col_hi)


def draw_carrot_dart_64(cv: HiPixCanvas, pulse: bool = False):
    ORG = hx("#FDBA74") if pulse else hx("#F28526")
    GRN = hx("#22C55E")
    cv.poly([(4, 4), (17, 10), (10, 17)], ORG)
    cv.rect(14, 14, 4, 2, GRN)
    cv.rect(14, 14, 2, 4, GRN)


def draw_click_sparks_64(cv: HiPixCanvas, f: int, c1, c2):
    if f == 0:
        for sx, sy in ((3, 15), (15, 3), (2, 9), (9, 2), (18, 9), (9, 18)):
            cv.rect(sx, sy, 2, 2, c1)
    elif f == 1:
        for sx, sy in ((2, 20), (20, 2), (5, 23), (23, 5), (15, 15)):
            cv.rect(sx, sy, 2, 2, c2)
    elif f == 2:
        for sx, sy in ((3, 25), (25, 3), (19, 19)):
            cv.rect(sx, sy, 2, 2, c1)


def draw_bespoke_pointer_64(cv: HiPixCanvas, mid: str, tap: int = 0, f: int = 0):
    """
    12 Character-Specific Link-Hover (`pointer`) Props!
    Every prop's active tip aligns squarely with hotspot (14, 4) (= (7, 2) in 32pt).
    """
    oy = tap * 2
    alt = f % 2

    if mid == "chiikawa":
        # Wide-open Upright Pink Y-Pronged Sasumata Fork + lucky green sprout beside shaft!
        PK, PK_HI, GRN = hx("#F48FB1"), hx("#FCE4EC"), hx("#4ADE80")
        for hy in range(4 + oy, 12 + oy):
            for hx_i in range(11, 17):
                cv.protect_holes.add((hx_i, hy))
        cv.line(7, 5 + oy, 9, 13 + oy, PK, thick=2)
        cv.line(19, 5 + oy, 17, 13 + oy, PK, thick=2)
        cv.hline(9, 18, 13 + oy, PK)
        cv.hline(9, 18, 14 + oy, PK)
        cv.rect(13, 14 + oy, 3, 15, PK)
        cv.set(7, 5 + oy, PK_HI); cv.set(19, 5 + oy, PK_HI)
        if alt == 0:
            cv.rect(6, 19 + oy, 2, 2, GRN)

    elif mid == "hachiware":
        # Hachiware IS a cat: pure white padded cat paw with pink toe beans + blue musical note!
        W, PAD, BLU = hx("#FFFFFF"), hx("#F9A8B8"), hx("#6CA6D9")
        cv.ellipse(14, 10 + oy, 3.5, 5.2, W)
        cv.ellipse(8, 15 + oy, 2.8, 3.8, W)
        cv.ellipse(20, 15 + oy, 2.8, 3.8, W)
        cv.ellipse(14, 20 + oy, 7.2, 6.0, W)
        cv.ellipse(14, 10 + oy, 1.5, 1.8, PAD)
        cv.ellipse(14, 20 + oy, 3.2, 2.4, PAD)
        cv.rect(10, 25 + oy, 9, 3, BLU)

    elif mid == "usagi":
        # Usagi's signature orange-yellow battle baton stick + chaotic golden "Yaha!" star at (14, 4)!
        YL, YL_HI, ORG = hx("#FACC15"), hx("#FEF08A"), hx("#F59E0B")
        cv.ellipse(14, 7 + oy, 3.2, 3.2, ORG)
        cv.rect(13, 9 + oy, 3, 18, YL)
        cv.ellipse(14, 27 + oy, 3.0, 2.4, ORG)
        cv.rect(13, 4 + oy, 2, 2, YL_HI)
        if alt == 0:
            cv.rect(7, 7 + oy, 2, 2, YL_HI)
            cv.rect(20, 8 + oy, 2, 2, ORG)

    elif mid == "lulu_capy":
        # Plump orange tangerine topped with crisp green leaf pointing right at (14, 4)!
        ORG, ORG_HI, GRN, CYN = hx("#FF7A1A"), hx("#FDBA74"), hx("#22C55E"), hx("#7DD3FC")
        cv.poly([(14, 4 + oy), (11, 10 + oy), (17, 10 + oy)], GRN)
        cv.line(15, 8 + oy, 20, 10 + oy, GRN, thick=2)
        cv.ellipse(14, 17 + oy, 7.2, 6.2, ORG)
        cv.ellipse(11, 15 + oy, 2.0, 1.5, ORG_HI)
        # Tiny hot-spring water droplet
        cv.rect(6, 13 + oy + alt, 2, 2, CYN)

    elif mid == "loopy":
        # Superstar Zanmang Loopy Pink Idol Heart Lightstick Wand pointing at (14, 4)!
        PK, PK_HI, W, HND = hx("#EC4899"), hx("#FBCFE8"), hx("#FFFFFF"), hx("#F4B2C4")
        cv.rect(13, 4 + oy, 2, 2, PK_HI)
        draw_pixel_heart_64(cv, 14, 12 + oy, PK, PK_HI)
        cv.rect(13, 18 + oy, 3, 10, W)
        cv.hline(11, 17, 19 + oy, HND)

    elif mid == "butterbear":
        # Bakery Silver Dessert Fork skewering a golden melting butter cube!
        SLV, SLV_D, BTR, BTR_HI = hx("#F1F5F9"), hx("#94A3B8"), hx("#F59E0B"), hx("#FEF08A")
        # 3 silver fork tines at top (center tine at x=14, y=4)
        cv.vline(11, 5 + oy, 11 + oy, SLV)
        cv.vline(14, 4 + oy, 11 + oy, SLV)
        cv.vline(17, 5 + oy, 11 + oy, SLV)
        cv.hline(11, 17, 11 + oy, SLV_D)
        # Golden butter cube on fork
        cv.rect(9, 12 + oy, 11, 8, BTR)
        cv.rect(10, 13 + oy, 4, 3, BTR_HI)
        # Fork handle
        cv.rect(13, 20 + oy, 3, 9, SLV_D)

    elif mid == "lipu":
        # Depressed Carrot 'Zhang Tianzhong' standing upright as the link-hover pointer!
        ORG, ORGD, GRN, W, E = hx("#F28526"), hx("#C25E14"), hx("#22C55E"), hx("#FFFFFF"), hx("#18181B")
        cv.poly([(14, 4 + oy), (11, 10 + oy), (17, 10 + oy)], GRN)
        cv.poly([(9, 11 + oy), (19, 11 + oy), (17, 26 + oy), (14, 29 + oy), (11, 26 + oy)], ORG)
        for ex in (12, 16):
            cv.rect(ex - 1, 15 + oy, 3, 3, W)
            cv.set(ex, 16 + oy, E)
            cv.hline(ex - 1, ex + 1, 14 + oy, E)
            cv.hline(ex - 1, ex + 1, 18 + oy, ORGD)
        cv.hline(13, 15, 21 + oy, E)

    elif mid == "duodong":
        # Crispy white cartoon Dog Bone standing upright pointing at (14, 4)!
        W, S = hx("#FFFFFF"), hx("#CBD5E1")
        cv.ellipse(11, 7 + oy, 3.0, 2.8, W)
        cv.ellipse(17, 7 + oy, 3.0, 2.8, W)
        cv.rect(12, 8 + oy, 5, 15, W)
        cv.ellipse(11, 24 + oy, 3.0, 2.8, W)
        cv.ellipse(17, 24 + oy, 3.0, 2.8, W)
        cv.vline(16, 10 + oy, 22 + oy, S)

    elif mid == "bearisbug":
        # BearisBug's viral "对你投降啦" little pink triangle flag on pole (tip squarely at 14, 4)!
        POLE, FLG, FLG_HI = hx("#8C583A"), hx("#F48FB1"), hx("#FCE4EC")
        cv.rect(13, 4 + oy, 2, 25, POLE)
        flap = alt
        cv.poly([(15, 6 + oy), (26, 11 + oy + flap), (15, 16 + oy)], FLG)
        cv.line(16, 8 + oy, 22, 11 + oy + flap, FLG_HI)

    elif mid == "salary_cat":
        # Golden Dried-Fish treat (发薪金黄小鱼干) nose-up at (14, 4) + coin glint!
        GLD, GLD_HI, GLD_D, E = hx("#F59E0B"), hx("#FDE047"), hx("#B45309"), hx("#593E31")
        cv.poly([(14, 4 + oy), (9, 13 + oy), (14, 21 + oy), (19, 13 + oy)], GLD)
        cv.poly([(14, 21 + oy), (9, 28 + oy), (19, 28 + oy)], GLD_D)
        cv.line(14, 6 + oy, 11, 13 + oy, GLD_HI)
        cv.rect(12, 10 + oy, 2, 2, E)
        if alt == 0:
            cv.rect(21, 7 + oy, 2, 2, GLD_HI)

    elif mid == "maltese_dog":
        # Maltese & Golden's signature little 5-petal yellow flower stem (小黄花送给你) pointing at (14, 4)!
        YL, ORG, GRN = hx("#FDE047"), hx("#F59E0B"), hx("#22C55E")
        for px, py in ((14, 6), (10, 9), (18, 9), (11, 14), (17, 14)):
            cv.ellipse(px, py + oy, 2.6, 2.6, YL)
        cv.ellipse(14, 10 + oy, 2.4, 2.4, ORG)
        cv.rect(13, 16 + oy, 2, 12, GRN)
        cv.ellipse(17, 22 + oy, 2.6, 1.6, GRN)

    elif mid == "labubu":
        # Labubu's furry monster hand + pointed white claw finger pointing right at (14, 4) + blind-box spark!
        FUR, FUR_D, SKIN, W, SPK = hx("#785642"), hx("#4D3527"), hx("#FAD7BA"), hx("#FFFFFF"), hx("#38BDF8")
        # Sharp white monster claw tip at (14, 4..7)
        cv.poly([(14, 4 + oy), (12, 8 + oy), (16, 8 + oy)], W)
        # Pointing peach monster index finger + 2 curled fingers
        cv.rect(12, 8 + oy, 5, 10, SKIN)
        cv.ellipse(9, 16 + oy, 2.4, 2.8, SKIN)
        cv.ellipse(19, 16 + oy, 2.4, 2.8, SKIN)
        # Jagged brown furry monster cuff
        cv.ellipse(14, 22 + oy, 7.2, 5.2, FUR)
        cv.hline(9, 19, 26 + oy, FUR_D)
        if alt == 0:
            cv.rect(7, 7 + oy, 2, 2, SPK)

    elif mid == "momonga":
        # Momonga (小桃): Juicy Pink Peach (水蜜桃) with crisp green leaf & peach tip pointing right at (14, 4)!
        PK, PK_HI, PK_D, GRN = hx("#F9A8C0"), hx("#FCE7F3"), hx("#E86B96"), hx("#4ADE80")
        cv.poly([(14, 4 + oy), (8, 12 + oy), (20, 12 + oy)], PK)
        cv.ellipse(11, 16 + oy, 5.0, 5.5, PK)
        cv.ellipse(17, 16 + oy, 5.0, 5.5, PK)
        cv.line(14, 7 + oy, 14, 19 + oy, PK_D)
        cv.ellipse(10, 14 + oy, 1.6, 2.0, PK_HI)
        cv.ellipse(9, 23 + oy, 3.4, 1.8, GRN)
        cv.ellipse(19, 23 + oy, 3.4, 1.8, GRN)

    elif mid == "kurimanju":
        # Kurimanju Senpai: Frothy Ice-Cold Golden Beer Mug (泡沫生啤马克杯) with white foam peak at (14, 4)!
        W, GLD, GLD_HI, GLS = hx("#FFFFFF"), hx("#F59E0B"), hx("#FDE047"), hx("#CBD5E1")
        # Fluffy white beer foam head peaking at (14, 4..9)
        cv.ellipse(14, 7 + oy, 3.2, 3.0, W)
        cv.ellipse(10, 10 + oy, 3.2, 2.6, W)
        cv.ellipse(18, 10 + oy, 3.2, 2.6, W)
        # Golden beer mug + handle
        cv.rect(8, 12 + oy, 12, 15, GLD)
        cv.vline(10, 14 + oy, 24 + oy, GLD_HI)
        cv.vline(21, 14 + oy, 23 + oy, GLS); cv.hline(19, 21, 14 + oy, GLS); cv.hline(19, 21, 23 + oy, GLS)
        cv.hline(8, 19, 27 + oy, GLS)

    elif mid == "rakko":
        # Rakko (#1 Ranker Sea Otter): Golden-Hilted Hero Sword pointing straight up at (14, 4)!
        SLV, W, GLD, HLT = hx("#CBD5E1"), hx("#FFFFFF"), hx("#F59E0B"), hx("#475569")
        cv.poly([(14, 4 + oy), (11, 10 + oy), (11, 21 + oy), (17, 21 + oy), (17, 10 + oy)], SLV)
        cv.vline(14, 5 + oy, 20 + oy, W)
        cv.rect(8, 21 + oy, 13, 3, GLD)
        cv.rect(13, 24 + oy, 3, 5, HLT)
        cv.rect(12, 28 + oy, 5, 2, GLD)

    elif mid == "shisa":
        # Shisa (郎拉面学徒): Bamboo Chopsticks lifting golden Ramen Noodles over a classic yellow Rou Ramen bowl!
        CHP, NDL, BWL, RED = hx("#B45309"), hx("#FDE047"), hx("#F59E0B"), hx("#EF4444")
        # Chopstick tip at (14, 4) + lifted golden noodles
        cv.line(14, 4 + oy, 22, 10 + oy, CHP, thick=2)
        cv.line(14, 7 + oy, 22, 12 + oy, CHP, thick=2)
        cv.vline(12, 8 + oy, 18 + oy, NDL); cv.vline(15, 8 + oy, 18 + oy, NDL)
        # Yellow Rou Ramen bowl at bottom
        cv.hline(7, 21, 19 + oy, RED)
        cv.poly([(7, 20 + oy), (21, 20 + oy), (18, 27 + oy), (10, 27 + oy)], BWL)

    elif mid == "furuhonya":
        # Furuhonya (古本屋): Open Vintage Mint-Green Book with red bookmark ribbon pointing at (14, 4)!
        GRN, W, RED = hx("#4ADE80"), hx("#FFFFFF"), hx("#F43F5E")
        cv.rect(13, 4 + oy, 3, 5, RED)
        cv.poly([(7, 11 + oy), (14, 8 + oy), (21, 11 + oy), (21, 26 + oy), (14, 24 + oy), (7, 26 + oy)], GRN)
        cv.rect(9, 11 + oy, 10, 12, W)
        cv.vline(14, 10 + oy, 24 + oy, GRN)

    elif mid == "xiuzhen":
        # Rabbit Xiuzhen (粉切黑兔子秀珍): Cute-yet-deadly Pink Spiked Heart Mace Wand pointing at (14, 4)!
        PK, PK_HI, W, HND = hx("#EC7399"), hx("#FCE7F3"), hx("#FFFFFF"), hx("#463D38")
        cv.poly([(14, 4 + oy), (12, 8 + oy), (16, 8 + oy)], W)
        cv.poly([(6, 12 + oy), (9, 10 + oy), (9, 14 + oy)], W)
        cv.poly([(22, 12 + oy), (19, 10 + oy), (19, 14 + oy)], W)
        draw_pixel_heart_64(cv, 14, 13 + oy, PK, PK_HI)
        cv.rect(13, 19 + oy, 3, 9, HND)

    elif mid == "tianzhong":
        # Carrot Zhang Tianzhong (打工人胡萝卜): Steaming Iced-Americano / Office Coffee Cup + rising steam at (14, 4)!
        W, COF, LID, STM = hx("#F8FAFC"), hx("#78350F"), hx("#CBD5E1"), hx("#93C5FD")
        cv.vline(14, 4 + oy, 8 + oy, STM)
        cv.vline(11, 6 + oy + alt, 9 + oy, STM)
        cv.rect(8, 11 + oy, 13, 3, LID)
        cv.poly([(9, 14 + oy), (20, 14 + oy), (18, 28 + oy), (11, 28 + oy)], W)
        cv.rect(10, 18 + oy, 9, 6, COF)

    elif mid == "xiaohe":
        # Pelican Xiaohe (快乐笨蛋鹈鹕小河): Plump Sky-Blue Fish (鹈鹕最爱一口吞的小蓝鱼) nose-up at (14, 4)!
        BLU, BLU_HI, W, E = hx("#38BDF8"), hx("#BAE6FD"), hx("#FFFFFF"), hx("#18181B")
        cv.poly([(14, 4 + oy), (8, 14 + oy), (14, 22 + oy), (20, 14 + oy)], BLU)
        cv.poly([(14, 22 + oy), (9, 28 + oy), (19, 28 + oy)], BLU)
        cv.line(14, 6 + oy, 10, 14 + oy, BLU_HI)
        cv.rect(11, 10 + oy, 2, 2, W); cv.set(12, 10 + oy, E)


def draw_paw_open_64(cv: HiPixCanvas, fur_c, pad_c, dark_c, dy: int = 0):
    """Open grab paw centered around (20, 22)."""
    for tx, ty in ((11, 15), (17, 12), (23, 12), (29, 15)):
        cv.ellipse(tx, ty + dy, 2.8, 3.8, fur_c)
        cv.ellipse(tx, ty + dy, 1.2, 1.5, pad_c)
    cv.ellipse(20, 23 + dy, 9.5, 7.5, fur_c)
    cv.ellipse(20, 24 + dy, 4.5, 3.2, pad_c)
    cv.hline(13, 27, 30 + dy, dark_c)


def draw_paw_closed_64(cv: HiPixCanvas, fur_c, pad_c, dark_c, dx: int = 0):
    """Closed gripping dorsal paw (knuckles curled inward, zero outward finger artifact!)."""
    ox = dx * 2
    for kx in (13, 18, 23, 27):
        cv.ellipse(kx + ox, 18, 3.0, 3.0, fur_c)
    cv.ellipse(20 + ox, 24, 9.5, 6.5, fur_c)
    cv.hline(13 + ox, 27 + ox, 20, dark_c)
    cv.hline(14 + ox, 26 + ox, 29, pad_c)


def draw_pelican_foot_open_64(cv: HiPixCanvas, dy: int = 0):
    """Pelican Xiaohe's splayed 3-toed golden-orange webbed pelican foot (`金黄三趾扇形连蹼脚掌`)."""
    TOE, TOE_HI, WEB, WEB_D, CLAW = (
        hx("#F7CE74"), hx("#FEF08A"), hx("#DF9C35"), hx("#B3731B"), hx("#FFFBEB"),
    )
    # Keep scalloped U-dips between the 3 toe tips crisp after 2px outline dilation!
    for hx_p in (14, 15, 16, 24, 25, 26):
        for hy_p in range(8 + dy, 15 + dy):
            cv.protect_holes.add((hx_p, hy_p))

    # 1. Warm amber interdigital webbing membranes stretched between the 3 radiating pelican toes
    cv.poly([(10, 14 + dy), (15, 17 + dy), (20, 11 + dy), (20, 26 + dy), (17, 26 + dy)], WEB)
    cv.poly([(20, 11 + dy), (25, 17 + dy), (30, 14 + dy), (23, 26 + dy), (20, 26 + dy)], WEB)
    # Scalloped webbing rim & crease lines
    cv.line(11, 15 + dy, 15, 17 + dy, WEB_D); cv.line(15, 17 + dy, 19, 13 + dy, WEB_D)
    cv.line(21, 13 + dy, 25, 17 + dy, WEB_D); cv.line(25, 17 + dy, 29, 15 + dy, WEB_D)

    # 2. Three distinct long radiating golden pelican toes + sunny highlights + tiny bird claw tips
    cv.line(18, 25 + dy, 9, 13 + dy, TOE, thick=3)
    cv.line(22, 25 + dy, 30, 13 + dy, TOE, thick=3)
    cv.rect(19, 10 + dy, 3, 17, TOE)
    cv.line(18, 24 + dy, 10, 14 + dy, TOE_HI)
    cv.vline(20, 11 + dy, 25 + dy, TOE_HI)
    cv.line(22, 24 + dy, 30, 14 + dy, TOE_HI)
    cv.rect(8, 12 + dy, 2, 2, CLAW)
    cv.rect(19, 8 + dy, 3, 2, CLAW)
    cv.rect(30, 12 + dy, 2, 2, CLAW)

    # 3. Slender bird tarsus / ankle stem at base with avian scale bands
    cv.rect(18, 25 + dy, 5, 6, TOE)
    cv.hline(18, 22, 27 + dy, WEB_D)
    cv.hline(18, 22, 29 + dy, WEB_D)


def draw_pelican_foot_closed_64(cv: HiPixCanvas, dx: int = 0):
    """Pelican Xiaohe's clenched gripping 3-toed webbed pelican foot (`三趾紧扣抓握连蹼脚掌`)."""
    ox = dx * 2
    TOE, TOE_HI, WEB, WEB_D, CLAW = (
        hx("#F7CE74"), hx("#FEF08A"), hx("#DF9C35"), hx("#B3731B"), hx("#FFFBEB"),
    )
    # Slender bird ankle stem at bottom
    cv.rect(18 + ox, 25, 5, 6, TOE)
    cv.hline(18 + ox, 22 + ox, 27, WEB_D)
    cv.hline(18 + ox, 22 + ox, 29, WEB_D)
    # Folded amber webbed foot dorsum
    cv.poly([(11 + ox, 19), (20 + ox, 15), (29 + ox, 19), (25 + ox, 25), (15 + ox, 25)], WEB)
    # 3 curled golden pelican toes bent forward & inward gripping tightly!
    for tx_c, ty_top in ((13 + ox, 16), (19 + ox, 14), (25 + ox, 16)):
        cv.rect(tx_c, ty_top, 3, 8, TOE)
        cv.vline(tx_c + 1, ty_top + 1, ty_top + 5, TOE_HI)
        cv.rect(tx_c, ty_top + 7, 3, 2, CLAW)
    cv.vline(17 + ox, 17, 23, WEB_D)
    cv.vline(23 + ox, 17, 23, WEB_D)


def draw_glove_open_64(cv: HiPixCanvas, dy: int = 0):
    """Clean 4-finger cartoon glove hand for Carrot Zhang Tianzhong (no mammal toe-bean pads)."""
    W, S = hx("#FFFFFF"), hx("#CBD5E1")
    cv.ellipse(10, 21 + dy, 2.4, 3.6, W)
    for fx, fy in ((14, 13), (19, 11), (24, 12), (28, 15)):
        cv.rect(fx, fy + dy, 3, 10, W)
    cv.ellipse(20, 23 + dy, 8.5, 6.2, W)
    cv.hline(14, 26, 28 + dy, S)


def draw_glove_closed_64(cv: HiPixCanvas, dx: int = 0):
    """Clenched 4-finger cartoon glove fist for Carrot Zhang Tianzhong."""
    ox = dx * 2
    W, S = hx("#FFFFFF"), hx("#94A3B8")
    for kx in (13, 17, 21, 25):
        cv.rect(kx + ox, 16, 4, 6, W)
    cv.ellipse(20 + ox, 23, 8.5, 5.6, W)
    cv.hline(13 + ox, 27 + ox, 21, S)


def draw_w_mouth(cv: HiPixCanvas, cx: int, cy: int, col=INK):
    cv.set(cx - 3, cy, col)
    cv.set(cx - 2, cy + 1, col)
    cv.set(cx - 1, cy + 1, col)
    cv.set(cx, cy, col)
    cv.set(cx + 1, cy + 1, col)
    cv.set(cx + 2, cy + 1, col)
    cv.set(cx + 3, cy, col)


def draw_pixel_heart_64(cv: HiPixCanvas, cx: int, cy: int, c_main, c_hi):
    cv.ellipse(cx - 3, cy - 2, 3.0, 2.8, c_main)
    cv.ellipse(cx + 3, cy - 2, 3.0, 2.8, c_main)
    cv.poly([(cx - 6, cy - 1), (cx + 6, cy - 1), (cx, cy + 6)], c_main)
    cv.rect(cx - 4, cy - 3, 2, 2, c_hi)


def draw_zzz_64(cv: HiPixCanvas, f: int, c1, c2):
    def z_glyph(ox: int, oy: int, w: int, col):
        cv.hline(ox, ox + w - 1, oy, col)
        cv.hline(ox, ox + w - 1, oy + 1, col)
        cv.line(ox + w - 1, oy + 1, ox, oy + w - 1, col, thick=2)
        cv.hline(ox, ox + w - 1, oy + w - 1, col)
        cv.hline(ox, ox + w - 1, oy + w, col)

    if f == 0:
        z_glyph(43, 20, 6, c1)
    elif f == 1:
        z_glyph(42, 18, 6, c1)
    elif f == 2:
        z_glyph(41, 19, 6, c1)
        z_glyph(49, 8, 8, c2)
    else:
        z_glyph(41, 17, 6, c1)
        z_glyph(50, 6, 8, c2)


def draw_forbidden_64(cv: HiPixCanvas, cx: int = 47, cy: int = 47, flash: bool = False):
    red = hx("#FB7185") if flash else hx("#EF4444")
    for yy in range(cy - 9, cy + 10):
        for xx in range(cx - 9, cx + 10):
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            if 42 <= d2 <= 82:
                cv.set(xx, yy, red)
            elif d2 < 42 and abs((xx - cx) - (yy - cy)) <= 2:
                cv.set(xx, yy, red)


def draw_arrow_head_64(cv: HiPixCanvas, x: int, y: int, direction: str, col):
    for i in range(6):
        if direction == "left":
            cv.vline(x + i, y - i, y + i, col)
        elif direction == "right":
            cv.vline(x - i, y - i, y + i, col)
        elif direction == "up":
            cv.hline(x - i, x + i, y + i, col)
        elif direction == "down":
            cv.hline(x - i, x + i, y - i, col)


# ---------------------------------------------------------------------------
# 12 Reference-Verified Character Drawers (Supports dx/dy shift, mood, frame, scale)
# ---------------------------------------------------------------------------

def draw_character_64(
    cv: HiPixCanvas,
    mid: str,
    dx: int = 0,
    dy: int = 0,
    mood: str = "normal",
    f: int = 0,
):
    """
    Draws the character centered around its natural (36 + dx, 36 + dy) anchor.
    Pass dx=-4, dy=-2 to center at (32, 34) for full-canvas states (`wait`, `move`, `resize`, `sleep`).
    """
    blink = (mood == "normal" and f == 3)

    if mid == "chiikawa":
        # Authentic 1.4-head-tall Nagano mochi silhouette: ULTRA-SMOOTH outer contour (arms tucked inside belly, ZERO side warts!)
        W, P, PK_TICK, E, T = hx("#FFFFFF"), hx("#FCA5B8"), hx("#E11D48"), hx("#231D1E"), hx("#38BDF8")
        cx, cy = 36 + dx, 34 + dy
        # Small pure-white semi-circular bear ears positioned naturally on upper head curve
        cv.ellipse(cx - 9, cy - 12, 3.0, 3.0, W)
        cv.ellipse(cx + 9, cy - 12, 3.0, 3.0, W)
        # Smooth continuous round mochi head + short plump lower belly (NO sticking-out side arm lumps!)
        cv.ellipse(cx, cy, 15.0, 12.0, W)
        cv.ellipse(cx, cy + 7, 13.8, 8.0, W)
        cv.ellipse(cx, cy + 11, 12.2, 6.4, W)
        # Two tiny nub legs at bottom
        cv.ellipse(cx - 6, cy + 17, 2.0, 2.0, W)
        cv.ellipse(cx + 6, cy + 17, 2.0, 2.0, W)
        # Cute little Nagano arms drawn cleanly INSIDE the white body contour (`(` and `)`)
        arm_dy = -(f % 2) if mood in ("happy", "busy") else 0
        cv.line(cx - 11, cy + 9 + arm_dy, cx - 9, cy + 12 + arm_dy, E)
        cv.line(cx + 11, cy + 9 - arm_dy, cx + 9, cy + 12 - arm_dy, E)

        cv.hline(cx - 7, cx - 5, cy - 4, E); cv.set(cx - 8, cy - 3, E)
        cv.hline(cx + 5, cx + 7, cy - 4, E); cv.set(cx + 8, cy - 3, E)

        if mood in ("sleep", "blink") or blink:
            cv.hline(cx - 8, cx - 4, cy + 1, E)
            cv.hline(cx + 4, cx + 8, cy + 1, E)
        elif mood == "error":
            # WeChat Row 2 Col 1: Big round watery teary eyes (`噙泪汪汪大圆眼`) + furrowed brows!
            for ex in (cx - 6, cx + 6):
                cv.ellipse(ex, cy + 1, 2.7, 2.8, E)
                cv.rect(ex - 1, cy - 1, 2, 2, W)
                cv.hline(ex - 1, ex + 1, cy + 3, T)
            cv.ellipse(cx - 9, cy + 3, 1.5, 1.5, T)
            cv.ellipse(cx + 9, cy + 3, 1.5, 1.5, T)
        else:
            for ex in (cx - 6, cx + 6):
                cv.ellipse(ex, cy + 1, 2.5, 2.6, E)
                cv.rect(ex - 1, cy - 1, 2, 2, W)
                cv.set(ex + 1, cy + 2, W)
                if mood == "happy":
                    cv.set(ex + 1, cy - 1, W)

        cv.ellipse(cx - 10, cy + 4, 2.8, 1.7, P)
        cv.ellipse(cx + 10, cy + 4, 2.8, 1.7, P)
        for bx in (cx - 11, cx - 9, cx + 9, cx + 11):
            cv.set(bx, cy + 4, PK_TICK)

        if mood == "error":
            cv.ellipse(cx, cy + 4, 2.3, 1.7, PK_TICK)
            cv.hline(cx - 2, cx + 2, cy + 2, E)
        elif mood == "happy":
            # WeChat Row 1 Col 5: Cheerful open pink `▽` smile under `ω` while keeping bright sparkling round eyes!
            cv.set(cx - 2, cy + 2, E); cv.set(cx - 1, cy + 3, E); cv.set(cx, cy + 2, E)
            cv.set(cx + 1, cy + 3, E); cv.set(cx + 2, cy + 2, E)
            cv.rect(cx - 1, cy + 4, 3, 2, hx("#F472B6"))
            cv.hline(cx - 1, cx + 1, cy + 6, E)
        else:
            cv.set(cx - 2, cy + 2, E); cv.set(cx - 1, cy + 3, E); cv.set(cx, cy + 2, E)
            cv.set(cx + 1, cy + 3, E); cv.set(cx + 2, cy + 2, E)
            cv.hline(cx - 1, cx, cy + 5, E)

    elif mid == "hachiware":
        W, B, P, PK_TICK, E = hx("#FFFFFF"), hx("#689FD2"), hx("#FCA5B8"), hx("#E11D48"), hx("#231D1E")
        cx, cy = 36 + dx, 34 + dy
        # Wide soft-angled blue cat ears sitting ON TOP of head (matching WeChat Row 3 Col 1!)
        cv.poly([(cx - 13, cy - 7), (cx - 9, cy - 16), (cx - 2, cy - 11)], B)
        cv.poly([(cx + 13, cy - 7), (cx + 9, cy - 16), (cx + 2, cy - 11)], B)
        # Smooth continuous round mochi head + short plump lower belly + 2 nub legs + small blue tail!
        cv.ellipse(cx, cy, 15.0, 12.0, W)
        cv.ellipse(cx, cy + 7, 13.8, 8.0, W)
        cv.ellipse(cx, cy + 11, 12.2, 6.4, W)
        cv.ellipse(cx - 6, cy + 17, 2.0, 2.0, W)
        cv.ellipse(cx + 6, cy + 17, 2.0, 2.0, W)
        cv.line(cx + 12, cy + 15, cx + 15, cy + 14, B, thick=2)

        # Connected blue top crown (`cy - 12 .. cy - 10` stays solid blue!) + rounded `八` white forehead arch below `cy - 9`!
        for yy in range(cy - 12, cy - 4):
            for xx in range(cx - 15, cx + 16):
                if ((xx - cx) / 15.1) ** 2 + ((yy - cy) / 12.1) ** 2 <= 1.0:
                    if yy <= cy - 10:
                        cv.set(xx, yy, B)
                    else:
                        v_gap = (yy - (cy - 10)) * 1.85
                        if abs(xx - cx) > v_gap and yy <= (cy - 4 if abs(xx - cx) >= 10 else cy - 6):
                            cv.set(xx, yy, B)

        arm_dy = -(f % 2) if mood in ("happy", "busy") else 0
        cv.line(cx - 11, cy + 9 + arm_dy, cx - 9, cy + 12 + arm_dy, E)
        cv.line(cx + 11, cy + 9 - arm_dy, cx + 9, cy + 12 - arm_dy, E)

        brow_dy = -1 if mood == "happy" else 0
        cv.hline(cx - 7, cx - 5, cy - 4 + brow_dy, E)
        cv.hline(cx + 5, cx + 7, cy - 4 + brow_dy, E)

        if mood == "sleep" or blink:
            cv.hline(cx - 8, cx - 4, cy + 1, E)
            cv.hline(cx + 4, cx + 8, cy + 1, E)
        else:
            # Starry sparkling round eyes on happy/singing instead of generic `^ ^`!
            r_eye = 2.8 if mood == "happy" else 2.5
            for ex in (cx - 6, cx + 6):
                cv.ellipse(ex, cy + 1, r_eye, r_eye + 0.1, E)
                cv.rect(ex - 1, cy - 1, 2, 2, W)
                cv.set(ex + 1, cy + 2, W)
                if mood == "happy":
                    cv.set(ex - 2, cy + 1, W)

        cv.ellipse(cx - 10, cy + 4, 2.8, 1.7, P)
        cv.ellipse(cx + 10, cy + 4, 2.8, 1.7, P)
        for bx in (cx - 11, cx - 9, cx + 9, cx + 11):
            cv.set(bx, cy + 4, PK_TICK)

        cv.set(cx - 2, cy + 2, E); cv.set(cx - 1, cy + 3, E); cv.set(cx, cy + 2, E)
        cv.set(cx + 1, cy + 3, E); cv.set(cx + 2, cy + 2, E)
        if mood == "happy":
            # Wider open singing cat mouth with tiny white cat fang!
            cv.rect(cx - 2, cy + 4, 5, 3, hx("#F472B6"))
            cv.set(cx - 1, cy + 4, W)
            cv.hline(cx - 2, cx + 2, cy + 7, E)
        elif mood != "sleep":
            cv.rect(cx - 1, cy + 4, 3, 2, hx("#F472B6"))
            cv.set(cx - 1, cy + 4, W)
            cv.hline(cx - 1, cx + 1, cy + 6, E)

    elif mid == "usagi":
        # Soft pale vanilla-cream (`#FDF0C4` matching WeChat Usagi!) + smooth continuous mochi body + clean slender ears!
        Y, P, PK_TICK, W, E = hx("#FDF0C4"), hx("#FCA5B8"), hx("#E11D48"), hx("#FFFFFF"), hx("#231D1E")
        cx, cy = 36 + dx, 36 + dy
        ear_dx = (f % 2) if mood in ("happy", "busy") else 0
        for ex in (cx - 5 - ear_dx, cx + 5 + ear_dx):
            cv.ellipse(ex, cy - 17, 2.4, 7.0, Y)
            cv.ellipse(ex, cy - 16, 1.1, 4.2, P)

        # Smooth continuous round mochi head + short plump lower belly + 2 nub legs (arms inside belly!)
        cv.ellipse(cx, cy, 14.6, 11.5, Y)
        cv.ellipse(cx, cy + 7, 13.4, 7.6, Y)
        cv.ellipse(cx, cy + 10, 11.8, 6.2, Y)
        cv.ellipse(cx - 6, cy + 16, 2.0, 2.0, Y)
        cv.ellipse(cx + 6, cy + 16, 2.0, 2.0, Y)
        arm_dy = -(f % 2) if mood in ("happy", "busy") else 0
        cv.line(cx - 10, cy + 8 + arm_dy, cx - 8, cy + 11 + arm_dy, E)
        cv.line(cx + 10, cy + 8 - arm_dy, cx + 8, cy + 11 - arm_dy, E)

        cv.hline(cx - 7, cx - 5, cy - 4, E); cv.set(cx - 8, cy - 3, E)
        cv.hline(cx + 5, cx + 7, cy - 4, E); cv.set(cx + 8, cy - 3, E)

        if mood == "sleep" or blink:
            cv.hline(cx - 8, cx - 4, cy + 1, E)
            cv.hline(cx + 4, cx + 8, cy + 1, E)
        else:
            for ex in (cx - 6, cx + 6):
                cv.ellipse(ex, cy + 1, 2.5, 2.6, E)
                cv.rect(ex - 1, cy - 1, 2, 2, W)
                cv.set(ex + 1, cy + 2, W)

        cv.ellipse(cx - 10, cy + 4, 2.8, 1.7, P)
        cv.ellipse(cx + 10, cy + 4, 2.8, 1.7, P)
        for bx in (cx - 11, cx - 9, cx + 9, cx + 11):
            cv.set(bx, cy + 4, PK_TICK)

        cv.set(cx - 2, cy + 2, E); cv.set(cx - 1, cy + 3, E); cv.set(cx, cy + 2, E)
        cv.set(cx + 1, cy + 3, E); cv.set(cx + 2, cy + 2, E)
        cv.set(cx + 3, cy + 1, E)
        if mood in ("happy", "busy"):
            cv.ellipse(cx, cy + 5, 2.1, 1.7, hx("#F472B6"))
            cv.hline(cx - 1, cx + 1, cy + 7, E)
        else:
            cv.hline(cx - 1, cx, cy + 5, E)

    elif mid == "lulu_capy":
        Y, O_SN, O_SH, ORG, GRN, W, E, PANTS = (
            hx("#FAD355"), hx("#F08C35"), hx("#D97224"), hx("#FF7A1A"),
            hx("#22C55E"), hx("#FFFFFF"), hx("#231916"), hx("#B87A44"),
        )
        cx, cy = 36 + dx, 30 + dy
        org_dy = -(f % 2) if mood in ("happy", "busy") else 0
        cv.ellipse(cx, cy - 17 + org_dy, 4.6, 3.6, ORG)
        cv.hline(cx - 1, cx + 1, cy - 21 + org_dy, GRN)

        cv.ellipse(cx - 15, cy - 7, 3.2, 2.3, Y)
        cv.ellipse(cx + 15, cy - 7, 3.2, 2.3, Y)
        cv.ellipse(cx, cy, 15.5, 12.5, Y)
        cv.hline(cx - 4, cx + 4, cy - 13, O_SH)
        cv.ellipse(cx, cy + 21, 13.0, 7.0, PANTS)
        cv.ellipse(cx, cy + 17, 12.5, 4.5, Y)

        cv.ellipse(cx, cy + 9, 17.5, 10.2, O_SN)
        cv.hline(cx - 13, cx + 13, cy + 17, O_SH)
        cv.set(cx - 5, cy + 6, O_SH)
        cv.set(cx + 5, cy + 6, O_SH)

        if mood == "happy":
            cv.ellipse(cx, cy + 13, 6.0, 3.5, hx("#7C2D12"))
            cv.rect(cx - 3, cy + 11, 2, 2, W)
        elif mood == "sleep":
            cv.hline(cx - 3, cx + 3, cy + 13, E)
            # Expanding cyan sleep snot-bubble!
            cv.ellipse(cx + 14, cy + 4, 2.5 + (f % 2), 2.5 + (f % 2), hx("#7DD3FC"))
        else:
            cv.line(cx - 5, cy + 13, cx + 2, cy + 14, E)
            cv.line(cx + 2, cy + 14, cx + 6, cy + 12, E)
            cv.rect(cx - 3, cy + 14, 2, 2, W)

        cv.hline(cx - 10, cx - 7, cy - 8, E)
        cv.hline(cx + 7, cx + 10, cy - 8, E)
        if mood == "sleep" or blink:
            cv.hline(cx - 11, cx - 6, cy - 3, E)
            cv.hline(cx + 6, cx + 11, cy - 3, E)
        else:
            for ex, pup_dx in ((cx - 8, 1), (cx + 8, -1)):
                cv.ellipse(ex, cy - 3, 3.2, 3.0, W)
                cv.ellipse(ex + pup_dx, cy - 3, 2.1, 2.3, E)
                cv.set(ex + pup_dx - 1, cy - 4, W)

    elif mid == "loopy":
        PK, PK_D, PK_BL, NOSE, W, E = (
            hx("#F4B2C4"), hx("#D97A96"), hx("#EB7B9E"), hx("#2D1119"), hx("#FFFFFF"), hx("#1F1216"),
        )
        cx, cy = 36 + dx, 35 + dy
        for ex in (cx - 13, cx + 13):
            cv.ellipse(ex, cy - 13, 3.8, 3.8, PK)
            cv.ellipse(ex, cy - 13, 1.8, 1.8, PK_D)

        cv.ellipse(cx, cy - 6, 14.2, 11.5, PK)
        cv.ellipse(cx, cy + 4, 18.2, 12.0, PK)
        cv.ellipse(cx, cy + 18, 10.0, 4.5, PK_D)
        cv.ellipse(cx - 13, cy + 5, 3.8, 2.3, PK_BL)
        cv.ellipse(cx + 13, cy + 5, 3.8, 2.3, PK_BL)

        if mood == "sleep" or blink:
            cv.hline(cx - 12, cx - 8, cy - 3, E)
            cv.hline(cx + 8, cx + 12, cy - 3, E)
        else:
            # Zanmang Loopy keeps her glossy dark bean eyes; on `happy` she raises diva brows with bright eye glints!
            if mood == "happy":
                cv.hline(cx - 12, cx - 9, cy - 7, E)
                cv.hline(cx + 9, cx + 12, cy - 7, E)
            for ex in (cx - 10, cx + 10):
                cv.rect(ex - 1, cy - 4, 3, 3, E)
                cv.set(ex - 1, cy - 4, W)
                if mood == "happy":
                    cv.set(ex + 1, cy - 2, W)

        cv.ellipse(cx, cy + 1, 4.4, 3.2, NOSE)
        cv.hline(cx - 2, cx, cy - 1, hx("#8A4F60"))

        mouth_h = 5 if mood == "happy" else 3
        cv.hline(cx - 4, cx + 4, cy + 7, E)
        cv.rect(cx - 3, cy + 8, 7, mouth_h, hx("#B8325A"))
        cv.hline(cx - 2, cx + 2, cy + 8 + mouth_h, hx("#E06388"))
        cv.rect(cx - 1, cy + 8, 3, 2, W)

        sprout_shift = (f % 2) if mood in ("happy", "busy") else 0
        sprout_pts = [
            (cx + sprout_shift, cy - 21),
            (cx + sprout_shift, cy - 20),
            (cx + sprout_shift, cy - 19),
            (cx - 1 + sprout_shift, cy - 22),
            (cx - 2 + sprout_shift, cy - 23),
            (cx + 2 + sprout_shift, cy - 20),
            (cx + 3 + sprout_shift, cy - 21),
        ]
        cv.post_sprouts.append((sprout_pts, hx("#9E4258")))

    elif mid == "butterbear":
        B, BH, BD, P, MINT, W, E = (
            hx("#E5B170"), hx("#F2C991"), hx("#B87E3D"), hx("#F48C8C"),
            hx("#7CC6A6"), hx("#FFFFFF"), hx("#362013"),
        )
        cx, cy = 36 + dx, 35 + dy
        for ex in (cx - 15, cx + 15):
            cv.ellipse(ex, cy - 15, 6.0, 6.0, B)
            cv.ellipse(ex, cy - 14, 3.0, 3.0, BD)

        cv.ellipse(cx, cy - 1, 17.5, 14.5, B)
        cv.ellipse(cx, cy + 3, 18.2, 11.5, B)
        cv.ellipse(cx, cy + 4, 7.5, 5.2, BH)
        cv.ellipse(cx, cy + 18, 12.0, 5.5, W)
        cv.ellipse(cx, cy + 17, 5.0, 2.8, MINT)

        cv.hline(cx - 10, cx - 8, cy - 7, BD)
        cv.hline(cx + 8, cx + 10, cy - 7, BD)
        if mood == "sleep" or blink:
            cv.hline(cx - 10, cx - 6, cy - 1, E)
            cv.hline(cx + 6, cx + 10, cy - 1, E)
        elif mood == "happy":
            # Butterbear's signature idol wink (`;D`): left eye playful wink, right plush button eye round & starry!
            cv.line(cx - 11, cy - 2, cx - 7, cy - 1, E)
            cv.line(cx - 7, cy - 1, cx - 11, cy + 1, E)
            cv.ellipse(cx + 8, cy - 1, 3.1, 3.3, E)
            cv.rect(cx + 7, cy - 3, 2, 2, W)
            cv.set(cx + 9, cy, W)
        else:
            for ex in (cx - 8, cx + 8):
                cv.ellipse(ex, cy - 1, 3.0, 3.2, E)
                cv.rect(ex - 1, cy - 3, 2, 2, W)
                cv.set(ex + 1, cy, W)

        cv.ellipse(cx - 13, cy + 4, 3.5, 2.2, P)
        cv.ellipse(cx + 13, cy + 4, 3.5, 2.2, P)
        cv.ellipse(cx, cy + 2, 2.2, 1.6, E)
        cv.ellipse(cx, cy + 7, 3.6 if mood in ("happy", "busy") else 3.0, 2.5 if mood in ("happy", "busy") else 2.2, hx("#D95B5B"))
        cv.hline(cx - 2, cx + 2, cy + 5, BH)

    elif mid == "lipu":
        CR, CRD, MASK, W, E = hx("#EFE3D3"), hx("#D8C7B2"), hx("#463D38"), hx("#FFFFFF"), hx("#171412")
        cx, cy = 36 + dx, 36 + dy
        cv.poly([(cx - 16, cy - 10), (cx - 15, cy - 25), (cx - 5, cy - 15)], MASK)
        cv.poly([(cx + 16, cy - 10), (cx + 15, cy - 25), (cx + 5, cy - 15)], MASK)
        cv.ellipse(cx, cy, 17.5, 13.5, CR)
        cv.ellipse(cx, cy + 4, 18.5, 10.5, CR)
        cv.ellipse(cx, cy + 17, 11.0, 5.5, CRD)
        cv.ellipse(cx - 6, cy + 19, 2.8, 2.2, MASK)
        cv.ellipse(cx + 6, cy + 19, 2.8, 2.2, MASK)
        cv.ellipse(cx, cy + 1, 11.5, 8.8, MASK)

        if mood == "sleep" or blink:
            cv.hline(cx - 8, cx - 2, cy, W)
            cv.hline(cx + 2, cx + 8, cy, W)
        else:
            pup_dx = [-1, 0, 1, 0][f % 4] if mood == "busy" else 0
            for ex in (cx - 5, cx + 5):
                cv.ellipse(ex, cy, 4.4, 4.6, W)
                cv.rect(ex + pup_dx, cy, 2, 2, hx("#EF4444") if mood == "error" else E)
            if mood != "happy":
                cv.line(cx - 9, cy - 5, cx - 1, cy - 2, MASK, thick=2)
                cv.line(cx + 9, cy - 5, cx + 1, cy - 2, MASK, thick=2)

        if mood == "happy":
            # Chaotic wide-eyed Siamese open pink cat-fang grin!
            cv.rect(cx - 2, cy + 6, 5, 2, hx("#F472B6"))
            cv.set(cx - 2, cy + 6, W); cv.set(cx + 2, cy + 6, W)
        else:
            cv.hline(cx - 2, cx + 2, cy + 7, E)

    elif mid == "duodong":
        # Matched 1:1 to WeChat 比格多栋 Row 3 Col 2:
        # ONE smooth unbroken convex dome across top of skull + ears (NO twin ear humps above head!),
        # large bright-white eye sockets with upper-right tucked black pupils clearly legible at 1:1 40pt, and sly smirk!
        BR, EAR_C, W, T, RED, E = (
            hx("#D2965A"), hx("#C7894E"), hx("#FFFFFF"), hx("#38BDF8"), hx("#E06D53"), hx("#181512"),
        )
        cx, cy = 36 + dx, 33 + dy
        ear_flap = (f % 2) * 2 if mood in ("happy", "busy") else 0

        # Smooth wide beagle top skull + thick low-hanging rounded hound ears flaring wider at the bottom lobes!
        cv.ellipse(cx - 11, cy - 5, 7.5, 9.2, EAR_C)
        cv.ellipse(cx + 11, cy - 5, 7.5, 9.2, EAR_C)
        cv.ellipse(cx, cy - 3, 15.5, 10.6, BR)
        cv.ellipse(cx - 14 - ear_flap, cy + 6 - ear_flap, 6.2, 9.8, EAR_C)
        cv.ellipse(cx + 14 + ear_flap, cy + 6 - ear_flap, 6.2, 9.8, EAR_C)

        # Wide squat standing white beagle chest/belly + outer-corner stubby feet + tiny left tail tip
        cv.ellipse(cx, cy + 15, 9.6, 5.6, W)
        cv.ellipse(cx - 7, cy + 20, 2.2, 1.8, W)
        cv.ellipse(cx + 7, cy + 20, 2.2, 1.8, W)
        cv.line(cx - 10, cy + 18, cx - 13, cy + 17, W, thick=2)

        # Inner ear-to-cheek black contour lines ONLY below brow level (`cy - 3` down to `cy + 11`) — top dome stays unbroken!
        cv.line(cx - 12, cy - 3, cx - 11, cy + 10, E, thick=2)
        cv.line(cx + 12, cy - 3, cx + 11, cy + 10, E, thick=2)

        # Solid golden-tan forehead + rounded-top white vertical blaze starting mid-forehead (`cy - 6`)
        cv.ellipse(cx, cy - 1, 11.5, 11.5, BR)
        cv.ellipse(cx, cy - 4, 2.3, 2.5, W)
        cv.rect(cx - 2, cy - 4, 5, 10, W)
        # Plump low-slung white beagle muzzle/jowls + crisp black chin curve separating chin from chest
        cv.ellipse(cx, cy + 8, 11.2, 4.8, E)
        cv.ellipse(cx, cy + 7, 10.8, 4.8, W)

        if mood == "sleep" or blink:
            cv.hline(cx - 10, cx - 3, cy + 1, E)
            cv.hline(cx + 3, cx + 10, cy + 1, E)
        elif mood == "happy":
            # WeChat 比格多栋 Row 3 Col 1: Playful left-eye wink (`> ●`) + big round glossy right beagle eye!
            cv.line(cx - 9, cy - 1, cx - 4, cy + 1, E)
            cv.line(cx - 4, cy + 1, cx - 9, cy + 3, E)
            cv.ellipse(cx + 5, cy + 1, 4.6, 4.0, E)
            cv.ellipse(cx + 5, cy + 1, 3.6, 3.0, W)
            cv.ellipse(cx + 5, cy + 1, 2.5, 2.4, E)
            cv.rect(cx + 4, cy - 1, 2, 2, W)
        elif mood == "busy":
            # WeChat 比格多栋 Row 1 Col 4 / Row 4 Col 3: Cool pitch-black pixel sunglasses (`墨镜拽狗`)!
            cv.hline(cx - 11, cx + 11, cy - 1, E)
            for sx_g in (cx - 6, cx + 5):
                cv.rect(sx_g - 3, cy - 1, 7, 5, E)
                cv.hline(sx_g - 2, sx_g, cy, W)
        elif mood == "error":
            cv.line(cx - 9, cy - 1, cx - 3, cy + 1, E)
            cv.line(cx + 9, cy - 1, cx + 3, cy + 1, E)
            cv.vline(cx - 7, cy + 2, cy + 13, T); cv.vline(cx - 6, cy + 2, cy + 13, T)
            cv.vline(cx + 6, cy + 2, cy + 13, T); cv.vline(cx + 7, cy + 2, cy + 13, T)
        else:
            # ROUNDED U-bottom eye sockets + steeper slanted smug V-lids (`\` `/`) + upper-right tucked black pupils (white crescent on left & bottom!)
            for idx_e, ex in enumerate((cx - 5, cx + 5)):
                cv.ellipse(ex, cy + 1, 5.0, 4.1, E)
                cv.ellipse(ex, cy + 1, 4.0, 3.1, W)
                # Black pupil tucked UP-RIGHT under the lid so white sclera wraps both LEFT and BOTTOM!
                cv.ellipse(ex + 2, cy, 2.1, 2.0, E)
                # Tan upper-lid mask + steeper slanted smug black upper eyelid (`\` on left eye, `/` on right eye)
                cv.rect(ex - 5, cy - 4, 10, 3, BR)
                if idx_e == 0:
                    cv.line(ex - 4, cy - 2, ex + 4, cy, E)
                else:
                    cv.line(ex - 4, cy, ex + 4, cy - 2, E)

        # Small black oval nose + Row 3 Col 2 asymmetric sly corner smirk (or Row 3 Col 1 sticking-out red tongue on `happy`)!
        cv.rect(cx - 1, cy + 6, 3, 2, E)
        if mood == "error":
            cv.ellipse(cx, cy + 9, 3.2, 2.0, RED)
        elif mood == "happy":
            cv.line(cx - 5, cy + 8, cx + 3, cy + 8, E)
            cv.rect(cx - 4, cy + 9, 3, 2, RED)
        else:
            cv.line(cx - 6, cy + 7, cx, cy + 9, E)

    elif mid == "bearisbug":
        # Matched 1:1 to @ACHI Official 小熊虫:
        # WIDE horizontally-oval creamy-yellow bear head (rx=16, ry=11.5) + big wide-set corner bear ears +
        # TINY low 6x3 brown 3-point crown nestled LOW between ears (BELOW ear-top height!) + SMOOTH round pear-dumpling body (ZERO spiky side cogs!)
        Y, YD, CRW, CHK, PAW_LN, T, E = (
            hx("#F6DDA8"), hx("#E3C082"), hx("#CE7B49"), hx("#ECA08A"),
            hx("#8F643E"), hx("#38BDF8"), hx("#1D1714"),
        )
        if mood == "sleep":
            # Iconic 秒速躺平: smooth horizontal cream-yellow caterpillar-bear with 3 pairs of tiny legs underneath!
            cx, cy = 30 + dx, 42 + dy
            cv.ellipse(cx - 12, cy - 8, 4.0, 3.6, Y)
            cv.ellipse(cx + 4, cy - 8, 4.0, 3.6, Y)
            cv.ellipse(cx, cy, 20.0, 8.2, Y)
            cv.rect(cx - 6, cy - 10, 5, 2, CRW)
            cv.set(cx - 6, cy - 11, CRW); cv.set(cx - 4, cy - 11, CRW); cv.set(cx - 2, cy - 11, CRW)
            cv.hline(cx - 11, cx - 8, cy - 1, E)
            cv.hline(cx - 3, cx, cy - 1, E)
            cv.rect(cx - 6, cy, 2, 2, E)
            cv.ellipse(cx - 13, cy + 2, 2.3, 1.5, CHK)
            cv.ellipse(cx + 2, cy + 2, 2.3, 1.5, CHK)
            for lx in (cx - 11, cx, cx + 11):
                cv.ellipse(lx, cy + 8, 2.6, 1.8, Y)
            return

        cx, cy = 36 + dx, 35 + dy
        # Big round bear ears set WIDE on upper-left & upper-right corners
        for ex in (cx - 13, cx + 13):
            cv.ellipse(ex, cy - 10, 4.6, 4.6, Y)
            cv.ellipse(ex, cy - 10, 2.1, 2.1, YD)

        # Distinct warm coral-orange 3-point crown nestled between ears (tall enough that all 3 orange points shine inside outline!)
        CRW_B = hx("#E8874E")
        cv.rect(cx - 4, cy - 14, 9, 3, CRW_B)
        cv.poly([(cx - 4, cy - 14), (cx - 3, cy - 16), (cx - 2, cy - 14)], CRW_B)
        cv.poly([(cx - 1, cy - 14), (cx, cy - 17), (cx + 1, cy - 14)], CRW_B)
        cv.poly([(cx + 2, cy - 14), (cx + 3, cy - 16), (cx + 4, cy - 14)], CRW_B)

        # WIDE pillowy creamy-yellow bear head + completely smooth chubby belly (ZERO waist pinch, ZERO cactus spikes!)
        Y_BR = hx("#F9E2A8")
        cv.ellipse(cx, cy - 2, 16.0, 11.2, Y_BR)
        cv.ellipse(cx, cy + 4, 15.6, 9.2, Y_BR)
        cv.ellipse(cx, cy + 10, 15.0, 9.6, Y_BR)
        cv.ellipse(cx - 8, cy + 19, 3.2, 2.4, Y_BR)
        cv.ellipse(cx + 8, cy + 19, 3.2, 2.4, Y_BR)

        # Soft warm-brown (`#8F643E`) 4 tiny curved `u` tardigrade paws resting gently on belly
        wig = (f % 2) if mood in ("normal", "happy", "busy") else 0
        for idx_p, (px, py) in enumerate(((cx - 9, cy + 6), (cx + 7, cy + 6), (cx - 7, cy + 12), (cx + 5, cy + 12))):
            pdy = -wig if (idx_p % 2 == 0) else wig
            cv.set(px, py + pdy, PAW_LN); cv.set(px, py + 1 + pdy, PAW_LN)
            cv.set(px + 2, py + pdy, PAW_LN); cv.set(px + 2, py + 1 + pdy, PAW_LN)
            cv.set(px + 1, py + 2 + pdy, PAW_LN)

        # Soft peach-coral round cheek circles out on the wide bear cheeks
        cv.ellipse(cx - 11, cy, 3.0, 2.1, CHK)
        cv.ellipse(cx + 11, cy, 3.0, 2.1, CHK)

        # Official TOPTOY / ACHI baby-bear face: NO heavy eyebrows, 2 glossy round black eyes + plump oval bear nose right between them!
        if blink:
            cv.hline(cx - 7, cx - 4, cy - 4, E)
            cv.hline(cx + 4, cx + 7, cy - 4, E)
        else:
            cv.ellipse(cx - 5, cy - 4, 1.8, 1.9, E)
            cv.ellipse(cx + 5, cy - 4, 1.8, 1.9, E)

        cv.ellipse(cx, cy - 2, 2.2, 1.6, E)
        if mood == "error":
            cv.hline(cx - 2, cx + 2, cy + 2, E)
            cv.vline(cx - 6, cy - 1, cy + 11, T); cv.vline(cx + 5, cy - 1, cy + 11, T)
        elif mood in ("happy", "busy"):
            cv.ellipse(cx, cy + 2, 2.8, 2.0, hx("#FFFFFF"))
            cv.hline(cx - 2, cx + 2, cy, E)
            cv.hline(cx - 2, cx + 2, cy + 4, E)
        else:
            cv.hline(cx - 2, cx + 2, cy + 1, E)
            cv.set(cx - 3, cy, E); cv.set(cx + 3, cy, E)

    elif mid == "salary_cat":
        W, TAUPE, BLUE, BLUE_HI, BR = (
            hx("#FFFFFF"), hx("#B6A18E"), hx("#3578E5"), hx("#60A5FA"), hx("#593E31"),
        )
        cx, cy = 36 + dx, 34 + dy
        cv.poly([(cx - 14, cy - 9), (cx - 13, cy - 22), (cx - 4, cy - 14)], TAUPE)
        cv.poly([(cx + 14, cy - 9), (cx + 13, cy - 22), (cx + 4, cy - 14)], TAUPE)
        cv.poly([(cx - 14, cy - 10), (cx - 21, cy - 3), (cx - 16, cy - 1), (cx - 22, cy + 5), (cx - 11, cy + 7), (cx - 4, cy - 12)], TAUPE)
        cv.poly([(cx + 14, cy - 10), (cx + 21, cy - 3), (cx + 16, cy - 1), (cx + 22, cy + 5), (cx + 11, cy + 7), (cx + 4, cy - 12)], TAUPE)

        cv.poly([(cx, cy - 14), (cx - 13, cy + 7), (cx + 13, cy + 7)], W)
        cv.ellipse(cx, cy + 13, 11.5, 9.5, W)
        cv.rect(cx - 8, cy + 20, 4, 4, W)
        cv.rect(cx + 4, cy + 20, 4, 4, W)

        if mood == "sleep" or blink:
            cv.hline(cx - 8, cx - 4, cy - 1, BLUE)
            cv.hline(cx + 5, cx + 9, cy - 1, BLUE)
        elif mood == "error":
            R = hx("#EF4444")
            cv.rect(cx - 7, cy - 4, 3, 7, R)
            cv.rect(cx + 5, cy - 4, 3, 7, R)
        else:
            cv.rect(cx - 7, cy - 4, 3, 7, BLUE)
            cv.rect(cx - 7, cy - 4, 3, 2, BLUE_HI)
            cv.rect(cx + 5, cy - 4, 3, 7, BLUE)
            cv.rect(cx + 5, cy - 4, 3, 2, BLUE_HI)
            if mood == "happy":
                cv.set(cx - 6, cy - 3, W)
                cv.set(cx + 6, cy - 3, W)

        draw_w_mouth(cv, cx, cy - 1, BR)
        if mood == "happy":
            cv.rect(cx - 1, cy + 1, 3, 2, hx("#F472B6"))

        if mood == "busy":
            # Viral "捏鼻扇风散味舞"!
            cv.ellipse(cx - 3, cy + 2, 2.8, 2.2, W)
            cv.hline(cx - 5, cx - 1, cy + 2, BR)
            wy = cy + 2 + (f % 2) * 4
            cv.ellipse(cx + 14, wy, 3.0, 2.2, W)
            cv.line(cx + 18, wy - 2, cx + 21, wy - 3, BLUE_HI)
            cv.line(cx + 18, wy + 2, cx + 21, wy + 3, BLUE_HI)

    elif mid == "maltese_dog":
        # Matched 1:1 to WeChat 线条小狗 Green Box (`media_1796977048537_75d19719.jpg` Row 2 Col 4):
        # Compact squat wider-than-tall dumpling puppy + short horizontal-upward corner puppy ears + `•  ω  •` face!
        W, TNG, E = hx("#FFFFFF"), hx("#E15353"), hx("#18181B")
        cx, cy = 36 + dx, 38 + dy
        ear_lift = -(f % 2) if mood in ("happy", "busy") else 0

        # Short compact rounded puppy ears curving up-outward from corners (`edx = 9..13` only!)
        for edx, edy in ((9, -6), (11, -8), (13, -8)):
            cv.ellipse(cx - edx, cy + edy + ear_lift, 2.6, 2.5, W)
            cv.ellipse(cx + edx, cy + edy + ear_lift, 2.6, 2.5, W)

        # Squat wider-than-tall flat-topped head + plump lower cheeks + compact dumpling bottom!
        cv.ellipse(cx, cy - 3, 10.8, 6.0, W)
        cv.ellipse(cx, cy + 2, 14.2, 7.2, W)
        cv.ellipse(cx, cy + 8, 12.6, 5.8, W)
        cv.ellipse(cx - 7, cy + 13, 2.6, 1.8, W)
        cv.ellipse(cx + 7, cy + 13, 2.6, 1.8, W)

        if mood == "sleep" or blink:
            cv.hline(cx - 8, cx - 5, cy, E)
            cv.hline(cx + 5, cx + 8, cy, E)
        else:
            cv.rect(cx - 7, cy - 1, 2, 2, E)
            cv.rect(cx + 6, cy - 1, 2, 2, E)

        # Tiny 2x2 black nose right on top of crisp `ω` puppy smile (`•  ω  •`)!
        cv.rect(cx - 1, cy, 2, 2, E)
        cv.set(cx - 3, cy + 2, E); cv.set(cx - 2, cy + 3, E); cv.set(cx - 1, cy + 3, E)
        cv.set(cx, cy + 2, E)
        cv.set(cx + 1, cy + 3, E); cv.set(cx + 2, cy + 3, E); cv.set(cx + 3, cy + 2, E)
        if mood in ("happy", "busy"):
            cv.rect(cx - 1, cy + 4, 2, 2, TNG)

    elif mid == "labubu":
        FUR, FUR_D, SKIN, EAR_IN, W, RED, E = (
            hx("#785642"), hx("#4D3527"), hx("#FAD7BA"), hx("#F3B6A9"),
            hx("#FFFFFF"), hx("#E14D43"), hx("#1A1311"),
        )
        cx, cy = 36 + dx, 38 + dy
        for ex, tilt in ((cx - 7, -1), (cx + 7, 1)):
            cv.poly([(ex - 4, cy - 13), (ex + tilt, cy - 33), (ex + 4, cy - 13)], FUR)
            cv.poly([(ex - 2, cy - 15), (ex + tilt, cy - 29), (ex + 2, cy - 15)], EAR_IN)

        cv.ellipse(cx, cy, 18.5, 14.5, FUR)
        cv.ellipse(cx, cy + 16, 10.5, 4.8, FUR_D)
        cv.ellipse(cx, cy + 2, 14.8, 10.6, FUR_D)
        cv.ellipse(cx, cy + 2, 13.8, 9.6, SKIN)
        for fx in range(cx - 11, cx + 12, 4):
            cv.poly([(fx, cy - 8), (fx + 2, cy - 5), (fx + 4, cy - 8)], FUR)

        cv.line(cx - 10, cy - 5, cx - 4, cy - 3, E)
        cv.line(cx + 10, cy - 5, cx + 4, cy - 3, E)
        if mood == "sleep" or blink:
            cv.hline(cx - 10, cx - 4, cy, E)
            cv.hline(cx + 4, cx + 10, cy, E)
        else:
            for ex in (cx - 7, cx + 7):
                cv.ellipse(ex, cy, 3.4, 4.0, W)
                cv.ellipse(ex, cy, 2.3, 3.1, hx("#EF4444") if mood == "error" else E)
                cv.rect(ex - 1, cy - 2, 2, 2, W)

        cv.rect(cx - 1, cy + 2, 3, 2, RED)
        cv.line(cx - 11, cy + 5, cx - 5, cy + 8, E)
        cv.hline(cx - 5, cx + 5, cy + 8, E)
        cv.line(cx + 5, cy + 8, cx + 11, cy + 5, E)
        for tx in (cx - 9, cx - 6, cx - 3, cx, cx + 3, cx + 6, cx + 9):
            ty = (cy + 6) if abs(tx - cx) > 5 else (cy + 8)
            cv.rect(tx, ty, 2, 2, W)
            cv.set(tx - 1, ty + 1, E)
        if mood == "happy":
            cv.rect(cx - 1, cy + 10, 3, 2, RED)

    # -----------------------------------------------------------------------
    # 5 Additional Chiikawa Family Core Members (Completing the Official 8!)
    # -----------------------------------------------------------------------
    elif mid == "momonga":
        # Momonga (飞鼠 / 小桃) — Matched 1:1 to Official Nagano Art (`crop1` & `crop2` in `momonga_ref.png`):
        # 1) Soft pastel ice-blue fur patch (`#B3D1ED`) RIGHT BETWEEN THE TWO EYES (`cx, cy - 1`), NOT high on forehead!
        # 2) Upright rounded paddle ears on top (`cx - 9, cx + 9`) with soft blue inner hollow (`#A6C9EA`) & clean thin fold!
        # 3) Clean continuous white mochi head/body with 2 cute upward-curling cheek fur tufts on BOTH sides!
        # 4) Huge fluffy pastel sky-blue tail (`#A6C9EA`) behind right side with clean spiky outer tufts & zero internal noise!
        # 5) Extra-large glossy eyes with curved double-eyelid crease (`双眼皮上眼睑`) + high `ω` mouth!
        W, TAIL, TAIL_D, P, PK_TICK, T, E = (
            hx("#FFFFFF"), hx("#A8CBEB"), hx("#76A3CE"), hx("#FCA5B8"), hx("#E11D48"), hx("#60A5FA"), hx("#231D1E"),
        )
        cx, cy = 33 + dx, 34 + dy
        tail_wag = (f % 2) if mood in ("happy", "busy") else 0

        # 1. Giant fluffy pastel sky-blue squirrel tail curving behind right side (`crop1` clean pastel plume!)
        tx_c = cx + 13 + tail_wag
        cv.ellipse(tx_c, cy + 3, 7.8, 12.5, TAIL)
        cv.ellipse(tx_c - 1, cy - 6, 6.4, 5.8, TAIL)
        for sp_pts in (
            [(tx_c, cy - 11), (tx_c + 4, cy - 14), (tx_c + 4, cy - 8)],
            [(tx_c + 5, cy - 7), (tx_c + 9, cy - 9), (tx_c + 7, cy - 3)],
            [(tx_c + 6, cy), (tx_c + 10, cy - 1), (tx_c + 7, cy + 4)],
            [(tx_c + 6, cy + 6), (tx_c + 10, cy + 8), (tx_c + 5, cy + 11)],
        ):
            cv.poly(sp_pts, TAIL)

        # Clean 1px dark contour separating Momonga's right head/body from the pastel-blue tail behind!
        cv.ellipse(cx + 1, cy, 14.8, 11.8, E)
        cv.ellipse(cx + 1, cy + 9, 12.6, 8.0, E)

        # 2. Upright rounded flying-squirrel paddle ears (`cx - 9, cx + 9`, matching `crop1` & `crop2`!)
        for ex, sgn in ((cx - 9, -1), (cx + 9, 1)):
            cv.ellipse(ex, cy - 13, 3.8, 6.0, W)

        # 3. Pure snow-white 1.4-head-tall Nagano head & body + 2 cute upward-curling cheek fur tufts on BOTH sides!
        cv.ellipse(cx, cy, 14.5, 11.5, W)
        cv.ellipse(cx, cy + 8, 12.6, 7.6, W)
        cv.ellipse(cx, cy + 12, 11.2, 5.8, W)
        cv.ellipse(cx - 6, cy + 17, 2.2, 2.0, W)
        cv.ellipse(cx + 6, cy + 17, 2.2, 2.0, W)
        # Inner pastel-blue ear hollow + thin curved dark-brown inner-ear fold (`crop1` & `crop2`!)
        for ex, sgn in ((cx - 9, -1), (cx + 9, 1)):
            cv.ellipse(ex - sgn * 1, cy - 13, 1.7, 3.4, TAIL)
            cv.vline(ex - sgn * 2, cy - 15, cy - 11, E)
            cv.set(ex - sgn * 1, cy - 16, E)
        # Symmetric 2-tuft fluffy cheek fur (`crop1`: 2 soft upward-swept tufts on each cheek!)
        for sgn in (-1, 1):
            cv.poly([(cx + sgn * 13, cy), (cx + sgn * 17, cy - 2), (cx + sgn * 14, cy + 3)], W)
            cv.poly([(cx + sgn * 13, cy + 3), (cx + sgn * 17, cy + 5), (cx + sgn * 12, cy + 7)], W)
        # Re-assert crisp 1px dark outline ONLY along right cheek tuft tips against blue tail!
        cv.line(cx + 15, cy - 2, cx + 17, cy - 2, E)
        cv.set(cx + 17, cy + 2, E)
        cv.line(cx + 15, cy + 6, cx + 17, cy + 5, E)

        # 4. Signature SOFT ICE-BLUE FUR PATCH RIGHT BETWEEN THE TWO EYES (`cx, cy - 1`, matching `crop1` & `crop2` 1:1!)
        cv.ellipse(cx, cy - 1, 2.3, 2.6, hx("#BFD9F2"))

        # 5. Clean side arms in normal (`crop1`); raised "我装可爱 你来夸我" little paws in happy/busy (`crop2`)!
        if mood in ("happy", "busy"):
            paw_dy = -(f % 2)
            cv.line(cx - 8, cy + 7 + paw_dy, cx - 5, cy + 10 + paw_dy, E)
            cv.line(cx + 8, cy + 7 - paw_dy, cx + 5, cy + 10 - paw_dy, E)
        else:
            cv.line(cx - 10, cy + 9, cx - 8, cy + 12, E)
            cv.line(cx + 10, cy + 9, cx + 8, cy + 12, E)

        # 6. High arched brows + curved double-eyelid crease (`双眼皮上眼睑`) + extra-large glossy dark eyes!
        cv.hline(cx - 8, cx - 6, cy - 7, E)
        cv.hline(cx + 6, cx + 8, cy - 7, E)
        if mood == "sleep" or blink:
            cv.hline(cx - 9, cx - 4, cy + 1, E)
            cv.hline(cx + 4, cx + 9, cy + 1, E)
        else:
            cv.hline(cx - 8, cx - 5, cy - 4, E); cv.set(cx - 9, cy - 3, E)
            cv.hline(cx + 5, cx + 8, cy - 4, E); cv.set(cx + 9, cy - 3, E)
            r_m = 3.3 if mood in ("happy", "error") else 3.1
            for ex in (cx - 6, cx + 6):
                cv.ellipse(ex, cy, r_m, r_m, E)
                cv.rect(ex - 2, cy - 2, 2, 2, W)
                cv.rect(ex + 1, cy + 1, 2, 2, T if mood == "error" else W)
                if mood == "happy":
                    cv.set(ex + 1, cy - 2, W)
            if mood == "error":
                cv.rect(cx - 10, cy + 2, 2, 3, T)
                cv.rect(cx + 9, cy + 2, 2, 3, T)

        cv.ellipse(cx - 10, cy + 4, 2.6, 1.6, P)
        cv.ellipse(cx + 10, cy + 4, 2.6, 1.6, P)
        for bx in (cx - 11, cx - 9, cx + 9, cx + 11):
            cv.set(bx, cy + 4, PK_TICK)

        # 7. Canon compact `ω` mouth right below the blue nose-bridge patch; `▽` open pink mouth on happy/error!
        cv.set(cx - 2, cy + 2, E); cv.set(cx - 1, cy + 3, E); cv.set(cx, cy + 2, E)
        cv.set(cx + 1, cy + 3, E); cv.set(cx + 2, cy + 2, E)
        if mood in ("happy", "error"):
            cv.rect(cx - 1, cy + 4, 3, 2, hx("#F472B6"))
            cv.hline(cx - 1, cx + 1, cy + 6, E)
        else:
            cv.hline(cx - 1, cx, cy + 5, E)

    elif mid == "kurimanju":
        # Kurimanju (栗子馒头): Warm cream dough mochi body (`#F5E2BA`) + DEEP rounded roasted chestnut-brown dome cap (`#7D5438`)
        # covering top third of head + tiny cream side nub ears right at cap seam (`ref_chiikawa_5new_a.png` Row 3 Col 2)!
        CR, CAP, P, PK_TICK, W, E = (
            hx("#F5E2BA"), hx("#7D5438"), hx("#F497A9"), hx("#E11D48"), hx("#FFFFFF"), hx("#231D1E"),
        )
        cx, cy = 36 + dx, 34 + dy
        # Tiny cream round nub ears right below the chestnut glaze seam!
        cv.ellipse(cx - 14, cy - 5, 2.3, 2.3, CR)
        cv.ellipse(cx + 14, cy - 5, 2.3, 2.3, CR)
        cv.ellipse(cx, cy, 15.0, 12.2, CR)
        cv.ellipse(cx, cy + 7, 13.8, 8.0, CR)
        cv.ellipse(cx, cy + 11, 12.2, 6.4, CR)
        cv.ellipse(cx - 6, cy + 17, 2.0, 2.0, CR)
        cv.ellipse(cx + 6, cy + 17, 2.0, 2.0, CR)

        # Deep convex roasted chestnut-brown dome glaze (`cy - 12` down to `cy - 4` in center, curving up slightly at temples!)
        for yy in range(cy - 13, cy - 3):
            for xx in range(cx - 15, cx + 16):
                if ((xx - cx) / 15.0) ** 2 + ((yy - cy) / 12.2) ** 2 <= 1.0:
                    cap_y = (cy - 4) - int(((xx - cx) / 10.5) ** 2 * 2.0)
                    if yy < cap_y:
                        cv.set(xx, yy, CAP)
                    elif yy == cap_y and abs(xx - cx) <= 13:
                        cv.set(xx, yy, E)

        cv.line(cx - 11, cy + 9, cx - 9, cy + 12, E)
        cv.line(cx + 11, cy + 9, cx + 9, cy + 12, E)
        cv.hline(cx - 7, cx - 5, cy - 2, E)
        cv.hline(cx + 5, cx + 7, cy - 2, E)

        if mood == "sleep" or blink:
            cv.hline(cx - 8, cx - 4, cy + 2, E)
            cv.hline(cx + 4, cx + 8, cy + 2, E)
        elif mood in ("happy", "busy"):
            cv.line(cx - 9, cy, cx - 5, cy + 2, E); cv.line(cx - 5, cy + 2, cx - 9, cy + 4, E)
            cv.line(cx + 9, cy, cx + 5, cy + 2, E); cv.line(cx + 5, cy + 2, cx + 9, cy + 4, E)
        else:
            for ex in (cx - 6, cx + 6):
                cv.ellipse(ex, cy + 2, 2.4, 2.5, E)
                cv.rect(ex - 1, cy, 2, 2, W)

        cv.ellipse(cx - 10, cy + 5, 2.8, 1.7, P)
        cv.ellipse(cx + 10, cy + 5, 2.8, 1.7, P)
        for bx in (cx - 11, cx - 9, cx + 9, cx + 11):
            cv.set(bx, cy + 5, PK_TICK)

        if mood in ("happy", "busy"):
            cv.ellipse(cx, cy + 5, 2.4, 1.8, PK_TICK)
            cv.hline(cx - 3, cx + 3, cy + 3, E)
        else:
            cv.set(cx - 2, cy + 3, E); cv.set(cx - 1, cy + 4, E); cv.set(cx, cy + 3, E)
            cv.set(cx + 1, cy + 4, E); cv.set(cx + 2, cy + 3, E)
            cv.hline(cx - 1, cx, cy + 6, E)

    elif mid == "rakko":
        # Rakko (海獭勇者 / 师父): Official light oatmeal-cream sea-otter fur (`#EFE0C4`) + white muzzle +
        # crisp 4-point star/cross forehead scar + cleanly outlined white warrior cape scarf & sword hilt (`ref_chiikawa_5new_a.png` Row 3 Col 5)!
        TAN, MUZ, CAPE, SWD, P, W, E = (
            hx("#EFE0C4"), hx("#FFFFFF"), hx("#F8FAFC"), hx("#475569"),
            hx("#F497A9"), hx("#FFFFFF"), hx("#231D1E"),
        )
        cx, cy = 35 + dx, 34 + dy
        # Diagonal warrior sword pommel peeking behind right shoulder!
        cv.ellipse(cx + 15, cy - 10, 2.8, 2.8, SWD)
        cv.line(cx + 11, cy - 5, cx + 15, cy - 9, SWD, thick=3)
        cv.line(cx + 10, cy - 8, cx + 15, cy - 3, hx("#D97706"), thick=2)

        # Small round sea-otter side ears + 1.4-head-tall head & body
        cv.ellipse(cx - 13, cy - 7, 2.6, 2.6, TAN)
        cv.ellipse(cx + 13, cy - 7, 2.6, 2.6, TAN)
        cv.ellipse(cx, cy, 14.8, 11.8, TAN)
        cv.ellipse(cx, cy + 10, 12.6, 7.2, TAN)
        cv.ellipse(cx - 6, cy + 17, 2.1, 2.0, TAN)
        cv.ellipse(cx + 6, cy + 17, 2.1, 2.0, TAN)

        # Cleanly closed & outlined white warrior cape scarf + fluttering left cape tail!
        cv.poly([(cx - 13, cy + 8), (cx - 18, cy + 13), (cx - 11, cy + 13)], CAPE)
        cv.ellipse(cx, cy + 9, 12.8, 3.4, E)
        cv.ellipse(cx, cy + 9, 11.6, 2.3, CAPE)

        # Signature 4-point cross/star warrior scar on upper-left forehead!
        cv.line(cx - 10, cy - 7, cx - 6, cy - 3, E)
        cv.line(cx - 6, cy - 7, cx - 10, cy - 3, E)
        cv.set(cx - 8, cy - 5, W)
        # Determined hero eyebrows
        cv.line(cx - 8, cy - 2, cx - 4, cy - 1, E)
        cv.line(cx + 8, cy - 2, cx + 4, cy - 1, E)

        if mood == "sleep" or blink:
            cv.hline(cx - 8, cx - 4, cy + 1, E)
            cv.hline(cx + 4, cx + 8, cy + 1, E)
        else:
            r_rk = 2.7 if mood == "happy" else 2.4
            for ex in (cx - 6, cx + 6):
                cv.ellipse(ex, cy + 1, r_rk, r_rk + 0.1, E)
                cv.rect(ex - 1, cy - 1, 2, 2, W)
                if mood == "happy":
                    cv.set(ex + 1, cy + 2, W)

        cv.ellipse(cx, cy + 3, 4.2, 2.8, MUZ)
        cv.rect(cx - 1, cy + 1, 3, 2, E)
        cv.set(cx - 2, cy + 3, E); cv.set(cx - 1, cy + 4, E); cv.set(cx, cy + 3, E)
        cv.set(cx + 1, cy + 4, E); cv.set(cx + 2, cy + 3, E)
        if mood == "happy":
            cv.rect(cx - 1, cy + 5, 3, 2, hx("#FB7185"))
        cv.ellipse(cx - 10, cy + 4, 2.9 if mood == "happy" else 2.5, 1.7 if mood == "happy" else 1.5, P)
        cv.ellipse(cx + 10, cy + 4, 2.9 if mood == "happy" else 2.5, 1.7 if mood == "happy" else 1.5, P)

    elif mid == "shisa":
        # Shisa (狮萨 / 风狮爷): Soft creamy light-yellow body (`#F8E8B8`) + scalloped curly orange-brown side mane (`#D4844A`) +
        # CHUNKY sculpted orange-brown Shisa eyebrows + cheerful open pink lion-dog smile (`ref_shisa.png` Row 2 Col 1)!
        Y, MANE, MANE_D, P, PK_TICK, W, E = (
            hx("#F8E8B8"), hx("#D98245"), hx("#A85B28"), hx("#FCA5B8"),
            hx("#E11D48"), hx("#FFFFFF"), hx("#231D1E"),
        )
        cx, cy = 36 + dx, 34 + dy
        # Scalloped curly orange-brown lion-dog mane framing left & right sides of head!
        for my_off, mrx in ((-8, 4.2), (-3, 4.6), (3, 4.6), (8, 4.0)):
            cv.ellipse(cx - 13, cy + my_off, mrx, 3.4, MANE)
            cv.ellipse(cx + 13, cy + my_off, mrx, 3.4, MANE)
            cv.set(cx - 15, cy + my_off, MANE_D)
            cv.set(cx + 15, cy + my_off, MANE_D)

        # Two upward creamy lion-dog ears on top + smooth 1.4-head-tall creamy light-yellow mochi head & body!
        cv.poly([(cx - 12, cy - 8), (cx - 11, cy - 15), (cx - 5, cy - 11)], Y)
        cv.poly([(cx + 12, cy - 8), (cx + 11, cy - 15), (cx + 5, cy - 11)], Y)
        cv.ellipse(cx, cy, 13.6, 11.6, Y)
        cv.ellipse(cx, cy + 7, 12.8, 7.8, Y)
        cv.ellipse(cx, cy + 11, 11.6, 6.2, Y)
        cv.ellipse(cx - 6, cy + 17, 2.0, 2.0, Y)
        cv.ellipse(cx + 6, cy + 17, 2.0, 2.0, Y)
        cv.line(cx - 10, cy + 9, cx - 8, cy + 12, E)
        cv.line(cx + 10, cy + 9, cx + 8, cy + 12, E)

        # Signature CHUNKY orange-brown V-shaped Shisa eyebrows above eyes!
        sh_bdy = -1 if mood in ("happy", "busy") else 0
        for bx_s, sgn in ((cx - 6, -1), (cx + 6, 1)):
            cv.ellipse(bx_s, cy - 5 + sh_bdy, 3.4, 2.2, E)
            cv.ellipse(bx_s, cy - 5 + sh_bdy, 2.4, 1.3, MANE)
            cv.set(bx_s + sgn * 2, cy - 6 + sh_bdy, MANE)

        if mood == "sleep" or blink:
            cv.hline(cx - 8, cx - 4, cy + 1, E)
            cv.hline(cx + 4, cx + 8, cy + 1, E)
        else:
            for ex in (cx - 6, cx + 6):
                cv.ellipse(ex, cy + 1, 2.5, 2.6, E)
                cv.rect(ex - 1, cy - 1, 2, 2, W)
                if mood in ("happy", "busy"):
                    cv.set(ex + 1, cy + 2, W)

        cv.ellipse(cx - 10, cy + 4, 2.6, 1.6, P)
        cv.ellipse(cx + 10, cy + 4, 2.6, 1.6, P)
        for bx in (cx - 11, cx - 9, cx + 9, cx + 11):
            cv.set(bx, cy + 4, PK_TICK)

        # Enthusiastic polite open Shisa smile (even wider `"郎! 欢迎光临!"` smile on happy/busy)!
        cv.set(cx - 2, cy + 2, E); cv.set(cx - 1, cy + 3, E); cv.set(cx, cy + 2, E)
        cv.set(cx + 1, cy + 3, E); cv.set(cx + 2, cy + 2, E)
        if mood in ("happy", "busy"):
            cv.rect(cx - 2, cy + 4, 5, 3, hx("#F472B6"))
            cv.hline(cx - 2, cx + 2, cy + 7, E)
        elif mood != "sleep":
            cv.rect(cx - 1, cy + 4, 3, 2, hx("#F472B6"))
            cv.hline(cx - 1, cx + 1, cy + 6, E)

    elif mid == "furuhonya":
        # Furuhonya / Kani-chan (古本屋 / 小螃蟹): Soft warm cream-blush 1.4-head-tall mochi body (`#FBEAE7`) +
        # Momonga's contrasting Coral-Pink Dual C-Pincer Crab Headband (`#F07D92`) on top (`ref_chiikawa_5new_b.png` Row 2 Col 5)!
        PK_BODY, CRAB, CRAB_D, P, PK_TICK, W, E = (
            hx("#FBEAE7"), hx("#F07D92"), hx("#D1546C"), hx("#F79BB0"),
            hx("#E11D48"), hx("#FFFFFF"), hx("#231D1E"),
        )
        cx, cy = 36 + dx, 35 + dy
        # Two wide-open V-notched coral-pink Crab Pincer Claws (`(` `)`) on top of head!
        for ex, sgn in ((cx - 8, -1), (cx + 8, 1)):
            cv.ellipse(ex, cy - 15, 4.0, 5.2, CRAB)
            # Carve open V-pincer mouth at upper-inner side of each crab claw & protect from outline fill!
            for ny in range(cy - 21, cy - 15):
                for nx in range(ex - 1, ex + 2):
                    cv.set(nx, ny, TRANSPARENT)
                    cv.protect_holes.add((nx, ny))

        # Smooth warm cream-pink 1.4-head-tall mochi head + short plump belly & 2 nub legs
        cv.ellipse(cx, cy, 14.8, 11.6, PK_BODY)
        cv.ellipse(cx, cy + 7, 13.6, 7.8, PK_BODY)
        cv.ellipse(cx, cy + 11, 12.0, 6.2, PK_BODY)
        cv.ellipse(cx - 6, cy + 17, 2.0, 2.0, PK_BODY)
        cv.ellipse(cx + 6, cy + 17, 2.0, 2.0, PK_BODY)
        # Coral-pink crab headband band curving across top crown + tiny round side ear bumps
        cv.hline(cx - 11, cx + 11, cy - 11, CRAB)
        cv.hline(cx - 10, cx + 10, cy - 10, CRAB_D)
        cv.ellipse(cx - 14, cy - 4, 2.2, 2.2, PK_BODY)
        cv.ellipse(cx + 14, cy - 4, 2.2, 2.2, PK_BODY)

        cv.line(cx - 10, cy + 9, cx - 8, cy + 12, E)
        cv.line(cx + 10, cy + 9, cx + 8, cy + 12, E)
        cv.hline(cx - 7, cx - 5, cy - 4, E)
        cv.hline(cx + 5, cx + 7, cy - 4, E)

        if mood == "sleep" or blink:
            cv.hline(cx - 8, cx - 4, cy + 1, E)
            cv.hline(cx + 4, cx + 8, cy + 1, E)
        else:
            for ex in (cx - 6, cx + 6):
                cv.ellipse(ex, cy + 1, 2.5, 2.6, E)
                cv.rect(ex - 1, cy - 1, 2, 2, W)
                cv.set(ex + 1, cy + 2, W)

        cv.ellipse(cx - 10, cy + 4, 2.8, 1.7, P)
        cv.ellipse(cx + 10, cy + 4, 2.8, 1.7, P)
        for bx in (cx - 11, cx - 9, cx + 9, cx + 11):
            cv.set(bx, cy + 4, PK_TICK)
        cv.set(cx - 2, cy + 2, E); cv.set(cx - 1, cy + 3, E); cv.set(cx, cy + 2, E)
        cv.set(cx + 1, cy + 3, E); cv.set(cx + 2, cy + 2, E)
        if mood == "happy":
            cv.rect(cx - 1, cy + 4, 3, 2, hx("#F472B6"))
            cv.hline(cx - 1, cx + 1, cy + 6, E)

    # -----------------------------------------------------------------------
    # 3 Additional Siamese Lipu Family Members (Completing All 5 "四荤一素"!)
    # -----------------------------------------------------------------------
    elif mid == "xiuzhen":
        # Rabbit Xiuzhen (粉切黑兔子秀珍): Matched 1:1 to `ref_lipu_xiuzhen_tianzhong.png` Row 2 Col 2 & Row 2 Col 6!
        # Solid bubblegum pastel pink upright bunny + HUGE round pitch-black eyes with twin big white sparkle circles & outer eyelashes +
        # outlined `∞`/`ω` puffy bunny-muzzle pouch right below eyes!
        PK, PK_MUZ, W, E = hx("#F2B6C6"), hx("#FCE4EC"), hx("#FFFFFF"), hx("#171315")
        cx, cy = 36 + dx, 36 + dy
        # Two solid pastel-pink upright round-tipped rabbit ears set close together on top-center
        ear_dx = (f % 2) if mood in ("happy", "busy") else 0
        for ex in (cx - 4 - ear_dx, cx + 4 + ear_dx):
            cv.ellipse(ex, cy - 18, 3.2, 8.2, PK)
        if ear_dx == 0:
            cv.vline(cx, cy - 24, cy - 12, E)

        # Round bubblegum-pink head + standing pink bunny shoulders/body
        cv.ellipse(cx, cy, 13.8, 11.4, PK)
        cv.ellipse(cx, cy + 13, 10.6, 7.5, PK)
        cv.ellipse(cx - 6, cy + 19, 2.2, 2.0, PK)
        cv.ellipse(cx + 6, cy + 19, 2.2, 2.0, PK)
        cv.line(cx - 9, cy + 12, cx - 7, cy + 16, E)
        cv.line(cx + 9, cy + 12, cx + 7, cy + 16, E)

        if mood == "sleep" or blink:
            cv.hline(cx - 10, cx - 3, cy, E)
            cv.hline(cx + 3, cx + 10, cy, E)
        else:
            # HUGE round pitch-black eyes + 2 big bright-white sparkle circles + 2 cute outer eyelashes!
            for ex, sgn in ((cx - 6, -1), (cx + 6, 1)):
                cv.ellipse(ex, cy - 1, 4.2, 4.2, E)
                cv.rect(ex - 2, cy - 3, 2, 2, W)
                cv.rect(ex + 1, cy + 1, 2, 2, W)
                # Outer corner eyelashes (`ref_lipu_xiuzhen_tianzhong.png` Row 2 Col 2!)
                cv.set(ex + sgn * 5, cy - 3, E)
                cv.set(ex + sgn * 5, cy - 1, E)

        # Outlined puffy double-cheek bunny muzzle pouch (`∞`) + oval black nose right under eyes!
        cv.ellipse(cx - 3, cy + 5, 3.5, 2.8, E)
        cv.ellipse(cx + 3, cy + 5, 3.5, 2.8, E)
        cv.ellipse(cx - 3, cy + 5, 2.4, 1.8, PK_MUZ)
        cv.ellipse(cx + 3, cy + 5, 2.4, 1.8, PK_MUZ)
        cv.rect(cx - 1, cy + 2, 3, 2, E)
        if mood == "happy":
            cv.rect(cx - 1, cy + 7, 3, 2, hx("#E11D48"))

    elif mid == "tianzhong":
        # Carrot Zhang Tianzhong (厌世社畜胡萝卜张田中独立主角版): Matched 1:1 to `ref_tianzhong.png` Row 1 Col 3, Row 2 Col 5, Row 3 Col 1/5!
        # Flat-topped inverted-trapezoid orange carrot + 3-lobe green leafy crown + stick-figure black limbs + exhausted eye-bag deadpan face!
        ORG, ORG_LN, GRN, GRN_D, T, W, E = (
            hx("#EE7B30"), hx("#B85318"), hx("#76B833"), hx("#4D821B"),
            hx("#38BDF8"), hx("#FFFFFF"), hx("#181512"),
        )
        if mood == "sleep":
            # Viral `ref_tianzhong.png` Row 2 Col 5: Carrot lying flat on ground with translucent white GHOST SOUL floating out above!
            cx, cy = 32 + dx, 45 + dy
            cv.poly([(cx - 15, cy - 5), (cx - 15, cy + 5), (cx + 12, cy + 3), (cx + 17, cy), (cx + 12, cy - 3)], ORG)
            cv.ellipse(cx - 17, cy - 2, 3.0, 2.5, GRN)
            cv.ellipse(cx - 17, cy + 2, 3.0, 2.5, GRN)
            cv.vline(cx - 8, cy - 3, cy - 1, E); cv.vline(cx - 8, cy + 1, cy + 3, E)
            # Translucent pale-mint ghost carrot soul rising out above (`灵魂出窍`)!
            sy = cy - 17 - (f % 2) * 2
            GHOST = hx("#E2E8F0")
            cv.ellipse(cx, sy, 6.5, 5.5, GHOST)
            cv.poly([(cx - 5, sy + 3), (cx + 5, sy + 3), (cx + 2, sy + 10), (cx - 2, sy + 10)], GHOST)
            cv.hline(cx - 4, cx - 2, sy, E); cv.hline(cx + 2, cx + 4, sy, E)
            return

        cx, cy = 36 + dx, 34 + dy
        # 3-lobe messy green carrot leaf crown across flat head top
        for lx, ly, lr in ((cx - 6, cy - 15, 3.8), (cx, cy - 17, 4.4), (cx + 6, cy - 15, 3.8)):
            cv.ellipse(lx, ly, lr, 3.6, GRN)
        cv.vline(cx - 3, cy - 16, cy - 13, GRN_D); cv.vline(cx + 3, cy - 16, cy - 13, GRN_D)
        cv.hline(cx - 11, cx + 11, cy - 12, E)

        # Flat-topped tapered orange carrot body (`cy - 11` down to `cy + 16`)
        cv.poly([
            (cx - 12, cy - 11), (cx + 12, cy - 11),
            (cx + 10, cy + 4), (cx + 5, cy + 14), (cx, cy + 17),
            (cx - 5, cy + 14), (cx - 10, cy + 4),
        ], ORG)
        # True thin 2px stick-figure black arms & legs rendered post-outline so they stay crisp thin stick limbs!
        arm_w = (f % 2) if mood in ("happy", "busy") else 0
        stick_pts: list[tuple[int, int]] = []
        for step_s in range(8):
            stick_pts.append((cx - 12 - step_s // 2, cy + 1 + step_s - arm_w * 2))
            stick_pts.append((cx - 11 - step_s // 2, cy + 1 + step_s - arm_w * 2))
            stick_pts.append((cx + 12 + step_s // 2, cy + 1 + step_s + arm_w * 2))
            stick_pts.append((cx + 11 + step_s // 2, cy + 1 + step_s + arm_w * 2))
        for ly_s in range(cy + 16, cy + 24):
            stick_pts.extend([(cx - 4, ly_s), (cx - 3, ly_s), (cx + 3, ly_s), (cx + 4, ly_s)])
        cv.post_sprouts.append((stick_pts, E))

        # Forehead & root horizontal carrot creases
        cv.hline(cx - 5, cx + 4, cy - 9, ORG_LN)
        cv.hline(cx - 4, cx + 3, cy + 11, ORG_LN)

        # Exhausted corporate deadpan face: half-lidded white deadpan eyes (`半耷拉眼皮死鱼眼`) + dark under-eye bags!
        cv.line(cx - 8, cy - 6, cx - 3, cy - 5, E)
        cv.line(cx + 8, cy - 6, cx + 3, cy - 5, E)
        if mood == "error":
            cv.hline(cx - 8, cx - 3, cy - 3, E); cv.hline(cx + 3, cx + 8, cy - 3, E)
            cv.vline(cx - 6, cy - 2, cy + 11, T); cv.vline(cx - 5, cy - 2, cy + 11, T)
            cv.vline(cx + 5, cy - 2, cy + 11, T); cv.vline(cx + 6, cy - 2, cy + 11, T)
            cv.ellipse(cx, cy + 5, 3.8, 2.8, E)
            cv.ellipse(cx, cy + 5, 2.5, 1.6, hx("#E06D53"))
        else:
            for ex in (cx - 5, cx + 5):
                # Half-lidded white deadpan eye + black pupil dot + heavy dark eye-bag underneath!
                cv.rect(ex - 3, cy - 3, 6, 3, W)
                cv.hline(ex - 3, ex + 2, cy - 4, E)
                cv.rect(ex - 1, cy - 2, 2, 2, E)
                cv.hline(ex - 2, ex + 2, cy + 1, ORG_LN)
            if mood in ("happy", "busy"):
                # Iconic dead-inside corporate fake toothy smile (`眼神毫无波澜的打工人营业假笑`)!
                cv.rect(cx - 4, cy + 4, 9, 3, W)
                cv.hline(cx - 4, cx + 4, cy + 3, E)
                cv.hline(cx - 4, cx + 4, cy + 7, E)
                cv.vline(cx, cy + 4, cy + 6, E)
            else:
                cv.line(cx - 4, cy + 5, cx + 4, cy + 4, E)

    elif mid == "xiaohe":
        # Pelican Xiaohe (快乐笨蛋大嘴鹈鹕小河): Matched 1:1 to `ref_lipu_xiaohe.png` Row 1 Col 4, Row 2 Col 2, Row 2 Col 6!
        # Pure white profile pelican head/neck/plump bird body + HUGE golden-yellow pelican beak & deep throat pouch facing left!
        W, BEAK, BEAK_D, HRT, E = (
            hx("#FFFFFF"), hx("#F5C76B"), hx("#D99B38"), hx("#F472B6"), hx("#181512"),
        )
        cx, cy = 38 + dx, 34 + dy
        # Pure white plump pelican body + upturned tail + S-neck + round small bird head on right
        cv.ellipse(cx + 3, cy + 12, 10.5, 7.2, W)
        cv.poly([(cx + 11, cy + 9), (cx + 16, cy + 6), (cx + 14, cy + 14)], W)
        cv.rect(cx + 1, cy - 5, 8, 15, W)
        cv.ellipse(cx + 4, cy - 7, 6.8, 6.2, W)
        # Cute wing curve inside white bird body + 2 golden webbed pelican feet!
        cv.line(cx + 1, cy + 11, cx + 8, cy + 14, E)
        cv.line(cx + 8, cy + 14, cx + 5, cy + 16, E)
        cv.ellipse(cx + 1, cy + 20, 2.8, 1.8, BEAK_D)
        cv.ellipse(cx + 7, cy + 20, 2.8, 1.8, BEAK_D)

        if mood in ("happy", "busy"):
            # Iconic `ref_lipu_xiaohe.png` Row 2 Col 6: GIANT PELICAN JAWS WIDE OPEN swallowing a big pink heart!
            cv.poly([(cx + 1, cy - 10), (cx - 17, cy - 16), (cx - 16, cy - 12), (cx + 1, cy - 7)], BEAK)
            cv.poly([(cx + 1, cy - 5), (cx - 16, cy - 1), (cx - 9, cy + 8), (cx + 2, cy + 3)], BEAK)
            cv.line(cx + 1, cy - 7, cx - 15, cy - 12, E)
            draw_pixel_heart_64(cv, cx - 9, cy - 7, HRT, hx("#FCE7F3"))
        else:
            # Giant closed golden-yellow pelican beak with smooth rounded bill tip + deep throat pouch extending far left!
            cv.poly([
                (cx, cy - 10), (cx - 18, cy - 8), (cx - 21, cy - 6),
                (cx - 14, cy + 3), (cx - 4, cy + 5), (cx + 2, cy - 2),
            ], BEAK)
            cv.ellipse(cx - 19, cy - 6, 2.6, 2.0, BEAK)
            cv.ellipse(cx - 9, cy + 1, 6.5, 4.0, BEAK)
            cv.hline(cx - 14, cx - 4, cy + 4, BEAK_D)
            # Crisp dark beak mouth-split line across the long pelican bill!
            cv.line(cx - 20, cy - 6, cx, cy - 5, E)

        # Dumb-happy pure black oval eye (or closed sleeping arc) on white bird head right behind beak!
        if mood == "sleep" or blink:
            cv.hline(cx + 3, cy - 8, cx + 7, E)
        else:
            cv.ellipse(cx + 5, cy - 8, 1.8, 2.2, E)
            cv.set(cx + 4, cy - 9, W)


def draw_golden_buddy_64(cv: HiPixCanvas, cx: int, cy: int, sleeping: bool = False):
    """Golden Retriever puppy friend (小金毛: matched to WeChat green-box / clothesline Golden with short corner ears & red collar)!"""
    G, RED, TNG, E = hx("#DDB882"), hx("#EF4444"), hx("#E15353"), hx("#18181B")
    if sleeping:
        cv.ellipse(cx - 11, cy + 1, 3.2, 5.2, G)
        cv.ellipse(cx + 11, cy + 1, 3.2, 5.2, G)
    else:
        for edx, edy in ((8, -5), (10, -7), (12, -8)):
            cv.ellipse(cx - edx, cy + edy, 2.3, 2.2, G)
            cv.ellipse(cx + edx, cy + edy, 2.3, 2.2, G)
    cv.ellipse(cx, cy - 2, 9.2, 5.4, G)
    cv.ellipse(cx, cy + 2, 11.6, 6.4, G)
    cv.ellipse(cx, cy + 9, 9.6, 5.8, G)
    cv.hline(cx - 9, cx + 9, cy + 7, RED)
    if sleeping:
        cv.hline(cx - 6, cx - 3, cy, E)
        cv.hline(cx + 3, cx + 6, cy, E)
    else:
        cv.rect(cx - 6, cy - 1, 2, 2, E)
        cv.rect(cx + 5, cy - 1, 2, 2, E)
    cv.rect(cx - 1, cy, 2, 2, E)
    cv.hline(cx - 2, cx + 2, cy + 2, E)
    if not sleeping:
        cv.rect(cx - 1, cy + 3, 2, 2, TNG)


def draw_carrot_tianzhong_64(cv: HiPixCanvas, cx: int, cy: int):
    """Depressed dark-eye-bag Carrot 'Zhang Tianzhong' (厌世胡萝卜张田中) for Lipu's wait & sleep states!"""
    ORG, ORGD, GRN, W, E = hx("#F28526"), hx("#C25E14"), hx("#22C55E"), hx("#FFFFFF"), hx("#18181B")
    # Droopy green leaves on top
    cv.line(cx, cy - 12, cx - 4, cy - 16, GRN, thick=2)
    cv.line(cx, cy - 12, cx + 4, cy - 15, GRN, thick=2)
    # Tapered carrot body
    cv.poly([(cx - 7, cy - 9), (cx + 7, cy - 9), (cx + 4, cy + 10), (cx, cy + 14), (cx - 4, cy + 10)], ORG)
    # Tired dark-circle deadpan eyes & frown
    for ex in (cx - 3, cx + 3):
        cv.rect(ex - 1, cy - 3, 3, 3, W)
        cv.set(ex, cy - 2, E)
        cv.hline(ex - 1, ex + 1, cy - 4, E)
        cv.hline(ex - 1, ex + 1, cy, ORGD)
    cv.hline(cx - 2, cx + 2, cy + 4, E)


# ---------------------------------------------------------------------------
# Master 64x64 Frame Synthesizer for All 17 Cursor Roles × 4 Frames
# ---------------------------------------------------------------------------

def render_trendy_64(mid: str, sid: str, f: int) -> Image.Image:
    cv = HiPixCanvas(64, 64)
    bob = [0, 0, 2, 0][f % 4]
    alt = f % 2
    m_hex, h_hex, d_hex, s_hex, outline_c = TRENDY_THEME_META[mid]
    main_c, hi_c, dark_c, spark_c = hx(m_hex), hx(h_hex), hx(d_hex), hx(s_hex)

    def draw_top_left_dart(pulse: bool = False):
        if mid in ("chiikawa", "hachiware"):
            draw_open_sasumata_64(cv, main_c, hi_c, pulse=pulse)
        elif mid in ("lipu", "xiuzhen"):
            draw_carrot_dart_64(cv, pulse=pulse)
        else:
            draw_mini_pointer_64(cv, main_c, hi_c, pulse=pulse)

    if sid == "default":
        draw_top_left_dart(pulse=(f == 1))
        draw_character_64(cv, mid, dx=0, dy=bob, mood="normal", f=f)

    elif sid == "click":
        p_dy = [3, 1, -2, 0][f]
        draw_top_left_dart(pulse=(f < 2))
        draw_click_sparks_64(cv, f, spark_c, hi_c)
        draw_character_64(cv, mid, dx=0, dy=p_dy, mood="happy", f=f)

    elif sid == "pointer":
        tap = 1 if f == 1 else 0
        draw_bespoke_pointer_64(cv, mid, tap=tap, f=f)
        # Companion character at bottom-right keeps iconic recognizable face
        sub_cv = HiPixCanvas(64, 64)
        draw_character_64(sub_cv, mid, dx=-4, dy=-1 + tap, mood="normal", f=f % 3)
        mini = sub_cv.img.resize((40, 40), Image.Resampling.NEAREST)
        cv.img.alpha_composite(mini, (23, 22))

    elif sid == "help":
        draw_top_left_dart(pulse=False)
        draw_character_64(cv, mid, dx=-2, dy=2, mood="normal", f=f)
        # Crisp pixel `?` at top-right
        qx, qy = 48, 6 + alt * 2
        cv.hline(qx + 1, qx + 5, qy, spark_c)
        cv.vline(qx + 6, qy + 1, qy + 4, spark_c)
        cv.hline(qx + 3, qx + 5, qy + 5, spark_c)
        cv.vline(qx + 3, qy + 6, qy + 8, spark_c)
        cv.rect(qx + 3, qy + 11, 2, 2, spark_c)

    elif sid == "text":
        # Pixel I-Beam centered at hotspot (18, 32) + character companion on right
        cv.hline(12, 24, 14, main_c); cv.hline(12, 24, 15, main_c)
        cv.hline(12, 24, 49, main_c); cv.hline(12, 24, 50, main_c)
        cv.vline(18, 14, 50, hi_c); cv.vline(19, 14, 50, main_c)
        sub_cv = HiPixCanvas(64, 64)
        draw_character_64(sub_cv, mid, dx=-4, dy=-1, mood="normal", f=f)
        mini = sub_cv.img.resize((38, 38), Image.Resampling.NEAREST)
        cv.img.alpha_composite(mini, (24, 14 + bob))

    elif sid == "progress":
        draw_top_left_dart(pulse=False)
        draw_character_64(cv, mid, dx=-2, dy=3, mood="normal", f=f)
        cx_s, cy_s = 49, 14
        cols = [spark_c, main_c, hi_c, dark_c]
        for i in range(4):
            ang = (i + f) * (math.pi / 2)
            px = int(round(cx_s + math.cos(ang) * 6))
            py = int(round(cy_s + math.sin(ang) * 6))
            cv.rect(px - 1, py - 1, 3, 3, cols[i % 4])

    elif sid == "wait":
        if mid == "chiikawa":
            w_dx = [-2, 0, 2, 0][f]
            draw_character_64(cv, mid, dx=-2 + w_dx, dy=0, mood="happy" if f == 2 else "normal", f=f)
            # Waving pink Sasumata on left + green grass weeds!
            sx = 10 + alt * 2
            cv.vline(sx, 20, 46, main_c); cv.vline(sx + 1, 20, 46, main_c)
            cv.line(sx, 21, sx - 4, 15, main_c, thick=2)
            cv.line(sx, 21, sx + 4, 15, main_c, thick=2)
            cv.vline(52, 42 - alt * 2, 50, hx("#22C55E"))
            cv.vline(55, 40 + alt * 2, 50, hx("#4ADE80"))
        elif mid == "hachiware":
            draw_character_64(cv, mid, dx=-5, dy=alt * 2, mood="happy", f=f)
            ny = 14 - alt * 3
            cv.ellipse(49, ny + 8, 2.5, 2.0, main_c)
            cv.vline(51, ny, ny + 8, main_c)
            cv.hline(51, 56, ny, hi_c)
        elif mid == "usagi":
            u_dx, u_dy = [-3, 2, 3, -2][f], [-3, 0, -2, 1][f]
            draw_character_64(cv, mid, dx=-4 + u_dx, dy=u_dy, mood="happy", f=f)
            for sx, sy in ((10, 18 + alt * 6), (52, 16 + (1 - alt) * 6)):
                cv.rect(sx, sy, 3, 3, spark_c)
        elif mid == "lulu_capy":
            draw_character_64(cv, mid, dx=-4, dy=alt * 2, mood="happy", f=f)
            cv.hline(14, 50, 50, hx("#38BDF8")); cv.hline(16, 48, 52, hx("#7DD3FC"))
            cv.ellipse(14, 34 - alt * 4, 2.2, 2.2, hx("#BAE6FD"))
        elif mid in ("loopy", "butterbear"):
            s_dx = [-2, 0, 2, 0][f]
            draw_character_64(cv, mid, dx=-5 + s_dx, dy=0, mood="happy", f=f)
            draw_pixel_heart_64(cv, 50, 16 - alt * 3, hx("#EF4444") if mid == "butterbear" else main_c, hi_c)
        elif mid == "lipu":
            shk = [-2, 2, -2, 2][f]
            sub_cv = HiPixCanvas(64, 64)
            draw_character_64(sub_cv, "lipu", dx=-4, dy=0, mood="busy", f=f)
            cat_m = sub_cv.img.resize((44, 44), Image.Resampling.NEAREST)
            cv.img.alpha_composite(cat_m, (4 + shk, 12))
            draw_carrot_tianzhong_64(cv, 49, 34 - alt * 3)
        elif mid == "maltese_dog":
            # Dual-Puppy Snuggle: White Maltese + Golden Retriever bouncing together with a floating red heart!
            sub_cv = HiPixCanvas(64, 64)
            draw_character_64(sub_cv, "maltese_dog", dx=-4, dy=0, mood="happy", f=f)
            m_pup = sub_cv.img.resize((40, 40), Image.Resampling.NEAREST)
            cv.img.alpha_composite(m_pup, (3, 18 + alt * 2))
            draw_golden_buddy_64(cv, 45, 35 + (1 - alt) * 2, sleeping=False)
            draw_pixel_heart_64(cv, 32, 13 - alt * 2, hx("#F43F5E"), hx("#FDA4AF"))
        elif mid == "rakko":
            # Rakko secretly enjoying a pink strawberry parfait sundae with floating hearts & blissful sparkling eyes!
            draw_character_64(cv, "rakko", dx=-6, dy=alt, mood="happy", f=f)
            cv.poly([(46, 36), (56, 36), (53, 50), (49, 50)], hx("#FCE7F3"))
            cv.ellipse(51, 34, 4.0, 3.0, hx("#FFFFFF"))
            cv.ellipse(51, 31, 2.2, 2.2, hx("#EF4444"))
            draw_pixel_heart_64(cv, 50, 16 - alt * 2, hx("#FB7185"), hx("#FCE7F3"))
        elif mid == "kurimanju":
            # Kurimanju holding a frothy golden beer mug and letting out his iconic `"哈啊~!"` bliss sigh!
            draw_character_64(cv, "kurimanju", dx=-6, dy=alt, mood="busy", f=f)
            cv.ellipse(51, 33, 3.6, 2.4, hx("#FFFFFF"))
            cv.rect(47, 35, 8, 11, hx("#F59E0B"))
            cv.vline(49, 36, 44, hx("#FDE047"))
        elif mid == "momonga":
            # Momonga fluttering paws demanding praise ("夸我!") with floating pink sparkles!
            m_dx = [-1, 1, -1, 1][f]
            draw_character_64(cv, "momonga", dx=-3 + m_dx, dy=alt, mood="happy", f=f)
            for sx, sy in ((11, 16 - alt * 2), (53, 14 + alt * 2)):
                cv.rect(sx, sy, 2, 2, hx("#F472B6"))
        elif mid == "xiaohe":
            # Pelican Xiaohe chomping giant jaws open & shut swallowing worries!
            draw_character_64(cv, "xiaohe", dx=-3, dy=alt * 2, mood="happy" if alt == 0 else "normal", f=f)
        else:
            b_dx = [-2, 0, 2, 0][f]
            draw_character_64(cv, mid, dx=-4 + b_dx, dy=alt * 2, mood="busy", f=f)
            for i in range(4):
                ang = (i + f) * (math.pi / 2)
                cv.rect(int(32 + math.cos(ang) * 23), int(32 + math.sin(ang) * 23), 3, 3, spark_c if i % 2 == 0 else main_c)

    elif sid == "crosshair":
        for yy in range(29, 36):
            for xx in range(29, 36):
                cv.protect_holes.add((xx, yy))
        arm = 8 - alt * 2
        cv.rect(31, arm, 2, 17, main_c)
        cv.rect(31, 39, 2, 25 - arm, main_c)
        cv.rect(arm, 31, 17, 2, main_c)
        cv.rect(39, 31, 25 - arm, 2, main_c)
        sub_cv = HiPixCanvas(64, 64)
        draw_character_64(sub_cv, mid, dx=-4, dy=-1, mood="normal", f=f)
        mini = sub_cv.img.resize((28, 28), Image.Resampling.NEAREST)
        cv.img.alpha_composite(mini, (34, 34))

    elif sid == "grab":
        if mid == "xiaohe":
            draw_pelican_foot_open_64(cv, dy=alt * 2)
        elif mid == "tianzhong":
            draw_glove_open_64(cv, dy=alt * 2)
        else:
            paw_fur = hx("#FFFFFF") if mid in ("chiikawa", "hachiware", "momonga", "salary_cat", "maltese_dog", "duodong") else hi_c
            draw_paw_open_64(cv, paw_fur, main_c, dark_c, dy=alt * 2)
        sub_cv = HiPixCanvas(64, 64)
        draw_character_64(sub_cv, mid, dx=-4, dy=-1, mood="normal", f=f)
        mini = sub_cv.img.resize((36, 36), Image.Resampling.NEAREST)
        cv.img.alpha_composite(mini, (26, 25))

    elif sid == "grabbing":
        tug = [0, 1, 0, -1][f]
        if mid == "xiaohe":
            draw_pelican_foot_closed_64(cv, dx=tug)
        elif mid == "tianzhong":
            draw_glove_closed_64(cv, dx=tug)
        else:
            paw_fur = hx("#FFFFFF") if mid in ("chiikawa", "hachiware", "momonga", "salary_cat", "maltese_dog", "duodong") else hi_c
            draw_paw_closed_64(cv, paw_fur, main_c, dark_c, dx=tug)
        sub_cv = HiPixCanvas(64, 64)
        draw_character_64(sub_cv, mid, dx=-4, dy=-1, mood="normal", f=f % 3)
        mini = sub_cv.img.resize((36, 36), Image.Resampling.NEAREST)
        cv.img.alpha_composite(mini, (26 + tug * 2, 25))

    elif sid in ("move", "ew_resize", "ns_resize", "nwse_resize", "nesw_resize"):
        d = [0, 2, 3, 2][f]
        sub_cv = HiPixCanvas(64, 64)
        draw_character_64(sub_cv, mid, dx=-4, dy=-1, mood="normal", f=f)
        mini = sub_cv.img.resize((36, 36), Image.Resampling.NEAREST)
        cv.img.alpha_composite(mini, (14, 14))

        if sid == "move":
            draw_arrow_head_64(cv, 32, 4 + alt, "up", main_c)
            draw_arrow_head_64(cv, 32, 59 - alt, "down", main_c)
            draw_arrow_head_64(cv, 4 + alt, 32, "left", main_c)
            draw_arrow_head_64(cv, 59 - alt, 32, "right", main_c)
        elif sid == "ew_resize":
            draw_arrow_head_64(cv, 5 - d // 2, 32, "left", main_c)
            draw_arrow_head_64(cv, 58 + d // 2, 32, "right", main_c)
            cv.rect(9, 31, 6, 2, hi_c); cv.rect(49, 31, 6, 2, hi_c)
        elif sid == "ns_resize":
            draw_arrow_head_64(cv, 32, 5 - d // 2, "up", main_c)
            draw_arrow_head_64(cv, 32, 58 + d // 2, "down", main_c)
            cv.rect(31, 9, 2, 6, hi_c); cv.rect(31, 49, 2, 6, hi_c)
        elif sid == "nwse_resize":
            cv.hline(6 - alt, 15 - alt, 6 - alt, main_c); cv.vline(6 - alt, 6 - alt, 15 - alt, main_c)
            cv.line(7 - alt, 7 - alt, 16, 16, main_c, thick=2)
            cv.hline(48 + alt, 57 + alt, 57 + alt, main_c); cv.vline(57 + alt, 48 + alt, 57 + alt, main_c)
            cv.line(47, 47, 56 + alt, 56 + alt, main_c, thick=2)
        elif sid == "nesw_resize":
            cv.hline(48 + alt, 57 + alt, 6 - alt, main_c); cv.vline(57 + alt, 6 - alt, 15 - alt, main_c)
            cv.line(56 + alt, 7 - alt, 47, 16, main_c, thick=2)
            cv.hline(6 - alt, 15 - alt, 57 + alt, main_c); cv.vline(6 - alt, 48 + alt, 57 + alt, main_c)
            cv.line(16, 47, 7 - alt, 56 + alt, main_c, thick=2)

    elif sid == "not_allowed":
        shk = [-2, 2, -2, 0][f]
        draw_character_64(cv, mid, dx=-8 + shk, dy=-4, mood="error", f=f)
        draw_forbidden_64(cv, 48, 48, flash=(alt == 1))

    elif sid == "sleep":
        if mid == "usagi":
            draw_character_64(cv, "usagi", dx=-8, dy=2, mood="sleep", f=f)
            # Big white triangle riceball with black nori (海苔饭团)!
            cv.poly([(43, 54), (51, 39), (59, 54)], hx("#FFFFFF"))
            cv.rect(48, 49, 6, 5, INK)
            draw_zzz_64(cv, f, hi_c, main_c)
        elif mid == "maltese_dog":
            sub_cv = HiPixCanvas(64, 64)
            draw_character_64(sub_cv, "maltese_dog", dx=-4, dy=0, mood="sleep", f=f)
            m_pup = sub_cv.img.resize((38, 38), Image.Resampling.NEAREST)
            cv.img.alpha_composite(m_pup, (3, 21))
            draw_golden_buddy_64(cv, 44, 38, sleeping=True)
            draw_zzz_64(cv, f, hx("#FFFFFF"), hx("#F59E0B"))
        elif mid == "lipu":
            sub_cv = HiPixCanvas(64, 64)
            draw_character_64(sub_cv, "lipu", dx=-4, dy=0, mood="sleep", f=f)
            cat_m = sub_cv.img.resize((42, 42), Image.Resampling.NEAREST)
            cv.img.alpha_composite(cat_m, (4, 16))
            draw_carrot_tianzhong_64(cv, 48, 39)
            draw_zzz_64(cv, f, hi_c, main_c)
        else:
            draw_character_64(cv, mid, dx=-6, dy=2, mood="sleep", f=f)
            draw_zzz_64(cv, f, main_c, spark_c)

    return cv.finalize(outline_ink=outline_c)
