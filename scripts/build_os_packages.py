#!/usr/bin/env python3
"""
PixCape Cross-Platform Binary Cursor Compiler (Zero External CLI Dependencies)
Compiles all built-in cursor themes into native installable cursor packages for:
1. Windows 10/11 : RIFF ACON (.ani) + Win32 32-bit BGRA DIB (.cur) + right-click `install.inf`
2. macOS         : Mousecape XML Property List (`.cape`) with 1x (32px) & 2x Retina (64px) vertical strips + Sequoia/Tahoe `*S` aliases
3. Linux         : Native X11/Wayland `Xcur` binary multi-size (32px + 64px) animated cursors + Freedesktop symlinks + `index.theme`
4. Web / CSS     : Drop-in `pixcape.css` with exact hotspot coordinates
"""

from __future__ import annotations
import base64
import html
import io
import json
import os
import struct
from pathlib import Path
from PIL import Image

ROOT_DIR = Path(__file__).resolve().parent.parent
SPRITE_DIR = ROOT_DIR / "sprites"
DIST_DIR = ROOT_DIR / "dist"


def load_strip_frames(strip_path: Path, size: int, count: int = 4) -> list[Image.Image]:
    sheet = Image.open(strip_path).convert("RGBA")
    return [sheet.crop((i * size, 0, (i + 1) * size, size)) for i in range(count)]


# ---------------------------------------------------------------------------
# 1. Windows Binary Encoder: 32-bit BGRA DIB `.cur` & RIFF ACON `.ani`
# ---------------------------------------------------------------------------

