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
  -framework Cocoa -framework CoreGraphics -framework ImageIO \
  "$ROOT_DIR/src-tauri/macos/cgs_cursor_bridge.m" \
  "$ROOT_DIR/src-tauri/macos/cli_main.m" \
  -o "$MACOS_BIN/pixcape-cli"

echo "3/4 Bundling AppIcon.icns & cursor theme packs..."
cp -f "$ROOT_DIR/src-tauri/icons/icon.icns" "$RES_DIR/AppIcon.icns"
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
    <string>0.2.0</string>
    <key>CFBundleVersion</key>
    <string>2</string>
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
