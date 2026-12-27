# Please Leave a Gap

A Godot 3D puzzle platformer about walking a drawing into existence. Five bespoke rooms replace the previous sequence of repeated rooftop courses.

**Play:** double-click `build/PleaseLeaveAGap.exe`, keeping `PleaseLeaveAGap.pck` beside it. No installation or connection is needed. To edit, open `project.godot` with Godot 4.7.2 and press F5.

## Five requests

| Room | What you must reason about |
|---|---|
| The Weight of a Detour | The mass and distance of the entire drawing rotate a gantry. Useful ink need not be on your walking route. |
| The Floor You Must Erase | A courier needs temporary support. Replacing the first bridge removes that support and changes the room. |
| The Noon Archive | Record actual elevation on a terraced model. Shade two collections while preserving light for a tree. |
| The House Built Backwards | The printer follows footstep order. Step through construction to discover why an apparently correct shape fails. |
| A Bridge Drawn on a Bridge | Repair a model, then record a walk across both the permanent model and your own ink. Its enlarged copy must fit different architecture. |

Choose any room from the notebook. Each has a short request, live instruments, three optional hints, and a physical exit. The game emphasizes spatial reasoning; there is no required sequence of timed jumps. Ordinary movement, careful walking, buffered jumping, coyote time, and variable jump height remain available.

## Controls

| Input | Action |
|---|---|
| WASD / arrows | Move; while recording, directions stay aligned with the drafting grid |
| Shift | Precise walking |
| Space / J | Variable-height jump / full jump on a single press |
| E | Start recording; publish when the recording reaches gold |
| Backspace | Replace the drawing; in room 5, revise the temporary repair |
| F | Operate the room: release courier, inspect archive side view, step printer, or record repaired model |
| G | Run/pause the construction printer |
| R | Retry from the checkpoint; restart the current recording; rewind the construction printer |
| H | Reveal the next optional hint |
| Tab | World overview |
| Right mouse drag / Q / C | Orbit camera / rotate in increments |
| V | Reset the camera |
| N | Restart the room |
| Escape | Pause, music, movement settings, or room selection |

**While drawing:** walk on the workshop surface. Mint is the start, gold is the endpoint. A live map shows the projected line, architecture, and puzzle targets. The existing bridge remains solid while you plan its replacement. Publishing removes it. Recording a model includes its height; stepping off a ramp can create a bad drawing.

Optional tap-to-toggle movement uses the same speed, acceleration, and collisions as held movement. Tap a direction again to stop. It is off by default.

Published geometry, completed rooms, checkpoints, courier state, and construction progress save automatically. Unpublished drafts are disposable. The new notebook is `%APPDATA%\Godot\app_userdata\Please Leave a Gap\puzzle_notebook_v2.json`; the old version's save is preserved separately. Pause freezes physical puzzle objects.

The intended first-solve duration is 30–45 minutes, but that duration and difficulty have **not** been established by independent human playtesting. See `docs/TEST_REPORT.md` for verification and remaining limits. `docs/DESIGN.md` contains solution spoilers.

## Development

All geometry, character art, interface, and music are generated locally. No downloaded art assets are required. `scripts/puzzle_spec.gd` defines spatial constraints; `puzzle_rules.gd` computes geometry-dependent outcomes; `puzzle_world.gd` builds physical rooms; `ink_ribbon.gd` shares its rendered triangles with collision. The movement controller remains separate from puzzle logic.

Run `./tools/verify.ps1 -Godot 'C:\path\to\godot.exe'` for the automated suite and `./tools/build.ps1 -Godot 'C:\path\to\godot.exe'` to rebuild. Tests use an isolated profile and are excluded from the package. `tests/capture.gd` renders reference screenshots.

The Windows package pairs a compiled project PCK with the installed Godot executable as its runtime. Matching standalone export templates were not installed, so this package is larger than a normal release export. `build/GODOT-LICENSES.txt` provides the engine's licenses and attribution.
