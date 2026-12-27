# GNOMON: building levels

Levels are GDScript classes that extend `LevelBase` (`scripts/level_base.gd`). They build every
node from code in `build()`. The existing levels are good templates:

| Level | Good example of |
|---|---|
| `l1_dawn.gd` | `shadow_land` placement, a rising-cast chain, route with `verify` |
| `l2_morning.gd` | cloth sheets, moving sheets, awnings, a chain through several sheets |
| `l3_noon.gd` | cistern ceiling with skylights, `beam_land`, a ferry (`Mover`), a swinging mirror, spiral canopies |
| `l4_afternoon.gd` | clouds placed via `cloud_over`, gondola wheel, run-jump-cast route |
| `l5_dusk.gd` | **data-driven step list** plus automatic "not jumpable" checks, sun driven by position |
| `l6_night.gd` | `lamp_land`, lamp on a Mover, lighthouse zone, lamp-under-grate climbing |
| `n2_meridian.gd` … `n5_clepsydra.gd` | marks, gates, lifts, shutters, water, floats; traps proven with `respawn`; bypass checks in the route |
| `n1_undercroft.gd` | **Book II template**: `NoonBase` rooms in local frames, occluding mirror beams, build-time design checks, a route that asserts each lesson and collects the minute |

## 1. Skeleton of a new level
```gdscript
extends LevelBase
var R := {}   # remember bodies and points for route()

func setup() -> void:            # environment numbers only (runs before build)
	music_mode = "dawn"          # key in autoload/music.gd MODES
	kill_y = -30.0
	E.sun_elev = 20.0; E.sun_az = 0.0
	E.sun_color = Color(1, .8, .6); E.sky_top = Color(.3, .4, .7)   # etc. (see LevelBase.E)

func build() -> void:
	R.A = block(Vector3(0, 0, -4), Vector3(8, 10, 16), "tile")   # TOP-centre, size
	spawn(Vector3(0, 0, 2), 0)
	var edge := Vector3(0, 0, -11.6)
	var p := shadow_land(edge, -3.0)              # where a standing shadow lands at y=-3
	R.B = block(Vector3(p.x, -3, p.z - 2), Vector3(6, 10, 8), "tile")
	R.e1 = edge
	checkpoint(Vector3(2, -3, p.z - 1), 0)
	goal(Vector3(p.x, -3, p.z - 4))

func route() -> Array:            # the bot's walkthrough (required)
	return [["goto", R.e1], ["cast", R.B], ["expect_cp", 0],
		["goto", goal_node.global_position + Vector3(0, 0, 2.7), 0.3], ["expect_goal"]]
```
Register the level in `scripts/autoload/game.gd` → `LEVELS`, with its numeral, hour, place and
motto. The route-bot picks it up by index.

## 2. Builder API (all in `LevelBase`)
**Geometry**
- `block(top, size, style, rot_y, motion)`: a box whose **top face** is centered at `top`.
- `pillar(top, radius, height, style, sides)`
- `ramp(a, b, width, style)`
- `grate(top, size, motion)`
- `gloom(top, size, motion)`: a hazard.
- `cloth(center, size(w,h,thick), color, rot, motion, stripes, stripe_color)`: a vertical sheet by
  default.
- `canopy(top, w, d, color, motion)`: a horizontal paper surface.

Styles: `rock stone stucco plaster terracotta wood marble slate moss tile ochre rose sky cobble dark
brass iron`. The world shader paints a colored lip at the top edge via the `top_y` instance
parameter, which makes edges readable.

**Gameplay objects**
- `spawn(pos, yaw_deg)`
- `checkpoint(pos, yaw_deg)`: indices are assigned in call order.
- `goal(pos)`
- `glint(pos, radius)`
- `minute(pos)`: an optional collectible.
- `plaque(pos, text, radius, wall_yaw)`
- `hint_zone(pos, radius, text, dur)`
- `lamp(pos, range, energy, opts)`
- `beam(origin, dir, length, radius, show_mirror, sweep)`
- `cloud(pos, size, vx, wrap_min, wrap_max)`

**Decoration (no collision)**
- `deco_box`, `house`, `tree`, `bougainvillea`, `pot`, `model(path…)`
- `sea`, `water_strip`, `hills`
- `tower_landmark`: put the bell tower on the horizon of every level; it's the goal of the story.

**Environment**
- The `E` dictionary in `setup()`: sun, sky, fog, volumetric fog, exposure.
- `set_sun_angles(elev, az)` at runtime.
- `tick(delta)`: a per-physics-frame hook.
- `reset_dynamic()`: called on respawn. Use it to reset puzzle state (see PUZZLE_DESIGN.md).

## 3. Placement math: compute, don't eyeball
- `shadow_land(feet, target_y, lift)`: the sun shadow of a player standing at `feet`, raised by
  `lift` (jump height), on the plane `y = target_y`.
