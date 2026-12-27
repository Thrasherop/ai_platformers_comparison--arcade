# GNOMON: mechanics reference

The source of truth for how the game works. Numbers are the values in code. Update this doc when
you change them.

---

## 1. The player (`scripts/player.gd`)

The player is a `CharacterBody3D` whose origin is at the feet. The collision capsule has radius 0.3
and height 1.1. Its **center** is `feet + 0.55` and every shadow ray starts from there. Physics runs
at **120 Hz**.

| Movement | Value |
|---|---|
| Run speed | 7.0 m/s (camera-relative input) |
| Ground accel / decel | 70 / 90 m/s² |
| Air accel / decel | 42 / 16 m/s²; extra speed above 7 m/s is kept in the air while you push the same way |
| Jump | 2.0 m full height, v₀ = 11.31 m/s, apex at 0.353 s |
| Gravity | 32 rising, 48 falling, terminal 24 m/s |
| Variable jump | releasing Jump while rising multiplies vy by 0.45; the minimum hop is ≈0.4 m |
| Coyote / jump buffer | 0.11 s / 0.13 s |
| Awning bounce | landing on a `bouncy` cloth: vy = 12 (≈2.25 m), or 16.5 (≈4.25 m) if Jump is held or buffered |

Useful derived numbers:
- Running-jump reach on flat ground is ≈4.5 m. With a drop of Δ it's `7 × (0.353 + √(2(2+Δ)/48))`.
- Hop height for a hold time *t*: `y(t) + (0.45·v(t))²/64`, where `y = 11.31t − 16t²` and
  `v = 11.31 − 32t`. Examples: hold 0.06 s ≈ 0.9 m apex, 0.10 s ≈ 1.2 m, full hold = 2.0 m.

### Death & respawn
You die by touching a body in group `hazard` (gloom, water pools, canals), falling below the level's
`kill_y`, or pressing **R**. You respawn after 0.42 s at the active hour-stone, beside the stone
(never behind it), with charge restored. Glints reset and `LevelBase.reset_dynamic()` runs.

---

## 2. Cast: the core mechanic

**Press Cast → you teleport to where your shadow lands.**

### 2.1 Which light owns your shadow (`LightSystem.dominant_light`)
Every physics tick, all light sources that currently light the player are compared. **The strongest
one wins.**

| Source | Strength | "Lights you" when… |
|---|---|---|
| **Beam** (mirror light, `props/beam.gd`) | `strength` (default 2.0) | the player's center is inside the beam cylinder. There is no occlusion test. |
| **Lamp** (`props/lamp.gd`) | `energy × (1 − d/range)` | within `light_range`, `lit`, inside its optional `zone` AABB, inside its cone if it sweeps, and a ray to the bulb isn't blocked |
| **Sun** (directional) | `sun_strength` (1.0; the night moon is 0.35) | a ray toward the sun (400 m) isn't blocked |

Occlusion rays use `LIGHT_MASK = world | cloud`. **Cloth, paper and grates do not block light.**
With no light at all, there is no shadow and Cast is impossible. The HUD pip shows "eclipsed".

The shadow direction is the direction the light *travels*:
- Sun: `sun_dir` (set by elevation/azimuth; azimuth 0 means shadows point toward −Z).
- Lamp: `normalize(center − bulb)`, so shadows point radially away. A lamp below you sends your
  shadow up.
- Beam: the beam's `dir`, which can swing or rotate.

### 2.2 Where the shadow lands (`LightSystem.project` / `_classify`)
A ray goes from the center along the light direction for up to **42 m** (or the light's
`shadow_range`, e.g. the Noon Sun Well beam uses 4.5 m). It uses `SHADOW_MASK = world | cloth |
hazard`, so **rays pass through grates and clouds**. The first hit is classified:

