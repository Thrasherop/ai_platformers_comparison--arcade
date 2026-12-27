# GNOMON: status, known issues, backlog
*Last updated: 2026-09-23 (Book II complete: N1–N5).*

## Done
- **Six hours** (Dawn → Night), plus the title screen, level-select ("Choose an hour"), pause
  menu, and the epilogue. Saves go to `user://gnomon_save.cfg`: unlocked hours, best time and falls
  per hour, and Stray Minutes.
- **All six pass the route-bot** (`--bot=all`, about 45 s headless). Required-cast success windows
  are 267–650 ms, except the Dawn finale's early rising casts (about 100 ms, but a Jump+Cast chord
  thanks to the cast buffer).
- **The whole game was played by hand** with the keyboard via computer-use. The new sections (the
  Needles, the drying yard, the swinging mirror, the spiral well) were re-played after being added.
  One bypass under the latency exception: the Noon ferry dismount. The report is in DESIGN.md §8.
- **Book II, N1 "The Undercroft"** (level index 6, `play.bat 6`): four rooms that use only
  existing rules. It's built on `NoonBase` (`scripts/levels/noon_base.gd`) and the new Beam
  `occlude` flag. The bot passes, with windows of 350–450 ms, and its route also collects N1's
  Stray Minute. How it differs from the spec, and why: NOON_PUZZLES.md, "N1 as built".
  Level select lists Book II under its own heading. Finishing Night still plays the epilogue, and
  a finished Night unlocks N1 (older saves included).
- **Book II, N2–N5** (level indices 7–10; `play.bat 7` … `play.bat 10`), built harder than the
  spec: no rule plaques past each teach room, more layers, and traps that R undoes. Details are
  in NOON_PUZZLES.md ("as built" under each level; §7 maps the systems to the code). New systems
  are Noon Marks, Mechanisms (gates, lifts, shutters, water), floats, sun-fed mirrors, sheet
  beams and checkpoint puzzle snapshots. The bot proves every solution; it also demonstrates each
  designed trap and its reset, and checks the bypasses found while building (sprinting the
  Pantograph's decoy lane, jumpable gaps, beam coverage).
- **Assets:**
  - Blender models: `tools/blender_assets.py` → `assets/models/*.glb`.
  - Synthesized audio: `tools/synth_audio.py` → `assets/audio/*.wav`.
  - Generative music (`autoload/music.gd`).

## Not verified / known issues
- **None of Book II has been played by hand** (N1–N5). Solvability, traps and bypasses are
  bot-verified, and every decision point was checked in in-play screenshots
  (`--bot=N --shots=DIR`). Difficulty and readability still need human eyes. Watch especially:
  whether the Flicker (N3) and the Vessels (N4) are findable without hints, and whether the
  Clepsydra's west-wall gauge reads from inside the column.
- **N1 has not been played by hand.** It was checked with the bot, probes, and in-play
  screenshots of every decision point (`--bot=6 --shots=DIR`). Hand play (computer-use) was
  declined in the build session. Watch for: whether players find the drop ring in room C without
  tilting the camera down (the gold thread is meant to cover this), and whether the closet plaque
  gives the room away too early.
- **Stray Minutes** (one per hour): none has been collected by hand or by the bot, so some may be
  unreachable. Next step: add bot routes for them, or move them.
- **The Escape key** couldn't be tested (the input tool doesn't deliver it). **P** pauses and
  resumes correctly, and Esc is bound to the same action.
- **Total length:** the hand playthrough took about 21 min before the added sections, retries
  included. The first-time estimate is 30–40 min, but no fresh human has timed it.
- **Audio** was never heard during development: mix levels, the music, and the ambience balance are
  untested by ear.
- **Export templates aren't installed**, so there's no standalone `.exe` yet. Also **no git repo**.
- The gnomon reads as a thin sliver from the side (the blade is thin); consider a thicker blade or
  a rim light.
- Camera: no auto-follow, so players must turn it manually in winding sections. Sheets dissolve
  with a Bayer dither near the camera, which is intentional but a bit "screen-door".
- There is no settings menu (mouse sensitivity and invert-Y exist in `Game` but have no UI), and
  no rebinding.
- Night-tower lamps have no `shadow_range` cap, so a diagonal cast can skip one tower stage. It's
  been left in as an emergent shortcut, but cap it if it undermines a puzzle.
- The noon cistern piazza is still quite bright; `E.sun_energy` has already been lowered once.

## Backlog (rough priority)
1. **Hand-play Book II** and tune what's too hard or too easy. N1 was judged "super easy" by
   its first player; consider hardening it to match N2–N5.
2. `git init`, plus a `.gitignore` for `.godot/`.
3. Bot routes for the Stray Minutes.
4. A settings menu: sensitivity, invert Y, volume sliders (buses: split Music, SFX and Ambience).
5. Install export templates and add an export preset (Windows).
6. Accessibility: an optional assist mode (a wider shadow, `SHADOW_WIDTH` 0.3 → 0.6, and slower
   moving lights). A colorblind check on the ring colors (gold / grey / red / blue-grey).
7. Visual polish: the gnomon's side silhouette, cloud shade shafts over gaps, better water.

## Lessons learned (read before designing)
- **The bot proves possibility; only hand play proves fairness.** Most real fixes came from
  playing:
  - sheets hiding the player from the camera
  - a hidden "cast late, not early" constraint
  - checkpoints placed off the landing line
  - a glint refill exploit after teleports
  - light passing through the spiral
  - a respawn that faced into the checkpoint stone
- **The "valid shadow" window lies.** Measure **true success** (`verify`) for every non-trivial
  cast.
- **High sun weakens Cast.** Above ~30°, a standing cast is shorter than a running jump, so
  high-sun spaces need momentum or other lights.
- **Mid-air arrivals** vary by about ±1 m in height with timing. Glints need rows or columns, not
  points.
- **Anything invisible that changes the rules** (cloud shade over a gap, light passing through
  gaps) needs explicit UI feedback. That's why the eclipse pip and the direction line exist.
- **A ring the camera can't see is no feedback.** A drop through a small grate hides its ring
  behind the floor from every normal camera angle. Make holes wide, or light only the spot that
  matters.
- **Under a horizontal sheet, a lower lane is hidden by a higher one** at the same x: in front,
  it hides your shadow from the wall; behind, it hides you from the light. Climbs across lanes
  must be grating.
- **Put a shutter's sun probe where the closing edge covers it first**, or a sprinter outruns
  the dying beam.
- **Check what a mechanism's travel covers.** A shutter sliding open once shaded the very
  skylight that held it open.
- **Cast keeps horizontal speed.** A drop through paper then drifts about 3 m if the player cast
  while running. Measure it with `run_jump_cast` + `verify`, and make the landing long in the
  direction of travel.
- **Deterministic time** (`level_time`) for every moving thing is what makes rewind-based QA
  possible. Don't break it.
