#!/bin/bash
# how high a line throws you, by fall and by where you let go. The top must always win.
cd "$(dirname "$0")/.."; timeout 60 "${GODOT:-godot}" --path . --headless --audio-driver Dummy --fixed-fps 120 res://tools/bench.tscn 2>&1 | grep -vE "^Godot|^$"
