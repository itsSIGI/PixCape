#!/usr/bin/env bash
# PixCape macOS Standalone .cape Installer (for Mousecape users)
# Note: Recommended to run `open ./PixCape.app` directly for zero-dependency 1-click switching!
# Usage: ./scripts/install-macos.sh [theme_id | all]
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MAC_DIST="$ROOT_DIR/dist/macos"
CAPE_DEST="$HOME/Library/Application Support/Mousecape/capes"
TARGET="${1:-all}"

mkdir -p "$CAPE_DEST"

if [[ "$TARGET" == "all" ]]; then
  cp -f "$MAC_DIST"/PixCape-*.cape "$CAPE_DEST"/
  echo "Installed all PixCape .cape files to:"
  echo "  $CAPE_DEST"
else
  SRC="$MAC_DIST/PixCape-${TARGET}.cape"
  if [[ ! -f "$SRC" ]]; then
    echo "Unknown theme '$TARGET'. Available themes:"
    ls "$MAC_DIST" | sed 's/PixCape-//;s/\.cape//'
    exit 1
  fi
  cp -f "$SRC" "$CAPE_DEST"/
  echo "Installed PixCape-${TARGET}.cape to $CAPE_DEST"
fi

echo ""
echo "Tip: On macOS you can also use PixCape.app directly without Mousecape (`open ./PixCape.app`)."