| Hit | Result |
|---|---|
| body in group `hazard` | **invalid, marked red** |
| **cloth**, horizontal (|n.y| > 0.6) | valid. If the light goes up, you arrive **on top** (+0.06). If down, you arrive **below** it (drop through an awning). |
| **cloth**, vertical | valid. You arrive on the **far side**: `hit + flat_dir × 0.6`, feet at hit height − 0.55. You're usually in mid-air. |
| world surface with n.y ≥ 0.6 (a floor) | valid. You arrive at hit + 0.03. The kind is `near` (invalid) if it's closer than **0.9 m** to your feet. |
| anything else (wall, ceiling) | invalid (`wall`) |
| nothing within range | `none`. No ring is drawn; a faint dotted line shows the light's direction. |

**Fit check:** a capsule must fit at the arrival point. The code tries lifts of 0, 0.18 and 0.4 m;
if none fit the result is `blocked`.

**Wide shadow (forgiveness):** if the center ray is invalid, four offset rays (±0.3 m perpendicular
to the light) are tried, and the first valid one is used. Grazing a platform edge still counts.

### 2.3 The cast itself (`Player._do_cast`)
A cast needs **charge**, cooldown ≤ 0, and a valid shadow. On cast:
- Position = arrival.
- **Horizontal velocity is preserved**, and `vy = max(vy, 0)`: falling is cancelled, rising is kept.
- 0.1 s of hang time at 25 % gravity.
- `charge = false`, cooldown 0.22 s, and `chain += 1` (the music plays a rising note per chain step).

The input is **buffered for 0.08 s**: a press fires on the first valid frame inside that window.
Pressing **Jump + Cast together** therefore casts on the first frame your rising shadow touches the
target, and you keep rising. That's the "rising cast" technique. An expired press plays the deny
click.

### 2.4 Charge
- Refilled by **standing on a floor** once the cooldown has expired. Ground casts can chain every
  0.22 s.
- Refilled by a **Glint** (a floating sunlight mote, radius 0.65 by default). It's only consumed if
  you're empty, and respawns after 2.4 s. The refill checks your *real* distance, which closes a
  stale-overlap exploit after teleports. A refill does **not** skip the cast cooldown.

### 2.5 Geometry cheat-sheet (sun)
A shadow cast from center height *h* onto a plane Δ below your feet lands
`(0.55 + lift + Δ) / tan(elevation)` metres away, horizontally along the sun's direction.

| Elevation | Standing on flat ground | From a full-jump apex (same height) | Per 1 m of drop |
|---|---|---|---|
| 3.5° (late dusk) | 9.0 m | 41.7 m | +16.4 m |
| 5° | 6.3 m | 29.1 m | +11.4 m |
| 14° (dawn) | 2.2 m | 10.2 m | +4.0 m |
| 24° | 1.2 m | 5.7 m | +2.2 m |
| 32° (morning) | 0.88 m (= `near`, invalid) | 4.1 m | +1.6 m |
| 40° (afternoon) | 0.66 m (invalid) | 3.0 m | +1.2 m |
| 86° (noon) | ≈0 (invalid) | ≈0.2 m | ≈0.07 m |

Design consequence: **above ~30° a standing cast reaches less far than a running jump**, so high-sun
levels need momentum (run → jump → cast) or other light sources.

---

## 3. Surfaces and objects

| Thing | Layer / group | Player collides? | Blocks light? | Catches shadow? | Notes |
|---|---|---|---|---|---|
| World block / pillar | world (1) | yes | yes | yes (floor if n.y ≥ 0.6) | `block()`, `pillar()`, `ramp()` |
| Cloth / paper (`cloth`, `canopy`) | cloth (4), group `cloth` | yes | **no** | yes → arrive on the far side | Dithers out between camera and player (`occl_dist` global shader param) |
| Awning (`awning` in L2) | cloth + group `bouncy` | yes (bounces) | no | yes (drop-through from above) | |
| Grate | grate (8) | yes | no | **no** (the ray passes through) | Stand on it and your shadow goes to the floor below |
| Gloom / water / canal | hazard (32), group `hazard` | yes = death | yes | yes = red/invalid | |
| Cloud | cloud (16) | no | **yes** | no | Moving shade; `cloud_over()` in L4 places shade on a target |
| Glint / checkpoint / goal / minute / plaque / hint | trigger (64) | no | no | no | Areas |

