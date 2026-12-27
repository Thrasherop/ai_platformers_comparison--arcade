#!/bin/bash
# usage: tools/g.sh <seconds> <godot args...>   output to stdout
T=$1; shift
timeout $T "${GODOT:-godot}" --path . "$@" 2>&1 | cat
