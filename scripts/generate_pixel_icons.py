#!/usr/bin/env python3
"""
Handcrafted Pure 32x32 Pixel-Art App Icon Generator for PixCape.
100% Nearest-Neighbor crisp pixel grid (ZERO blurry 3D shading), consistent with PixCape's 32x32 pixel cursors.
Generates 3 candidates (A: Pixel Cape Pointer, B: Retro Mechanical Keycap, C: Pixel Artboard & Hotspot)
and exports the selected candidate into macOS .icns, Windows .ico, and cross-platform .png icons.
"""

from __future__ import annotations
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
ICONS_DIR = ROOT_DIR / "src-tauri" / "icons"
ART_DIR = Path("/Users/xixi.cheng/.gemini/antigravity/brain/5a8f1d40-04d4-48e1-aabd-7854ff22c09f")


def hx(s: str, a: int = 255) -> tuple[int, int, int, int]:
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


def in_pixel_squircle(x: int, y: int) -> str:
    """
    Defines a crisp 30x30 stepped pixel-art squircle on a 32x32 grid (x,y in 1..30):
    Returns 'out', 'border', 'rim', or 'fill'.
    """
    if x < 1 or x > 30 or y < 1 or y > 30:
        return "out"
    # Corner cut profile for authentic stepped pixel squircle:
    # row 1,30: x in 6..25
    # row 2,29: x in 4..27
    # row 3,28: x in 3..28
    # row 4..5, 26..27: x in 2..29
    # row 6..25: x in 1..30
    def span_for_row(r: int) -> tuple[int, int]:
        d = min(r - 1, 30 - r)
        if d == 0:
            return (6, 25)
        if d == 1:
            return (4, 27)
        if d == 2:
            return (3, 28)
        if d in (3, 4):
            return (2, 29)
        return (1, 30)

    x0, x1 = span_for_row(y)
    if x < x0 or x > x1:
        return "out"
    # Check 4-neighbors to classify 1px outer border vs 1px inner rim
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if ny < 1 or ny > 30:
            return "border"
        nx0, nx1 = span_for_row(ny)
        if nx < nx0 or nx > nx1:
            return "border"
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        for nnx, nny in ((nx - 1, ny), (nx + 1, ny), (nx, ny - 1), (nx, ny + 1)):
            if nny < 1 or nny > 30:
                return "rim"
            nnx0, nnx1 = span_for_row(nny)
            if nnx < nnx0 or nnx > nnx1:
                return "rim"
    return "fill"


# Classic crisp 15x19 pixel cursor arrow polygon & shading on 32x32 grid
ARROW_ROWS = [
    # (y, x_start, x_end) of arrow interior (1px ink outline drawn automatically around it)
    (6, 7, 7),
    (7, 7, 8),
    (8, 7, 9),
    (9, 7, 10),
    (10, 7, 11),
    (11, 7, 12),
    (12, 7, 13),
    (13, 7, 14),
    (14, 7, 15),
    (15, 7, 16),
    (16, 7, 17),
    (17, 7, 13),
    (18, 7, 10),
    (19, 7, 9),
    (20, 7, 8),
]


