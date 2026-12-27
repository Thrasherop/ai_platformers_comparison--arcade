#!/bin/bash
# engine binary + pck of the same name (no export templates needed)
cd "$(dirname "$0")/.."; G="${GODOT:-../../.godot-engine/godot.exe}"; [ -f "$G" ] || G=$(command -v godot)
mkdir -p build; touch build/.gdignore
timeout 60 "$G" --path . --headless --export-pack "Windows" build/DearOdile.pck 2>&1 | grep -iE "error|fail" | head
[ -f build/DearOdile.exe ] || cp "$G" build/DearOdile.exe
ls -la build | awk '{print $5,$9}'