def encode_win_cur(img: Image.Image, hot_x: int, hot_y: int) -> bytes:
    """Encodes an RGBA image into a 100% Win32 GDI compatible 32-bit BGRA DIB .cur binary."""
    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()

    # BITMAPINFOHEADER (40 bytes); biHeight = h * 2 for XOR + AND masks
    bih = struct.pack(
        "<IIIHHIIIIII",
        40,
        w,
        h * 2,
        1,
        32,
        0,
        w * h * 4,
        0,
        0,
        0,
        0,
    )

    # Bottom-up 32-bit BGRA XOR bitmap
    xor_buf = bytearray(w * h * 4)
    # Bottom-up 1-bit AND mask padded to 32-bit (4-byte) row boundary
    and_stride = ((w + 31) // 32) * 4
    and_buf = bytearray(and_stride * h)

    pos = 0
    for row_idx, y in enumerate(range(h - 1, -1, -1)):
        and_row_off = row_idx * and_stride
        for x in range(w):
            r, g, b, a = px[x, y]
            xor_buf[pos] = b
            xor_buf[pos + 1] = g
            xor_buf[pos + 2] = r
            xor_buf[pos + 3] = a
            pos += 4
            if a == 0:
                byte_i = and_row_off + (x >> 3)
                bit_i = 7 - (x & 7)
                and_buf[byte_i] |= (1 << bit_i)

    dib = bih + bytes(xor_buf) + bytes(and_buf)
    icondir = struct.pack("<HHH", 0, 2, 1)  # Type 2 = Cursor, Count = 1
    entry = struct.pack(
        "<BBBBHHII",
        w if w < 256 else 0,
        h if h < 256 else 0,
        0,
        0,
        hot_x,
        hot_y,
        len(dib),
        6 + 16,
    )
    return icondir + entry + dib


def riff_chunk(tag: bytes, payload: bytes) -> bytes:
    pad = b"\x00" if (len(payload) & 1) else b""
    return tag + struct.pack("<I", len(payload)) + payload + pad


def encode_win_ani(frames: list[Image.Image], hot_x: int, hot_y: int, fps: int) -> bytes:
    """Encodes a list of RGBA frames into a canonical Windows RIFF ACON .ani animated cursor."""
    n = len(frames)
    jif = max(1, int(round(60.0 / max(1, fps))))  # 1 jiffy = 1/60 sec

    # ANIHeader (36 bytes), fl = 0x03 (AF_ICON | AF_SEQUENCE)
    anih = struct.pack("<9I", 36, n, n, 0, 0, 0, 0, jif, 0x03)
    rate = struct.pack(f"<{n}I", *([jif] * n))
    seq = struct.pack(f"<{n}I", *range(n))

    fram_sub = b"".join(riff_chunk(b"icon", encode_win_cur(fr, hot_x, hot_y)) for fr in frames)
    list_fram = riff_chunk(b"LIST", b"fram" + fram_sub)

    acon_body = b"ACON" + riff_chunk(b"anih", anih) + riff_chunk(b"rate", rate) + riff_chunk(b"seq ", seq) + list_fram
    return b"RIFF" + struct.pack("<I", len(acon_body)) + acon_body


def build_windows_inf(mascot: dict) -> str:
    scheme_name = f"PixCape - {mascot['name']}"
    dir_name = f"PixCape-{mascot['id']}"
    # Standard 15-slot Windows Registry HKCU\Control Panel\Cursors\Schemes order:
    # Arrow,Help,AppStarting,Wait,Crosshair,IBeam,NWPen,No,SizeNS,SizeWE,SizeNWSE,SizeNESW,SizeAll,UpArrow,Hand
    return f"""; PixCape Windows Cursor Installer — {mascot['name']} ({mascot['product']})
; Right-click this file in File Explorer and select "Install" (右键点击选择“安装”)

[Version]
signature="$CHICAGO$"

[DefaultInstall]
CopyFiles = Scheme.Cur
AddReg    = Scheme.Reg

[DestinationDirs]
Scheme.Cur = 10,"%CUR_DIR%"

[Scheme.Reg]
HKCU,"Control Panel\\Cursors\\Schemes","%SCHEME_NAME%",0x00020000,"%10%\\%CUR_DIR%\\%pointer%,%10%\\%CUR_DIR%\\%help%,%10%\\%CUR_DIR%\\%work%,%10%\\%CUR_DIR%\\%busy%,%10%\\%CUR_DIR%\\%cross%,%10%\\%CUR_DIR%\\%text%,%10%\\%CUR_DIR%\\%hand%,%10%\\%CUR_DIR%\\%unavailiable%,%10%\\%CUR_DIR%\\%vert%,%10%\\%CUR_DIR%\\%horz%,%10%\\%CUR_DIR%\\%dgn1%,%10%\\%CUR_DIR%\\%dgn2%,%10%\\%CUR_DIR%\\%move%,%10%\\%CUR_DIR%\\%alternate%,%10%\\%CUR_DIR%\\%link%"

[Scheme.Cur]
"normal.ani"
"help.ani"
"working.ani"
"busy.ani"
"precision.ani"
"text.ani"
"handwriting.ani"
"unavailable.ani"
"vert.ani"
"horz.ani"
"dgn1.ani"
"dgn2.ani"
"move.ani"
"alternate.ani"
"link.ani"

[Strings]
CUR_DIR       = "Cursors\\{dir_name}"
SCHEME_NAME   = "{scheme_name}"
pointer       = "normal.ani"
help          = "help.ani"
work          = "working.ani"
busy          = "busy.ani"
cross         = "precision.ani"
text          = "text.ani"
hand          = "handwriting.ani"
unavailiable  = "unavailable.ani"
vert          = "vert.ani"
horz          = "horz.ani"
dgn1          = "dgn1.ani"
dgn2          = "dgn2.ani"
move          = "move.ani"
alternate     = "alternate.ani"
link          = "link.ani"
"""


# ---------------------------------------------------------------------------
# 2. macOS Mousecape `.cape` XML Property List Encoder
# ---------------------------------------------------------------------------

def vertical_png_bytes(frames: list[Image.Image]) -> bytes:
    w, h = frames[0].size
    tall = Image.new("RGBA", (w, h * len(frames)), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        tall.alpha_composite(fr, (0, i * h))
    buf = io.BytesIO()
    tall.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


MACOS_IDENTIFIER_MAP = {
    "default": ["com.apple.coregraphics.Arrow", "com.apple.coregraphics.ArrowS"],
    "text": ["com.apple.coregraphics.IBeam", "com.apple.coregraphics.IBeamS"],
    "wait": ["com.apple.coregraphics.Wait"],
    "progress": ["com.apple.cursor.4"],
    "pointer": ["com.apple.cursor.13", "com.apple.coregraphics.PointingHand"],
    "grab": ["com.apple.cursor.12"],
    "grabbing": ["com.apple.cursor.11"],
    "crosshair": ["com.apple.cursor.7", "com.apple.cursor.20", "com.apple.coregraphics.Crosshair"],
    "ew_resize": [
        "com.apple.cursor.17",
        "com.apple.cursor.18",
        "com.apple.cursor.19",
        "com.apple.cursor.27",
        "com.apple.cursor.28",
        "com.apple.cursor.38",
    ],
    "ns_resize": [
        "com.apple.cursor.21",
        "com.apple.cursor.22",
        "com.apple.cursor.23",
        "com.apple.cursor.31",
        "com.apple.cursor.32",
        "com.apple.cursor.36",
    ],
    "nwse_resize": ["com.apple.cursor.33", "com.apple.cursor.34", "com.apple.cursor.35"],
    "nesw_resize": ["com.apple.cursor.29", "com.apple.cursor.30", "com.apple.cursor.37"],
    "move": ["com.apple.cursor.39"],
    "not_allowed": ["com.apple.cursor.3", "com.apple.coregraphics.OperationNotAllowed"],
    "help": ["com.apple.cursor.40"],
}


def dump_plist_xml(obj) -> bytes:
    """Pure-Python Apple Property List XML serializer (avoids libexpat dylib issues)."""
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">',
        '<plist version="1.0">',
    ]

    def emit(val, indent: str):
        if isinstance(val, dict):
            lines.append(f"{indent}<dict>")
            for k in sorted(val.keys()):
                lines.append(f"{indent}\t<key>{html.escape(str(k))}</key>")
                emit(val[k], indent + "\t")
            lines.append(f"{indent}</dict>")
        elif isinstance(val, (list, tuple)):
            lines.append(f"{indent}<array>")
            for item in val:
                emit(item, indent + "\t")
            lines.append(f"{indent}</array>")
        elif isinstance(val, bool):
            lines.append(f"{indent}<{'true' if val else 'false'}/>")
        elif isinstance(val, int):
            lines.append(f"{indent}<integer>{val}</integer>")
        elif isinstance(val, float):
            lines.append(f"{indent}<real>{val}</real>")
        elif isinstance(val, (bytes, bytearray)):
            b64 = base64.b64encode(val).decode("ascii")
            lines.append(f"{indent}<data>")
            for i in range(0, len(b64), 68):
                lines.append(f"{indent}{b64[i:i+68]}")
            lines.append(f"{indent}</data>")
        else:
            lines.append(f"{indent}<string>{html.escape(str(val))}</string>")

    emit(obj, "")
    lines.append("</plist>")
    return ("\n".join(lines) + "\n").encode("utf-8")


def build_macos_cape(
    mascot: dict,
    role_specs: dict[str, dict],
    frames_1x: dict[str, list[Image.Image]],
    frames_2x: dict[str, list[Image.Image]],
) -> bytes:
    cursors_dict = {}
    for sid, id_list in MACOS_IDENTIFIER_MAP.items():
        spec = role_specs[sid]
        rep_1x = vertical_png_bytes(frames_1x[sid])
        rep_2x = vertical_png_bytes(frames_2x[sid])
        entry = {
            "FrameCount": 4,
            "FrameDuration": round(1.0 / max(1, spec["fps"]), 4),
            "HotSpotX": float(spec["hotspot"][0]),
            "HotSpotY": float(spec["hotspot"][1]),
            "PointsWide": 32.0,
            "PointsHigh": 32.0,
            "Representations": [rep_1x, rep_2x],
        }
        for cid in id_list:
            cursors_dict[cid] = entry

    cape = {
        "Author": "PixCape Open Source",
        "CapeName": f"PixCape - {mascot['name']}",
        "CapeVersion": 2.0,
        "Cloud": False,
        "Cursors": cursors_dict,
        "HiDPI": True,
        "Identifier": f"com.pixcape.mousecape.{mascot['id']}",
        "MinimumVersion": 2.0,
        "Version": 2.0,
    }
    return dump_plist_xml(cape)


# ---------------------------------------------------------------------------
# 3. Linux X11 / Wayland Native `Xcur` Binary Multi-Size Encoder
# ---------------------------------------------------------------------------

def encode_linux_xcursor(
    frames_32: list[Image.Image],
    frames_64: list[Image.Image],
    hot_x_32: int,
    hot_y_32: int,
    fps: int,
) -> bytes:
    """
    Encodes 32px (1x) + 64px (2x HiDPI) animated sequences directly into a binary Xcursor (`Xcur`) file.
    Spec: X11/Xcursor/Xcursor.h (magic 'Xcur', version 0x00010000, chunk type 0xfffd0002, premultiplied ARGB32 LE).
    """
    delay_ms = max(20, int(round(1000.0 / max(1, fps))))
    entries: list[tuple[int, bytes]] = []

    for nominal, flist, scale in ((32, frames_32, 1), (64, frames_64, 2)):
        hx_s, hy_s = hot_x_32 * scale, hot_y_32 * scale
        for fr in flist:
            rgba = fr.convert("RGBA")
            w, h = rgba.size
            px = rgba.load()
            pix_buf = bytearray(w * h * 4)
            p = 0
            for y in range(h):
                for x in range(w):
                    r, g, b, a = px[x, y]
                    # Premultiplied ARGB32 stored in little-endian CARD32 -> B, G, R, A
                    if a == 0:
                        p += 4
                        continue
                    pix_buf[p] = (b * a + 127) // 255
                    pix_buf[p + 1] = (g * a + 127) // 255
                    pix_buf[p + 2] = (r * a + 127) // 255
                    pix_buf[p + 3] = a
                    p += 4
            chunk_hdr = struct.pack(
                "<9I",
                36,
                0xFFFD0002,
                nominal,
                1,
                w,
                h,
                hx_s,
                hy_s,
                delay_ms,
            )
            entries.append((nominal, chunk_hdr + bytes(pix_buf)))

    ntoc = len(entries)
    file_hdr = struct.pack("<4sIII", b"Xcur", 16, 0x00010000, ntoc)
    offset = 16 + ntoc * 12
    toc_parts = []
    chunk_parts = []
    for nominal, chunk in entries:
        toc_parts.append(struct.pack("<III", 0xFFFD0002, nominal, offset))
        chunk_parts.append(chunk)
        offset += len(chunk)

    return file_hdr + b"".join(toc_parts) + b"".join(chunk_parts)


LINUX_ROLE_TARGETS = {
    "default": ("left_ptr", ["default", "arrow", "top_left_arrow"]),
    "pointer": ("hand2", ["pointer", "hand1", "pointing_hand", "e29285e634086352946a0e7090d73106"]),
    "text": ("xterm", ["text", "ibeam"]),
    "progress": ("left_ptr_watch", ["progress", "half-busy", "08e8e1c95fe2fc01f976f1e063a24ccd"]),
    "wait": ("watch", ["wait"]),
    "crosshair": ("crosshair", ["cross", "tcross"]),
    "grab": ("openhand", ["grab", "fleur_open"]),
    "grabbing": ("closedhand", ["grabbing", "dnd-move", "dnd-none"]),
    "move": ("fleur", ["move", "size_all", "all-scroll"]),
    "ew_resize": ("sb_h_double_arrow", ["ew-resize", "col-resize", "size_hor", "h_double_arrow", "e-resize", "w-resize"]),
    "ns_resize": ("sb_v_double_arrow", ["ns-resize", "row-resize", "size_ver", "v_double_arrow", "n-resize", "s-resize"]),
    "nwse_resize": ("bd_double_arrow", ["nwse-resize", "size_fdiag", "nw-resize", "se-resize"]),
    "nesw_resize": ("fd_double_arrow", ["nesw-resize", "size_bdiag", "ne-resize", "sw-resize"]),
    "not_allowed": ("crossed_circle", ["not-allowed", "forbidden", "no-drop", "circle"]),
    "help": ("question_arrow", ["help", "whats_this", "left_ptr_help"]),
}

WINDOWS_ROLE_TARGETS = [
    ("normal", "default"),
    ("help", "help"),
    ("working", "progress"),
    ("busy", "wait"),
    ("precision", "crosshair"),
    ("text", "text"),
    ("handwriting", "pointer"),
    ("unavailable", "not_allowed"),
    ("vert", "ns_resize"),
    ("horz", "ew_resize"),
    ("dgn1", "nwse_resize"),
    ("dgn2", "nesw_resize"),
    ("move", "move"),
    ("alternate", "grab"),
    ("link", "pointer"),
]


def main():
    manifest = json.loads((SPRITE_DIR / "manifest.json").read_text(encoding="utf-8"))
    mascots = manifest["mascots"]
    all_states = manifest["states"] + manifest["extraOsStates"]
    role_specs = {s["id"]: s for s in all_states}

    win_root = DIST_DIR / "windows"
    mac_root = DIST_DIR / "macos"
    lin_root = DIST_DIR / "linux"
    web_root = DIST_DIR / "web"
    for d in (win_root, mac_root, lin_root, web_root):
        d.mkdir(parents=True, exist_ok=True)

    css_blocks = [
        "/* PixCape — Drop-in Web CSS Dynamic Cursor Themes */",
    ]

    for m in mascots:
        mid = m["id"]
        m_sprite_dir = SPRITE_DIR / mid
        frames_1x: dict[str, list[Image.Image]] = {}
        frames_2x: dict[str, list[Image.Image]] = {}

        for sid in role_specs:
            frames_1x[sid] = load_strip_frames(m_sprite_dir / f"{sid}_strip_1x.png", 32, 4)
            frames_2x[sid] = load_strip_frames(m_sprite_dir / f"{sid}_strip_2x.png", 64, 4)

        # 1. Build Windows package (64x64 native frames for Hi-Res 64px pixel packs, 32x32 for classic 32px packs)
        w_dir = win_root / f"PixCape-{mid}"
        w_dir.mkdir(parents=True, exist_ok=True)
        use_hires_win = m.get("pixelGrid") == 64
        win_mult = 2 if use_hires_win else 1
        win_src = frames_2x if use_hires_win else frames_1x
        for win_file, sid in WINDOWS_ROLE_TARGETS:
            spec = role_specs[sid]
            hx_p, hy_p = spec["hotspot"]
            ani_bytes = encode_win_ani(win_src[sid], hx_p * win_mult, hy_p * win_mult, spec["fps"])
            (w_dir / f"{win_file}.ani").write_bytes(ani_bytes)
        (w_dir / "normal.cur").write_bytes(encode_win_cur(win_src["default"][0], 2 * win_mult, 2 * win_mult))
        (w_dir / "link.cur").write_bytes(encode_win_cur(win_src["pointer"][0], 7 * win_mult, 2 * win_mult))
        (w_dir / "install.inf").write_text(build_windows_inf(m), encoding="utf-8")

        # 2. Build macOS Mousecape .cape package
        cape_bytes = build_macos_cape(m, role_specs, frames_1x, frames_2x)
        (mac_root / f"PixCape-{mid}.cape").write_bytes(cape_bytes)

        # 3. Build Linux Xcursor binary theme
        l_dir = lin_root / f"PixCape-{mid}"
        l_cur = l_dir / "cursors"
        l_cur.mkdir(parents=True, exist_ok=True)
        index_theme = (
            "[Icon Theme]\n"
            f"Name=PixCape {m['name']}\n"
            f"Comment={m['product']} Animated Cursor Theme ({m['cn_name']})\n"
            "Inherits=Adwaita,breeze_cursors,hicolor\n"
        )
        (l_dir / "index.theme").write_text(index_theme, encoding="utf-8")

        for sid, (primary_name, aliases) in LINUX_ROLE_TARGETS.items():
            spec = role_specs[sid]
            xcur_bytes = encode_linux_xcursor(
                frames_1x[sid],
                frames_2x[sid],
                spec["hotspot"][0],
                spec["hotspot"][1],
                spec["fps"],
            )
            target_file = l_cur / primary_name
            target_file.write_bytes(xcur_bytes)
            for alias in aliases:
                link_p = l_cur / alias
                if link_p.exists() or link_p.is_symlink():
                    link_p.unlink()
                os.symlink(primary_name, link_p)

        # 4. Web CSS rule block (32x32 frame 0 base64 PNG data URLs with exact hotspot)
        def b64_frame(sid: str) -> str:
            b = io.BytesIO()
            frames_1x[sid][0].save(b, format="PNG", optimize=True)
            return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode("ascii")

        sel = f'[data-pixcape="{mid}"]'
        css_blocks.append(f"""
{sel} {{ cursor: url("{b64_frame('default')}") 2 2, default; }}
{sel} a, {sel} button, {sel} [role="button"] {{ cursor: url("{b64_frame('pointer')}") 7 2, pointer; }}
{sel} input, {sel} textarea, {sel} [contenteditable="true"] {{ cursor: url("{b64_frame('text')}") 9 16, text; }}
{sel} [disabled], {sel} .cursor-not-allowed {{ cursor: url("{b64_frame('not_allowed')}") 15 15, not-allowed; }}
{sel} .cursor-grab {{ cursor: url("{b64_frame('grab')}") 15 15, grab; }}
{sel} .cursor-grabbing {{ cursor: url("{b64_frame('grabbing')}") 15 15, grabbing; }}
{sel} .cursor-wait {{ cursor: url("{b64_frame('wait')}") 16 16, wait; }}
{sel} .cursor-crosshair {{ cursor: url("{b64_frame('crosshair')}") 16 16, crosshair; }}
""".strip())

    (web_root / "pixcape.css").write_text("\n\n".join(css_blocks) + "\n", encoding="utf-8")
    print(f"Compiled {len(mascots)} themes across Windows ({win_root}), macOS ({mac_root}), Linux ({lin_root}), and Web ({web_root}).")


if __name__ == "__main__":
    main()