def draw_candidate_a() -> Image.Image:
    """Candidate A: Pixel Cape Pointer on Deep Midnight-Indigo Cartridge."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = im.load()

    # 1. Stepped pixel squircle cartridge background
    for y in range(32):
        for x in range(32):
            zone = in_pixel_squircle(x, y)
            if zone == "border":
                px[x, y] = hx("#0B0E17")
            elif zone == "rim":
                px[x, y] = hx("#2E3B5E") if y < 16 else hx("#1A2238")
            elif zone == "fill":
                # Subtle stepped pixel horizon + dithering band
                if y < 18:
                    px[x, y] = hx("#161D31")
                elif y == 18 and (x + y) % 2 == 0:
                    px[x, y] = hx("#161D31")
                elif y < 24:
                    px[x, y] = hx("#1C253E")
                else:
                    px[x, y] = hx("#212C4A")

    # 2. Fluttering 4-color stepped pixel cape streaming behind the arrow (lower-right)
    cape_pixels: dict[tuple[int, int], str] = {}
    # Band 1: Crimson-Coral top wave (#F43F5E / highlight #FB7185)
    for x, y in [
        (13, 14), (14, 14), (15, 15), (16, 15), (17, 15), (18, 14), (19, 14), (20, 15), (21, 15), (22, 16), (23, 16), (24, 15),
        (13, 15), (14, 15), (15, 16), (16, 16), (17, 16), (18, 15), (19, 15), (20, 16), (21, 16), (22, 17), (23, 17), (24, 16), (25, 16),
    ]:
        cape_pixels[(x, y)] = "#FB7185" if y <= 15 else "#F43F5E"

    # Band 2: Warm Orange-Amber (#FB923C / #F59E0B)
    for x, y in [
        (12, 16), (13, 16), (14, 16), (15, 17), (16, 17), (17, 17), (18, 16), (19, 16), (20, 17), (21, 17), (22, 18), (23, 18), (24, 17), (25, 17),
        (12, 17), (13, 17), (14, 17), (15, 18), (16, 18), (17, 18), (18, 17), (19, 17), (20, 18), (21, 18), (22, 19), (23, 19), (24, 18), (25, 18),
    ]:
        cape_pixels[(x, y)] = "#FB923C"

    # Band 3: Luminous Pixel Gold (#FACC15)
    for x, y in [
        (11, 18), (12, 18), (13, 18), (14, 18), (15, 19), (16, 19), (17, 19), (18, 18), (19, 18), (20, 19), (21, 19), (22, 20), (23, 20), (24, 19),
        (11, 19), (12, 19), (13, 19), (14, 19), (15, 20), (16, 20), (17, 20), (18, 19), (19, 19), (20, 20), (21, 20), (22, 21), (23, 21),
    ]:
        cape_pixels[(x, y)] = "#FACC15"

    # Band 4: Electric Sky-Cyan & Indigo lower wave (#38BDF8 / #6366F1)
    for x, y in [
        (10, 20), (11, 20), (12, 20), (13, 20), (14, 20), (15, 21), (16, 21), (17, 21), (18, 20), (19, 20), (20, 21), (21, 21), (22, 22),
        (10, 21), (11, 21), (12, 21), (13, 21), (14, 21), (15, 22), (16, 22), (17, 22), (18, 21), (19, 21), (20, 22), (21, 22),
        (11, 22), (12, 22), (13, 22), (15, 23), (16, 23), (19, 22), (20, 23),
    ]:
        cape_pixels[(x, y)] = "#38BDF8" if y <= 21 else "#6366F1"

    # Draw 1px dark pixel ink outline around the cape + drop shadow
    for (cx, cy) in cape_pixels:
        if in_pixel_squircle(cx, cy + 2) == "fill":
            px[cx, cy + 2] = hx("#0D1220")
    for (cx, cy) in cape_pixels:
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if (nx, ny) not in cape_pixels and in_pixel_squircle(nx, ny) == "fill":
                px[nx, ny] = hx("#090C14")
    for (cx, cy), col in cape_pixels.items():
        px[cx, cy] = hx(col)

    # 3. Crisp Classic Pixel Pointer Arrow on top-left
    arrow_fill: dict[tuple[int, int], str] = {}
    for y, x0, x1 in ARROW_ROWS:
        for x in range(x0, x1 + 1):
            # Clean diagonal bevel shading: pure white left facet, cool ice-silver right facet
            arrow_fill[(x, y)] = "#FFFFFF" if (x - x0) <= (y - 5) // 2 else "#DCE4F2"
    # Add classic pointer stem
    for sx, sy in [(11, 17), (12, 17), (11, 18), (12, 18), (13, 18), (12, 19), (13, 19), (12, 20), (13, 20)]:
        arrow_fill[(sx, sy)] = "#DCE4F2" if sx >= 12 else "#FFFFFF"

    for (ax, ay) in arrow_fill:
        for nx, ny in ((ax - 1, ay), (ax + 1, ay), (ax, ay - 1), (ax, ay + 1)):
            if (nx, ny) not in arrow_fill:
                px[nx, ny] = hx("#090C14")
    for (ax, ay), col in arrow_fill.items():
        px[ax, ay] = hx(col)

    # 4. Two crisp pixel sparkles
    for sx, sy in [(22, 8), (21, 9), (22, 9), (23, 9), (22, 10)]:
        px[sx, sy] = hx("#FEF08A") if (sx, sy) != (22, 9) else hx("#FFFFFF")
    px[25, 12] = hx("#38BDF8")
    px[8, 25] = hx("#818CF8")

    return im


def draw_candidate_b() -> Image.Image:
    """Candidate B: Tactile Retro Macintosh / Mechanical Pixel Keycap."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = im.load()

    for y in range(32):
        for x in range(32):
            zone = in_pixel_squircle(x, y)
            if zone == "border":
                px[x, y] = hx("#141821")
            elif zone in ("rim", "fill"):
                # Keycap 3D mechanical skirt vs raised keycap top face
                if y >= 26:
                    px[x, y] = hx("#9AA3B5")
                elif x <= 3 or x >= 28:
                    px[x, y] = hx("#C2C9D6")
                elif y == 25:
                    px[x, y] = hx("#CBD2DF")
                elif y <= 3:
                    px[x, y] = hx("#FFFFFF")
                else:
                    px[x, y] = hx("#F3F5F9")

    # Inner keycap top surface outline bevel
    for x in range(5, 27):
        px[x, 4] = hx("#FFFFFF")
        px[x, 24] = hx("#D5DCE8")

    # Bold Ink Pixel Cursor Arrow centered on the keycap
    arrow_pts: dict[tuple[int, int], str] = {}
    rows = [
        (7, 9, 9),
        (8, 9, 10),
        (9, 9, 11),
        (10, 9, 12),
        (11, 9, 13),
        (12, 9, 14),
        (13, 9, 15),
        (14, 9, 16),
        (15, 9, 17),
        (16, 9, 18),
        (17, 9, 14),
        (18, 9, 11),
        (19, 9, 10),
    ]
    for y, x0, x1 in rows:
        for x in range(x0, x1 + 1):
            arrow_pts[(x, y)] = "#1E2536" if (x - x0) <= 2 else "#2F3A52"
    for sx, sy in [(13, 18), (14, 18), (13, 19), (14, 19), (15, 19), (14, 20), (15, 20), (14, 21), (15, 21)]:
        arrow_pts[(sx, sy)] = "#1E2536"

    # White crisp halo + arrow pixels
    for (ax, ay) in arrow_pts:
        for nx, ny in ((ax - 1, ay), (ax + 1, ay), (ax, ay - 1), (ax, ay + 1)):
            if (nx, ny) not in arrow_pts:
                px[nx, ny] = hx("#FFFFFF")
    for (ax, ay), col in arrow_pts.items():
        px[ax, ay] = hx(col)

    # 4-color pixel ribbon blocks at bottom-right of keycap
    blocks = [
        (20, 18, "#F43F5E"),
        (23, 18, "#F59E0B"),
        (20, 21, "#3B82F6"),
        (23, 21, "#10B981"),
    ]
    for bx, by, col in blocks:
        for dy in range(2):
            for dx in range(2):
                px[bx + dx, by + dy] = hx(col)

    return im


