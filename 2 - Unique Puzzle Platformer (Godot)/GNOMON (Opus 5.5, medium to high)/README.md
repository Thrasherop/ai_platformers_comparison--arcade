# GNOMON
*Wherever your shadow falls, you may follow.*

A 3D precision platformer made in Godot 4.7. You play the gnomon of a sundial, the bronze blade
that casts the shadow. Last night's storm blew it off the town's Great Dial, and it walks home over
one day, dawn to midnight. It travels by **Cast**: teleporting into its own shadow. The design
document is in [DESIGN.md](DESIGN.md).

## Run
Double-click **`play.bat`**, or run `play.bat 3` to start at hour 3 (`play.bat 6` starts Book II).
From a terminal:
```
godot --path .                  # title screen
godot --path . -- --level=3     # jump straight to an hour (0 = Dawn ... 5 = Night, 6-10 = Book II)
```
Export templates are not installed, so the game currently runs through the Godot runtime.
Installing templates is enough to export a standalone build.

## Controls
| | Keyboard / mouse | Gamepad |
|---|---|---|
| Move | WASD | Left stick |
| Jump (hold = higher) | Space | A |
| **Cast** | Shift, J, K or Right Mouse | X, RB, RT |
| Camera | Mouse or arrow keys, C to recenter | Right stick |
| Retry from hour-stone | R | Back |
| Pause | Esc or P | Start |

Tip: pressing **Jump and Cast together** casts on the first frame the shadow becomes valid, so you
keep rising after arrival.

## The hours
I Dawn (The Ridge) · II Morning (The Laundry Terraces) · III Noon (The Cistern) ·
IV Afternoon (Cloudbreak Aqueduct) · V Dusk (The Long Shadow) · VI Night (Lantern Night &
the Bell Tower), then an epilogue at the next dawn. Each hour hides one optional *Stray Minute*.

**Book II: The Water Clock** (noon puzzles): I · The Undercroft, II · The Meridian Hall,
III · The Mirror Cellars, IV · The Sluices, V · The Clepsydra. Finish Night to unlock it, or pick
it from "Choose an hour". These are thinking puzzles: if a room seems stuck, R restores it.

## Developer docs
[CLAUDE.md](CLAUDE.md) is the entry point. Then:
- [docs/MECHANICS.md](docs/MECHANICS.md): the rules and numbers.
- [docs/LEVEL_BUILDING.md](docs/LEVEL_BUILDING.md): the level DSL and the bot.
- [docs/PUZZLE_DESIGN.md](docs/PUZZLE_DESIGN.md): the next phase.
- [docs/STATUS.md](docs/STATUS.md): what's done, known issues, backlog.

## Project layout
- `scripts/player.gd`: kinematic controller (coyote time, jump buffer, variable jump, Cast).
- `scripts/light_system.gd`: which light owns your shadow, occlusion, and 5-ray "wide shadow" projection.
- `scripts/level_base.gd`: environment per hour plus the level-building DSL.
- `scripts/levels/`: the six hours, title, and ending. Most platforms are placed by *computing*
  where the light throws the shadow (`shadow_land`, `lamp_land`, `beam_land`).
- `scripts/qa/route_bot.gd`: headless route-bot (below).
- `tools/blender_assets.py`: procedural Blender models (gnomon, dials, lantern, cypress, lamppost).
- `tools/synth_audio.py`: every sound, synthesized with numpy. Music is generative (`scripts/autoload/music.gd`).

## QA
```
godot --headless --fixed-fps 120 --path . -- --bot=all          # play every level's route
godot --headless --fixed-fps 120 --path . -- --bot=2 --verbose  # one level, with cast diagnostics
```
The bot drives the real player physics. For each timed cast it snapshots the whole state, dry-runs
the jump, rewinds, and replays every other frame. That measures the **true success window** in
milliseconds (a cast that actually lands), not just the frames where the shadow happens to look
valid. Other debug flags: `--cp=N` (start at hour-stone N), `--probe=x,y,z` (print the shadow result
at a point), `--shot=file.png --tp=x,y,z --yaw= --pitch=` (screenshot). Played sessions write an
event log (casts, deaths, glints, with positions) to `user://playtest.log`.
