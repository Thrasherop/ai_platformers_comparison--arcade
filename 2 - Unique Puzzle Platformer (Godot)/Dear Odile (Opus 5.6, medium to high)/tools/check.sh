#!/bin/bash
# fast parse check; rescans only when a class_name or asset is unknown
cd "$(dirname "$0")/.."; G="${GODOT:-../../.godot-engine/godot.exe}"; [ -f "$G" ] || G=$(command -v godot)
C=.godot/global_script_class_cache.cfg; need=0
for n in $(grep -h "^class_name" src/*.gd | awk '{print $2}' | tr -d '\r'); do grep -q "\"$n\"" $C 2>/dev/null || need=1; done
[ -n "$(find assets shaders -newer $C 2>/dev/null | grep -v '\.import$' | head -1)" ] && need=1
[ $need = 1 ] && { timeout 60 "$G" --path . --headless --import >/dev/null 2>&1; touch $C; }
timeout 25 "$G" --path . --headless res://check.tscn 2>&1 | grep -E "SCRIPT ERROR|at: GDScript|BAD|CHECK" | sort -u | head -30
