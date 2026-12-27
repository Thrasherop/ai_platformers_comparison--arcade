#!/bin/bash
# usage: tools/g.sh <seconds> <godot args...>   output to stdout
T=$1; shift
G="${GODOT:-$(dirname "$0")/../../../.godot-engine/godot.exe}"; [ -f "$G" ] || G=$(command -v godot)
timeout $T "$G" --path . "$@" 2>&1 | cat