def draw_candidate_c() -> Image.Image:
    """Candidate C: Pixel Workshop Artboard + Glowing Red Hotspot Reticle & Pixel Trail."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = im.load()

    for y in range(32):
        for x in range(32):
            zone = in_pixel_squircle(x, y)
            if zone == "border":
                px[x, y] = hx("#0B0D13")
            elif zone == "rim":
                px[x, y] = hx("#333D52")
            elif zone == "fill":
                # Subtle 4x4 pixel artboard checkerboard
                even = ((x // 4) + (y // 4)) % 2 == 0
                px[x, y] = hx("#171C27") if even else hx("#1D2331")

    # Pixel Hotspot Reticle centered at (9, 8)
    hx_c, hy_c = 8, 7
    for d in (-4, -3, 3, 4):
        px[hx_c + d, hy_c] = hx("#F43F5E")
        px[hx_c, hy_c + d] = hx("#F43F5E")

    # Scatter of lit pixel tiles trailing diagonally
    tiles = [
        (17, 13, "#A78BFA"),
        (21, 15, "#38BDF8"),
        (18, 19, "#FB923C"),
        (22, 20, "#34D399"),
        (14, 22, "#FACC15"),
    ]
    for tx, ty, col in tiles:
        for dy in range(-1, 3):
            for dx in range(-1, 3):
                if dx in (-1, 2) or dy in (-1, 2):
                    if in_pixel_squircle(tx + dx, ty + dy) == "fill":
                        px[tx + dx, ty + dy] = hx("#0B0D13")
                else:
                    px[tx + dx, ty + dy] = hx(col)

    # Crisp Coral-White Pixel Cursor clicking right at (8, 7)
    arrow_pts: dict[tuple[int, int], str] = {}
    for dy in range(13):
        y = 7 + dy
        x1 = 8 + min(dy, 9) if dy < 10 else (8 + (13 - dy))
        for x in range(8, x1 + 1):
            arrow_pts[(x, y)] = "#FFFFFF" if (x - 8) <= 2 else "#FDA4AF"
    for sx, sy in [(12, 17), (13, 17), (12, 18), (13, 18), (13, 19), (14, 19), (13, 20), (14, 20)]:
        arrow_pts[(sx, sy)] = "#FB7185"

    for (ax, ay) in arrow_pts:
        for nx, ny in ((ax - 1, ay), (ax + 1, ay), (ax, ay - 1), (ax, ay + 1)):
            if (nx, ny) not in arrow_pts:
                px[nx, ny] = hx("#0B0D13")
    for (ax, ay), col in arrow_pts.items():
        px[ax, ay] = hx(col)

    px[8, 7] = hx("#F43F5E")
    return im


def load_cjk(size: int) -> ImageFont.FreeTypeFont:
    for p in (
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def export_selected_icon(base32: Image.Image):
    """Exports a 32x32 pixel-art icon cleanly with Nearest-Neighbor scaling for macOS/Win/Linux."""
    ICONS_DIR.mkdir(parents=True, exist_ok=True)
    # For macOS HIG Dock proportions: 32x32 scaled 26x = 832x832 centered inside 1024x1024
    mac_1024 = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    scaled_832 = base32.resize((832, 832), Image.Resampling.NEAREST)
    mac_1024.alpha_composite(scaled_832, ((1024 - 832) // 2, (1024 - 832) // 2))

    iconset = Path("/tmp/PixCapePixel.iconset")
    iconset.mkdir(parents=True, exist_ok=True)
    for s in (16, 32, 128, 256, 512):
        # At 32x32, use exact 1:1 pixel grid or crisp nearest/box downscale
        if s == 32:
            base32.save(iconset / "icon_16x16@2x.png", "PNG")
            mac_1024.resize((32, 32), Image.Resampling.NEAREST).save(iconset / "icon_32x32.png", "PNG")
            mac_1024.resize((64, 64), Image.Resampling.NEAREST).save(iconset / "icon_32x32@2x.png", "PNG")
        elif s == 16:
            mac_1024.resize((16, 16), Image.Resampling.BOX).save(iconset / "icon_16x16.png", "PNG")
        else:
            mac_1024.resize((s, s), Image.Resampling.NEAREST).save(iconset / f"icon_{s}x{s}.png", "PNG")
            mac_1024.resize((s * 2, s * 2), Image.Resampling.NEAREST).save(iconset / f"icon_{s}x{s}@2x.png", "PNG")

    subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(ICONS_DIR / "icon.icns")], check=True)

    # Full-frame 32x32 -> 512x512 (16x exact integer Nearest-Neighbor!) for Windows/Linux/Web favicon
    full_512 = base32.resize((512, 512), Image.Resampling.NEAREST)
    full_512.save(ICONS_DIR / "icon.png", "PNG")
    base32.save(ICONS_DIR / "32x32.png", "PNG")
    base32.resize((128, 128), Image.Resampling.NEAREST).save(ICONS_DIR / "128x128.png", "PNG")
    base32.resize((256, 256), Image.Resampling.NEAREST).save(ICONS_DIR / "128x128@2x.png", "PNG")
    full_512.save(ICONS_DIR / "icon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])


def main():
    choice = (sys.argv[1] if len(sys.argv) > 1 else "A").upper()
    cands = [
        ("A", "方案 A · 像素披风箭头", "深靛卡带底 + 经典黑白像素光标 + 四色飘扬像素披风", draw_candidate_a()),
        ("B", "方案 B · 复古像素机械键帽", "奶油白立体像素键帽 + 高对比黑墨光标 + 四色像素印记", draw_candidate_b()),
        ("C", "方案 C · 像素画板与热点准星", "暗色像素棋盘画布 + 珊瑚白像素光标点亮红十字靶心与色块", draw_candidate_c()),
    ]

    # Render 3-Candidate Light + Dark Dock Comparison Sheet
    W, H = 1260, 560
    board = Image.new("RGBA", (W, H), hx("#F1F4F9"))
    dr = ImageDraw.Draw(board)
    f_title = load_cjk(22)
    f_sub = load_cjk(14)

    col_w = W // 3
    for idx, (cid, title, desc, img32) in enumerate(cands):
        x0 = idx * col_w
        # Top half: Light macOS Dock surface; Bottom half: Dark macOS Dock surface
        dr.rectangle([x0, 290, x0 + col_w, H], fill=hx("#121621"))
        if idx > 0:
            dr.line([(x0, 0), (x0, H)], fill=hx("#CBD5E1"), width=1)

        dr.text((x0 + 28, 22), title, font=f_title, fill=hx("#0F172A"))
        dr.text((x0 + 28, 54), desc, font=f_sub, fill=hx("#475569"))

        # Light Dock row: 160px (5x), 64px (2x), 32px (1x)
        board.alpha_composite(img32.resize((160, 160), Image.Resampling.NEAREST), (x0 + 36, 98))
        board.alpha_composite(img32.resize((64, 64), Image.Resampling.NEAREST), (x0 + 232, 118))
        board.alpha_composite(img32.resize((32, 32), Image.Resampling.NEAREST), (x0 + 248, 206))
        dr.text((x0 + 320, 142), "64px", font=f_sub, fill=hx("#475569"))
        dr.text((x0 + 320, 212), "32px", font=f_sub, fill=hx("#475569"))

        # Dark Dock row: 160px (5x), 64px (2x), 32px (1x)
        board.alpha_composite(img32.resize((160, 160), Image.Resampling.NEAREST), (x0 + 36, 336))
        board.alpha_composite(img32.resize((64, 64), Image.Resampling.NEAREST), (x0 + 232, 356))
        board.alpha_composite(img32.resize((32, 32), Image.Resampling.NEAREST), (x0 + 248, 444))
        dr.text((x0 + 320, 380), "64px", font=f_sub, fill=hx("#94A3B8"))
        dr.text((x0 + 320, 450), "32px", font=f_sub, fill=hx("#94A3B8"))

    out_preview = ART_DIR / "pixcape-pixel-icons-candidates.png"
    board.convert("RGB").save(out_preview, "PNG")

    picked = dict((c[0], c[3]) for c in cands).get(choice, cands[0][3])
    export_selected_icon(picked)
    print(f"Rendered 3 pure pixel-art icon candidates -> {out_preview} (exported default: {choice})")


if __name__ == "__main__":
    main()
