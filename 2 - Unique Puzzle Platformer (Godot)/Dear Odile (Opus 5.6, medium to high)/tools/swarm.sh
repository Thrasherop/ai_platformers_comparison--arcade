#!/bin/bash
# usage: tools/swarm.sh <level> [shards] [n] [timeout]   every hop, sharded over processes
cd "$(dirname "$0")/.."; G="${GODOT:-../../.godot-engine/godot.exe}"; [ -f "$G" ] || G=$(command -v godot)
tools/check.sh | tee /dev/stderr | grep -q "bad=0" || exit 1
L=$1; S=${2:-6}; N=${3:-120}; T=${4:-100}
for k in $(seq 0 $((S-1))); do
 timeout $T "$G" --path . --headless --fixed-fps 120 res://swarm.tscn -- level=$L shard=$k shards=$S n=$N 2>&1 | grep -E "^L[0-9]|SCRIPT ERROR|at: |DONE" | grep -v "core/\|~" &
done; wait
