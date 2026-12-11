#!/usr/bin/env bash
# PixCape Linux X11 / Wayland Cursor Theme Installer
# Usage: ./scripts/install-linux.sh [theme_id | all]
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LIN_DIST="$ROOT_DIR/dist/linux"
ICON_DEST="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
TARGET="${1:-all}"

mkdir -p "$ICON_DEST"

if [[ "$TARGET" == "all" ]]; then
  cp -rf "$LIN_DIST"/PixCape-* "$ICON_DEST"/
  echo "Installed all PixCape Xcursor themes into $ICON_DEST"
else
  SRC="$LIN_DIST/PixCape-${TARGET}"
  if [[ ! -d "$SRC" ]]; then
    echo "Unknown theme '$TARGET'. Available themes:"
    ls "$LIN_DIST" | sed 's/PixCape-//'
    exit 1
  fi
  rm -rf "$ICON_DEST/PixCape-${TARGET}"
  cp -rf "$SRC" "$ICON_DEST"/
  echo "Installed PixCape-${TARGET} into $ICON_DEST"

  if command -v gsettings >/dev/null 2>&1; then
    gsettings set org.gnome.desktop.interface cursor-theme "PixCape-${TARGET}" || true
    echo "Applied GNOME cursor-theme: PixCape-${TARGET}"
  fi
  if command -v hyprctl >/dev/null 2>&1; then
    hyprctl setcursor "PixCape-${TARGET}" 32 >/dev/null 2>&1 || true
  fi
fi
