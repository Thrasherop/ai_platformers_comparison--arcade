#!/bin/bash
# usage: tools/shot.sh "<args>" ["<args>" ...]    one run per argument, in parallel; check first
# Invisible: runs a copy whose window is off-screen, never takes focus, is silent, and leaves the pointer alone.
cd "$(dirname "$0")/.."; O=$(tools/check.sh); echo "$O" | grep -q "bad=0" || { echo "$O"; exit 1; }
C="$TEMP/dear_odile_shots"; mkdir -p "$C"; cp -ru .godot assets shaders "$C/"; rm -rf "$C/src"; cp -r src main.tscn project.godot "$C/"
printf '[display]\nwindow/size/no_focus=true\nwindow/size/borderless=true\nwindow/size/initial_position_type=0\nwindow/size/initial_position=Vector2i(-6000, -6000)\nwindow/size/window_width_override=1280\nwindow/size/window_height_override=720\n' > "$C/override.cfg"
for a in "$@"; do timeout ${T:-30} "${GODOT:-godot}" --path "$(cygpath -w "$C")" --audio-driver Dummy --position -6000,-6000 -- win=1 $a 2>&1 | grep -A2 -E "SCRIPT ERROR|SHADER ERROR|shader" | head -8 & done; wait
