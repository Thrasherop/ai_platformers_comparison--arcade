# GNOMON: project guide for future sessions

A 3D precision platformer in **Godot 4.7.2** (Forward+, Jolt physics, GDScript). You play a
sundial's gnomon, which teleports into its own cast shadow ("Cast"). Six levels exist. They work
well as a **tutorial arc** that teaches every mechanic. **The next phase is puzzle levels** that test
the player's thinking rather than their reflexes. **Book II (noon puzzles) has begun:** N1 "The
Undercroft" to N5 "The Clepsydra" are built (level indices 6–10); docs/NOON_PUZZLES.md has the
specs and, per level, what was built differently and why.

## Read these first
| Doc | What's in it |
|---|---|
| [docs/MECHANICS.md](docs/MECHANICS.md) | Exact rules of Cast and every light/surface type, with numbers and code locations. **This is the source of truth.** |
| [docs/LEVEL_BUILDING.md](docs/LEVEL_BUILDING.md) | The level DSL, placement math, how to write a bot route, the workflow for a new level |
| [docs/PUZZLE_DESIGN.md](docs/PUZZLE_DESIGN.md) | Direction for the next phase: puzzle principles, new interactables to build, puzzle ideas |
| [docs/NOON_PUZZLES.md](docs/NOON_PUZZLES.md) | **Book II (built):** 5 noon puzzle levels, the Noon Mark / Mechanism systems, per-room layouts, solutions, bypass checks, bot routes, "as built" notes |
| [docs/STATUS.md](docs/STATUS.md) | What's done, known issues, backlog, lessons learned |
| [DESIGN.md](DESIGN.md) | The original design doc, story, and hands-on playtest report |
| [README.md](README.md) | Player-facing: how to run, controls |

## Run & test
- Play: double-click `play.bat` (or `play.bat 3` for hour 3; `play.bat 6`–`10` for Book II). From PowerShell:
  `& "..\..\.godot-engine\godot.exe" --path .`
- **Route-bot (run after every level change):**
  `godot.exe --headless --fixed-fps 120 --path . -- --bot=all` (or `--bot=2 --verbose`).
  Every level must print `PASSED`.
- In-play screenshots of a level's decision points: `godot.exe --fixed-fps 120 --path . -- --bot=6
  --shots=DIR` (windowed, not headless; routes mark shots with `["#shot", name, {jump, yaw, pitch}]`).
- Useful flags (after `--`): `--level=N`, `--cp=N` (start at hour-stone N), `--probe=x,y,z`
  (print what the shadow hits at a point), `--points` (levels print key coordinates),
  `--shot=out.png --delay=6 --tp=x,y,z --yaw=deg --pitch=deg --dist=m` (screenshot then quit).
- Playtest event log (casts, deaths, glints, positions): `%APPDATA%\Godot\app_userdata\GNOMON\playtest.log`.
- After adding assets, import once: `godot.exe --headless --path . --import`.

## Conventions and gotchas
- Book II levels extend `NoonBase` (`scripts/levels/noon_base.gd`): an 88° sun and room-local
  builders (`org` plus `slab`, `wall_x`, `wall_z`, `bars`, `paper_floor`, `mirror`, `mirror_beam`).
  Their beams use `occlude`, and build-time `design_check` / `not_jumpable` warnings must stay
  silent. Puzzle pieces (`mark`, `mech`, `gate`, `lift`, `mech_water`, `float_`,
  `sun_mirror_beam`, `sheet_beam`) are stepped in `NoonBase.tick` (subclasses must call
  `super.tick`); checkpoints snapshot them, and R restores them.
- A route key reused across rooms overwrites the earlier one (`R.mIV` bit once): name marks per
  room.
- Levels are **pure GDScript** (`scripts/levels/*.gd` extends `LevelBase`), built from code. There
  are no hand-authored `.tscn` levels. Place platforms by **computing** where light throws the
  shadow (`shadow_land`, `lamp_land`, `beam_land`), never by eyeballing.
- Everything that moves is driven by `Game.level.level_time`, not by `_process` deltas. That keeps
  the bot's snapshot/rewind deterministic. Keep it that way.
- Collision layers carry meaning: world 1, player 2, cloth 4, grate 8, cloud 16, hazard 32,
  trigger 64 (see MECHANICS.md). A new surface type is mostly a choice of layer and group.
- In bash on this machine use `py -3.11` (plain `python` is the Windows Store stub).
  Python patch scripts must open files with `encoding='utf-8'`.
- Bash heredocs containing `'` or `'''` sometimes break in this tool. Write the patch script to a
  file first, then run it.
- Screen/keyboard playtesting via computer-use: grant the app as its full exe path. Focus the game
  by clicking its **title bar** (clicking inside grabs the mouse). The tool doesn't deliver
  Escape; use **P** to pause.
- No export templates are installed, and there is no git repo yet. Suggest `git init` before large
  changes.
