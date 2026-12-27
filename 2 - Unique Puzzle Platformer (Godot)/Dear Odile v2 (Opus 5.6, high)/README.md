# Dear Odile,

A 3D precision platformer. You are the comma after the salutation of a letter nobody has managed to finish.

**Play:** run `build/DearOdile.exe` (keep `DearOdile.pck` beside it). Or open the folder in Godot 4.7 and press F5.

| | Keyboard and mouse | Gamepad |
|---|---|---|
| Move / look | WASD / mouse or arrows | Sticks |
| Jump | Space or Ctrl | A |
| **Keep** (hold; let go at the top) | Left mouse, Shift or E | X, RB or RT |
| Retry / pause / fullscreen | R / Esc / F11 | Back / Start |

Settings has game speed (100% down to 70%) and endless ink if you want it gentler.

**Tools** (Git Bash): `tools/check.sh` loads every script and level; `tools/swarm.sh <level>` lets a headless swarm prove every
hop; `tools/hops.sh "5:23"` proves one hop; `tools/human.sh "5:23"` tries it as a plain player would; `tools/bench.sh` measures how high a line throws you; `tools/build.sh` rebuilds the exe. Design notes are in `DESIGN.md`.