- `beam_land(feet, dir, target_y, lift)` (L3): the same for an arbitrary direction.
- `lamp_land(feet, lamp_pos, target_y, lift)` (L6): the shadow from a point light.

Patterns:
- **Stand-cast step:** `p = shadow_land(edge, y2)`. Put the next platform so `p` is ~1/3 in from
  its front edge. Remember the edge point as the route's stand spot.
- **Jump-cast step:** use `lift` ≈ 1.2–1.5, the middle of the jump, so both the rising and falling
  windows exist.
- **Make sure it isn't jumpable:** `gap > 7 × (0.353 + √(2(2+Δ)/48)) + 0.3`. `l5_dusk.gd` checks
  this automatically and warns. Copy that check.
- **Mid-air arrivals** (cloth, rising casts): put glints where the body will pass. Use rows or
  columns, because arrival height varies by ±1 m with timing.
- **Checkpoints:** put them where players *land* (≤3 m trigger radius), not off to the side.
- **Moving targets:** drive them from `level_time` via `motion`. Never animate with tweens or
  `_process` deltas, or the bot's rewind breaks.

## 4. The route-bot (`scripts/qa/route_bot.gd`)
`godot.exe --headless --fixed-fps 120 --path . -- --bot=N [--verbose] [--trace]`

The bot plays `route()` through the real player physics. Each step is `[op, …]`:

| Op | Meaning |
|---|---|
| `["goto", pos, tol]` | walk to a point (world-space XZ) |
| `["cast", target]` | settle, assert the shadow is on `target`, then cast and land |
| `["jump_cast", target, {opts}]` | jump from standing, cast in the valid window |
| `["run_jump_cast", target, {move, runup,…}]` | run for `runup` s, jump, cast |
| `["air_cast", target, {opts}]` | already airborne (chains), cast when valid |
| `["wait_cast", target, timeout, {track:[a,b]} or {stand_x:true}]` | stand (optionally tracking a moving midpoint) until the shadow is on target, then cast |
| `["hold", {move, jump, t}]` | hold inputs for t seconds, then land |
| `["wait_until_z", z, timeout]` | e.g. ride a ferry |
| `["expect_cp", i]` / `["expect_goal"]` / `["expect_floor", body]` | assertions (`expect_cp` walks to the stone first) |
| `["tp", pos]` / `["wait", s]` / `["land"]` | utilities |
| `["point", mark, timeout]` | stand still until the mark is latched (or held on) |
| `["jump_press", mark, {hold}]` | a standing jump; the mark must come on during it |
| `["expect_mark", mark, bool]` / `["expect_state", mech, state]` | assertions |
| `["wait_state", mech, state or level, timeout]` | wait until the mechanism settles there (a continuous water level: a number) |
| `["walk_hold", [waypoints], beam_or_mark]` | walk; fail if the beam goes dark or the held mark lets go |
| `["respawn"]` | press R (not counted as a death): use it to prove a trap and its reset |
| `["hold", {move, move_t, jump, t}]` | `move_t` limits how long `move` is held (a controlled hop) |
| `["expect_light", kind]` | assert who owns the shadow while standing here: `sun`, `beam`, `lamp`, `none`. Use it to pin down each lesson ("here you're in the beam"; "here it's dark") |
| `["expect_minute"]` | every Stray Minute has been collected (route the optional minute to prove it's reachable) |
| `["shot", name, {jump, at, yaw, pitch}]` | windowed runs with `--shots=DIR` only: save the player's view, optionally mid-jump. N1 marks these as `"#shot"` and drops them unless `--shots` is given |

**Targets** can be a body (the shadow's collider must match), an **Array** of bodies (any of them),
the string `"sheets"` (any cloth), or a `Vector3` with a radius.

Timed-cast options:

| Option | Meaning |
|---|---|
| `hold` | jump-hold seconds |
| `move` | Vector2 input |
| `runup` | seconds of running before the jump |
| `pick` | `early`, `middle`, `late` or `highest` (highest arrival) |
| `minspeed` | require horizontal speed |
| `retry` | attempts, waiting 0.1 s between them (for moving things) |
| `no_land` | return right after casting (for chains) |
| **`verify: body`** | replay every 2nd frame and report the **TRUE success window** (ms). Use this on every non-trivial cast. |

Keep success windows at **≥ ~120 ms** for required casts, unless the cast buffer makes them a chord
press (like the Dawn rising casts).

## 5. Workflow for a new level
1. Sketch the beats on paper: one new idea, then 2–3 escalations, then a combination with earlier
   ideas.
2. Build with computed placement. Add `route()` as you go.
3. Run `--bot=N --verbose` until it's green. Use `--trace` or `--probe` to debug a shadow.
4. Take screenshots with `--shot` for the look.
5. **Play it by hand** (computer-use or yourself). The bot proves it's possible; only play shows
   readability problems. Most of the real fixes in this project came from hand play:
   - camera occlusion
   - hidden timing constraints
   - checkpoints players miss
   - exploits
6. Run `--bot=all` before finishing.