### Moving things (`props/mover.gd`)
A `Mover` is an `AnimatableBody3D` positioned purely from `level_time`:
- `pingpong`: through the points, with smoothstep easing and `pause` at the ends.
- `loop`: a closed path.
- `orbit`: a horizontal circle.
- `wheel`: a vertical circle that stays level (gondolas).
- `spin`: rotation.

Pass a `motion` dictionary to `block`, `cloth`, `grate` or `gloom`, e.g.
`{"points": [Vector3(-2,0,0), Vector3(2,0,0)], "period": 4.0, "pause": 0.2, "phase": 0.0}`.

### Lights as objects
- **Lamp:** `lamp(pos, range, energy, opts)`. Options:
  - `swing_amp/period/axis/len/phase`: a pendulum.
  - `sweep_speed` + `cone_deg`: a rotating spotlight (lighthouse). It only lights you inside its
    horizontal cone.
  - `zone`: an AABB that limits where it has gameplay effect.
  - `lit`: toggles it on or off.
  - `visual`: `lantern`, `beacon` or `none`.
  - A lamp parented to a `Mover` moves with it (the lamplighter's cart in Night).
- **Beam:** `beam(origin, dir, length, radius, show_mirror, sweep)`. Properties:
  - `strength`: default 2, so it beats the sun.
  - `sweep_speed`: rad/s around +Y; add `sweep_arc` to swing back and forth instead of turning fully.
  - `shadow_range`: caps how far its shadow reaches.
  - `occlude` (Book II; default off): a point is lit only if nothing on `LIGHT_MASK` lies between
    it and the mirror's plane, and the visible shaft ends at the first stone it meets. Grates and
    paper still let it through.
  - `active`.
- **Dusk sun:** elevation is a function of the player's z (`elev_at`), updated in `tick()`.

---

## 4. Feedback and UI
- **Shadow marker** (`scripts/shadow_marker.gd`): a silhouette decal projected along the light,
  plus a landing ring. The ring is **gold** when valid with charge, **blue-grey** when valid with no
  charge, **grey** when invalid, and **red** over a hazard. A dotted line runs from the gnomon to
  the shadow (it's shown alone when the shadow hits nothing).
- On **flat paper**, the ring is drawn on the paper, on the side the shadow comes from. From
  above, that means "you'll drop through here"; from below, "you'll come up here". The arrival
  point itself is hidden behind the paper.
- When a valid shadow lies **more than 2.5 m below your feet** (through a grate), the dotted line
  shows from the gnomon down, because the ring is usually out of frame.
- **Noon Marks** (Book II, `props/mark.gd`) are pressed by the shadow's **centre ray**, which
  must land in the mark's thin box, at least 0.9 m from your feet, and not on water. Grey
  (invalid) shadows count. Latch marks fill in 0.3 s (draining at 1/s) and stay on; held marks
  stay on only while touched (0.15 s grace). Radio groups un-latch each other, and `sun_only`
  marks ignore beams. **Mechanisms** move bodies between named states from `level_time`. Water
  is a hazard body that a mechanism raises. A float's deck = max(water + 0.3, rest). A
  `needs_sun` beam shines only after its probe has seen the sky for `warm` s. Hour-stones
  snapshot all of it, and respawning restores it.
- Layer 128 (`L_CAMERA`) holds invisible walls only the camera collides with.
- **HUD pip** (bottom center): a filled sun when you have charge, a hollow ring when spent, and an
  **eclipsed** disc when you're unlit.
- **Hour-stones** (checkpoints): 3 m trigger radius. Respawning activates the latest one.
- **Plaques** (inscriptions) and `hint_zone` (one-shot tutorial text).
- **Music** (`autoload/music.gd`): generative modal music per hour. Each cast plays a note that
  rises with the chain.

## 5. Camera (`scripts/camera_rig.gd`)
An orbit camera: mouse, right stick or arrow keys; C recenters; distance 7–7.5 m. The spring arm
collides with the world only. It follows fast horizontally and softly vertically, and swoops after a
cast. Mouse deltas over 180 px are ignored (to swallow the mouse-capture warp).
