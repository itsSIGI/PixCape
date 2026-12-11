#!/usr/bin/env bash
# Compiles the zero-dependency native macOS Desktop & Menu-Bar App (PixCape.app)
# and command-line switcher (pixcape-cli) using Apple's system /usr/bin/clang.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP_BUNDLE="$ROOT_DIR/PixCape.app"
CONTENTS="$APP_BUNDLE/Contents"
MACOS_BIN="$CONTENTS/MacOS"
RES_DIR="$CONTENTS/Resources"

rm -rf "$APP_BUNDLE" "$ROOT_DIR/AgentPointers.app"
mkdir -p "$MACOS_BIN" "$RES_DIR"

echo "1/4 Compiling PixCape macOS GUI + MenuBar binary..."
/usr/bin/clang -O2 -fobjc-arc \
  -framework Cocoa -framework WebKit -framework CoreGraphics -framework ImageIO \
  "$ROOT_DIR/src-tauri/macos/cgs_cursor_bridge.m" \
  "$ROOT_DIR/src-tauri/macos/native_macos_app.m" \
  -o "$MACOS_BIN/PixCape"

echo "2/4 Compiling pixcape-cli companion..."
/usr/bin/clang -O2 -fobjc-arc \
  -framework Foundation -framework CoreGraphics -framework ImageIO \
  "$ROOT_DIR/src-tauri/macos/cgs_cursor_bridge.m" \
  "$ROOT_DIR/src-tauri/macos/cli_main.m" \
  -o "$MACOS_BIN/pixcape-cli"

echo "3/4 Generating AppIcon.icns & bundling cursor theme packs..."
python3 - <<PY
from pathlib import Path
from PIL import Image, ImageDraw
root = Path("$ROOT_DIR")
iconset = Path("$TMPDIR") / "PixCape.iconset"
iconset.mkdir(parents=True, exist_ok=True)

base = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
card = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
dr = ImageDraw.Draw(card)
dr.rounded_rectangle([24, 24, 488, 488], radius=108, fill=(19, 24, 34, 255), outline=(54, 67, 93, 255), width=8)
base.alpha_composite(card)
strip = Image.open(root / "sprites/clawd/default_strip_2x.png").convert("RGBA").crop((0, 0, 64, 64))
hero = strip.resize((360, 360), Image.Resampling.NEAREST)
base.alpha_composite(hero, (82, 82))

sizes = [16, 32, 128, 256, 512]
for s in sizes:
    base.resize((s, s), Image.Resampling.LANCZOS).save(iconset / f"icon_{s}x{s}.png")
    s2 = min(1024, s * 2)
    base.resize((s2, s2), Image.Resampling.LANCZOS).save(iconset / f"icon_{s}x{s}@2x.png")
PY

iconutil -c icns "$TMPDIR/PixCape.iconset" -o "$RES_DIR/AppIcon.icns" || true
cp -f "$ROOT_DIR/index.html" "$RES_DIR/index.html"
cp -rf "$ROOT_DIR/sprites" "$RES_DIR/sprites"

cat << 'PLIST' > "$CONTENTS/Info.plist"
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key>
    <string>zh_CN</string>
    <key>CFBundleDisplayName</key>
    <string>PixCape</string>
    <key>CFBundleExecutable</key>
    <string>PixCape</string>
    <key>CFBundleIconFile</key>
    <string>AppIcon</string>
    <key>CFBundleIdentifier</key>
    <string>com.pixcape.desktop</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundleName</key>
    <string>PixCape</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>2.0.0</string>
    <key>CFBundleVersion</key>
    <string>200</string>
    <key>LSMinimumSystemVersion</key>
    <string>12.0</string>
    <key>NSHighResolutionCapable</key>
    <true/>
</dict>
</plist>
PLIST

echo "4/4 Ad-hoc signing PixCape.app..."
codesign --force --deep --sign - "$APP_BUNDLE"
echo "Built native macOS Desktop & Menu-Bar App: $APP_BUNDLE"
