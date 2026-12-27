# GNOMON Book II: Noon (five puzzle levels, design spec)

Status: **all five levels are built** (level indices 6–10: `scripts/levels/n1_undercroft.gd`,
`n2_meridian.gd`, `n3_cellars.gd`, `n4_sluices.gd`, `n5_clepsydra.gd`), and every one passes the
route-bot. The §2 systems all exist (see §7 for where). N2–N5 were built with a **harder spin**
than this spec (the first playtest found N1 "super easy"): no rule plaques after each level's
teach room, extra layers in the simpler rooms, and traps where the obvious move quietly spoils the
room (R restores it). The "as built" note at the end of each level's section records the spin
and every deviation, with the reason. Read [MECHANICS.md](MECHANICS.md) first; every rule below
either comes from there or is a new system specified in §2.

## 0. Summary

The day after the tutorial, the town's **water clock** in the cistern under the noon square has
stopped. The gnomon goes down to restart it. The plaque in L3 already sets this up: *"WE KEPT THE
WATER. THE SUN KEPT THE HOURS. NEITHER WAS LATE."* All five levels are at noon, so no other hour
is used up.

| # | Level | New idea | Rooms | The "aha"s |
|---|---|---|---|---|
| N1 | **The Undercroft** | none. Existing rules only, seen properly | 4 | Bars stop you, not your shadow. Jump *out* of a beam. To get onto a paper bridge, go under it first. |
| N2 | **The Meridian Hall** | **Noon Mark**: a brass plate your *shadow* presses. Gates and lifts. | 4 | Feet don't count, but a jump does. A grey (invalid) shadow still presses. Use a light before you destroy it. An up-beam steals your shadow, so jump out of its top. |
| N3 | **The Mirror Cellars** | Mirrors only shine while **sunlit** (shutters). **Held** marks. Sheet beams. | 4 | The light you summon steals your shadow from the switch that summoned it. Keep your shadow on brass while you walk. |
| N4 | **The Sluices** | **Water level** as a mechanism. **Floats** (rafts). | 4 | Press your own float's button by jumping on it. Water level *is* aim. Water has to go somewhere: raising one basin drains the other. |
| N5 | **The Clepsydra** | `sun_only` mark (XII) | 1 hall, 3 acts | Change lanes on the float to keep the gauge climbing. Use the beam's own shadow to put the beam out. Then read the hour with the true sun. |

**Why new items at all?** In the tutorial the player controls only their body, so the only puzzle
available is "find the path". N1 shows how far that goes and uses no new items. Real puzzles need
*state the player changes*. Book II adds exactly **one sensor** (the Noon Mark) and **one driver**
(the Mechanism, which moves existing bodies: stone, grate, paper, water). The rest are small
upgrades to the existing `Beam`. The sun crank, pivot mirrors, carried lantern, lamps, clouds and
other hours stay untouched for later books (see §6).

---

## 1. Ground rules for these levels

1. **Sun at 88°, azimuth 0.** It's a truer noon than L3's 86°, and the plumb drift halves to 0.035 m
   per metre of drop (toward −Z). Always place things under a grate with `shadow_land()`, never
   straight below. Use 2.4 m cells; drift stays well inside a cell for drops ≤ 14 m.
2. **Enclosed spaces.** At noon you can walk off any open ledge, so a descent is only a puzzle when
   the way down is a grate, paper or a gate. Use walls, bars and ceilings to close every bypass.
3. **Every mark and its mechanism carry the same glyph** (a Roman numeral or a small icon engraved
   on both). The player must be able to read "what does this button do" before pressing it.
4. **Hints state rules, never solutions.** Plaques like "Feet do not count" are fine. "Jump on the
   plate" is not.
5. **One checkpoint per room, at the entrance.** Checkpoints snapshot puzzle state (§2.5), so R is
   always a full, cheap room reset. Never put a checkpoint where a bad state is reachable before it.
6. **Thinking, not reflexes.** Every required cast or press must have a ≥ 250 ms window (bot
   `verify`). Where a room has a timing element, it's generous and it's never the point.
7. **No cheese.** For every room, list the bypasses you checked (this doc does it per room) and
   confirm them with the bot or a probe. Bypasses to check every time: a running jump (use the L5
   reach check), casting into a space you were supposed to open, the wide-shadow edge trick (the
   ±0.3 m offset rays), and standing half on a grate.

---

## 2. Systems to build first

Build these in a `scripts/levels/noon_base.gd` (`extends LevelBase`) plus new props, and keep the
existing six levels untouched. All motion is driven by `level_time` (see CLAUDE.md).

### 2.1 Beam upgrades (`props/beam.gd`)
All of these are opt-in flags, with the old behavior as the default, so L3 keeps passing the bot.

- **`occlude := false`**. When true, a point is lit by the beam only if a ray from the point back
  toward the source plane (`p - dir * t`, with `t` = the distance along the axis) is not blocked by
  `LIGHT_MASK` (world | cloud). Grates and paper still pass light. Each tick, also trim the visible
  shaft: cast one ray from the origin along `dir` up to `length`, and set the shaft's length to the
  hit distance. **Gates, lifts, shutters and floats then cut beams visibly.**
- **`needs_sun := false` and `warm := 0.4`**. When true, the beam is `active` only after its mirror
  point (`global_position`, or an optional `sun_probe` offset) has had an unblocked ray toward the
  sun (−`sun_dir`, 400 m, `LIGHT_MASK`) for `warm` seconds in a row. It goes inactive the instant
  the probe is shaded. Show the warm-up: the shaft intensity ramps 0 → full, and the brass disc
  glows. This is "borrowed light": a shutter over the mirror is a remote on/off switch.
- **`shape := "cylinder"`, plus `"box"` with `half_w` and `half_h`**. That's a *sheet* of light
  from a slot mirror. The cross-section axes are `right = dir × UP` and `up' = right × dir`.
  `contains()` checks `|local_right| ≤ half_w`, `|local_up| ≤ half_h` and `0 ≤ t ≤ length`. The
  visual is a box mesh with the beam shader. It's needed in N3 and N5, where the player walks
  around *inside* a beam.

### 2.2 Aim point (`light_system.gd`)
`project()` sometimes returns an offset ray's result (the wide shadow). Marks must use the **center
ray**. Add these to the returned dictionary: `aim` = the center ray's hit point (if any),
`aim_kind` and `aim_collider`. The marker and casting are unchanged.

### 2.3 Noon Mark (`props/mark.gd`), the new sensor
A brass inlay on any surface (floor, wall, ceiling, paper, the deck or side of a float).

| Property | Meaning |
|---|---|
| `size: Vector2`, `normal` | a thin box region (size.x × 0.15 × size.y), oriented to the surface |
| `mode` | `"latch"` (once filled, stays on until the checkpoint restores it) or `"held"` (on only while touched) |
| `fill_time` | latch: 0.3 s. The fill rises at 1/0.3 per second while touched and drains at 1/s while not, so two short touches add up. |
| `grace` | held: 0.15 s before it releases |
| `targets` | a list of `[mechanism, state]`. Held marks put the mechanism into `state` while *any* held mark aimed at it is active. |
| `radio` | a group name. Latching one un-latches the others in its group (radio buttons). |
| `sun_only` | counts only if `player.light.kind == "sun"` (N5's XII) |
| `glyph` | the numeral or icon, also engraved on the target mechanism |

**The touch rule (the heart of Book II).** A mark is touched on a tick when all of these hold:
- the player is alive;
- `shadow.aim` lies inside the mark's box (test it in the mark's local space, so marks on moving
  floats work);
- `aim.distance_to(player feet) ≥ 0.9` (the same threshold as the cast's `near` rule);
- `aim_kind` isn't `hazard`.

**Validity doesn't matter.** A grey `wall`, `blocked` or `cloth` shadow presses a mark just like a
gold one. Consequences the puzzles use:
- **Feet don't count**: standing on a mark does nothing. **A jump does**: at noon, jump on a mark,
  and when your feet are ≥ 0.9 m up, your shadow straight below presses it.
- **Walls and ceilings** can be pressed by beams, which throw your shadow sideways or up.
- **Through grates and bars**, because shadows pass them.
- **Never through paper or water**, because those catch the shadow first.

Feedback: the mark brightens the moment your aim is on it, a fill ring sweeps round, then a chime
plays and it glows steadily (latch) or pulses (held). A held release plays a soft click. Held marks
look different: silver with a hollow center.

### 2.4 Mechanism (`props/mechanism.gd`), the new driver
It wraps one or more bodies (from `block`, `grate`, `cloth`, `gloom`) and moves them between named
states.

- `states: {"closed": Vector3 offset, "open": offset, …}`, `travel_time`, `state`, `t_changed`.
- Position = `lerp(from, to, smoothstep((level_time - t_changed) / travel_time))`. It uses
  AnimatableBody3D with `sync_to_physics`, so the player rides lifts and floats.
- **Kinds**, which are just usage patterns:
  - **gate**: a stone slab that slides up into the ceiling. It blocks the doorway *and* any beam
    through it.
  - **lift**: a pillar that rises. It becomes a step, and it blocks beams.
  - **shutter**: a stone slab that slides over a skylight. It controls sun on mirrors (and on you).
  - **slide**: a panel that moves sideways.
  - **sluice**: moves a water `gloom` body's Y between levels.
- **Linked states**: one mechanism may drive several bodies. Two basins' water in N4 is one
  mechanism with states α, β and γ, each setting both heights.
- **`sluice_hold`** (N5 only): while any held mark aimed at it is active, the level rises at
  `rate` (1.0 m/s) up to `max`. When released it simply stops. The value is integrated per physics
  tick. It's deterministic, and the bot snapshot includes it.
- **Float** (`props/float.gd`): two AnimatableBodies moving together. One is a wood frame on the
  world layer. The other is a **grate well** in the middle (1.6 × 1.6) on the grate layer, so
  light and shadows pass through the well. Deck top = `max(water_y + 0.3, rest_y)`. X and Z are
  fixed, with visible guide posts. Marks can be children of the float.
- Safety: gates open upward, and held mechanisms close over ≥ 1.0 s. Never let a closing body sweep
  through a spot the player can be standing in.

### 2.5 Checkpoints snapshot puzzle state
On `Checkpoint.activate()`, snapshot every mark (fill, latched) and mechanism (state, t_changed,
hold level). On respawn, restore that snapshot and rebase `t_changed` so everything appears at rest
in its snapshotted state. With checkpoints at room entrances, this equals "reset the room". It also
makes N5's mid-hall checkpoint safe. Beams re-warm after a restore.

### 2.6 Route-bot additions (`qa/route_bot.gd`)
- Add every mark and mechanism's state (and each beam's warm timer) to `_snap()` / `_restore()`.
- New ops:
  - `["point", mark, timeout]`: stand still until the mark is latched or active. Fail on timeout.
  - `["expect_mark", mark, bool]`, `["expect_state", mech, state]`, `["wait_state", mech, state, timeout]`
  - `["expect_light", kind]`: assert who owns the shadow ("sun", "beam", "none").
  - `["jump_press", mark, {hold}]`: a standing jump that verifies the mark latched (or was active
    at some point) during the jump.
  - `["walk_hold", [waypoints], mark_or_beam]`: walk the waypoints and fail if the beam goes
    inactive at any tick (for N3's tracing rooms and N5's gauge).
- `verify` stays mandatory on every timed cast.

### 2.7 NoonBase helpers
Move L3's `ceiling()`, `water()` and `beam_land()` into `noon_base.gd`. Add:
- `room_shell(x0, x1, z0, z1, floor_y, ceil_y, skylights)`
- `bars(a, b, height)`: a vertical grate strip between two XZ points.
- `paper_floor(top, w, d)`: a `canopy()` flush with the surrounding floor.
- `mirror_niche(pos, dir, …)`: a beam plus a brass disc plus an optional shutter or gate in front.
- `mark(...)`, `mech(...)`, `float_(...)`
- `jump_reach(drop)` = `7 × (0.353 + √(2(2+drop)/48))`, with an assert helper
  `not_jumpable(gap, drop)` (copy the L5 check).

---

## 3. Cheat-sheet: the four materials at noon

This is the table N1 teaches. Put it on a plaque at the start of N1 in words, not as a table.

|  | **catches your shadow** | **lets your shadow through** |
|---|---|---|
| **blocks light** | stone | cloud / steam (not used in Book II) |
| **lets light through** | paper (you come out on the *far side*), water (red, deadly) | grate / bars |

And the rules of light ownership that Book II leans on:
- Strongest light wins: beam 2.0 > sun 1.0.
- A beam owns you only while your **center** is inside its volume. Your height is part of that, so
  jumping can take you *into* or *out of* a beam.
- A shadow hitting paper from above takes you **under** the paper. From below, it takes you **on
  top**.

---

## 4. The levels

Coordinates are **room-local**: the origin is the room's entrance, at floor level; −Z is forward
into the room; +X is right. The builder chains rooms along −Z (or down, through a stair) and puts a
checkpoint at each entrance. "Compute" means derive the exact value with
`shadow_land` / `beam_land`, then verify with the bot.

---

### N1 · The Undercroft
*Motto: "Stone refuses. Paper forgives. Iron lets everything through but you."*
**New items: none.** Every room uses rules the tutorial already has, in ways it never asked for.
The level teaches the material table (§3) and that **your height chooses which light owns you**.
Target: 8–12 min.

#### 1.1 Trapdoor (teach)
- **Idea:** paper is a floor for feet, not for shadows. It also shows the difference between shade
  and light.
- **Layout:** an 8 × 12 room with a stone floor at y 0 and a stone ceiling at y 5. One skylight
  (2.4 × 2.4) is over paper panel **P1**, flush in the floor at (−2, 0, −6). A second paper panel
  **P2** sits at (+2, 0, −6) under solid ceiling. Both lie over a lower room (floor y −4) that holds
  the exit. The walls are solid; there are no stairs down.
- **Solution:** stand on P1. The gold ring shows on the paper, because the shadow hits the paper
  you stand on. Cast: you come out under it and drop into the lower room.
- **What it teaches:** on P2 the pip shows *eclipsed*. You can't cast without light, even on the
  right material.
- **Plaque:** "Paper holds the gnomon up. It does not hold its shadow."
- **Build note:** the landing ring for a downward cloth hit is drawn under the paper. Check it reads
  through the paper shader; if not, draw the ring at the hit point on top of the paper.

#### 1.2 Through the Bars (teach, test)
- **Idea:** jump *into* an overhead beam. Its shadow passes bars your body can't.
- **Layout:**
  - Entry floor: stone, 10 wide, at y 0, from z 0 to z −6. At z −6 there's a **bars** wall across
    the full width, up to the ceiling. Beyond it is the cell: floor at y −1, z −6 to −14, exit door
    at the back.
  - Mirror **O** sits above the entry door (behind the player, at about y 4.5). Its beam is a thin
    cylinder (r 0.5, `occlude`) descending toward −Z at about 20°. Place it so its axis is 2.2 m
    above the floor at z ≈ −4.5, then continues through the bars and hits the cell floor. The shaft
    visibly shows the path.
- **Solution:** stand under the beam near z −4.5 and jump. At the apex your center is in O, so O
  owns your shadow. The ring goes gold on the cell floor beyond the bars. Cast.
- **Bypasses checked:**
  - Anywhere on the entry floor, O's axis is ≥ 1.65 m above a standing center, so you can't stand
    in it.
  - The sun is vertical, so it can't cross the bars.
- **Build:** compute the landing with `beam_land(feet, dir, -1.0, lift)` for lift 1.3–2.0. Keep the
  whole apex band's landings on the cell floor. Bot: `jump_cast` with `verify`.
- **Plaque:** "The bars stop the gnomon. They do not stop its shadow."

#### 1.3 Out of the Light (aha)
- **Idea:** the reverse of 1.2. A beam that owns you *prevents* the cast you want, so jump out of
  it.
- **Layout:**
  - A 10 × 10 room with a stone floor at y 0 and a skylight over the center.
  - Grate **G** (1.6 × 1.6) in the floor center, over a shaft to the exit corridor (floor y −5,
    3 m wide).
  - A fat, low beam **W** from a mirror in the west wall, horizontal toward +X, `occlude`: axis at
    y 0.55, radius **1.4**. It covers G entirely, with 0.6 m to spare beyond every edge, so
    standing half off the grate still leaves you in the beam (this kills the edge-standing
    wide-shadow trick).
  - W's shadow lands on the east wall, which is grey. There's one paper screen in the east wall at
    standing height. Through it is a closet with a **Stray Minute** and a door back into the room.
    That's the red herring and the reward in one.
- **Solution:** stand on G and jump. When your center rises above 1.95 m (rise > 1.4), you're out
  of W's top. The sun owns you, and your shadow drops through G to the corridor. Cast. The window is
  about 340 ms.
- **Why it's hard:** the player knows from L3 that "grate at noon = drop". The beam silently
  overrides that, and the natural reaction is to walk out of it sideways, which doesn't work here.
- **Bot:** `["goto", G]`, then `["jump_cast", corridor_floor, {"hold": 0.5, "verify": corridor_floor}]`.

#### 1.4 Beneath the Bridge (finale)
- **Idea:** a paper catwalk looks like the way across. You can only get onto it by going **under**
  it first.
- **Layout** (a shaft room, x −8..8, z 0..−22):
  - **E**: the entry ledge, stone, at y 0, z +4..0 (lip at z 0).
  - **Water**: a hazard across the whole floor at y −5.
  - **Island I**: a stone pillar top at y −4, 2.4 × 2.4, at (0, −4, −9). Its center-to-lip distance
    is chosen so that `not_jumpable` holds for a 4 m drop: with a ≥ 6.3 m gap to its edge, reach is
    about 5.97.
  - **U**: a floor mirror (up-beam) on I. Radius 1.0, **length 3.0** (so it doesn't reach the
    catwalk level), `shadow_range` 5.
  - **Catwalk C**: *paper* the whole way, 2.4 wide (x −1.2..1.2), top at y 0, from z −6 to −18. It
    joins ledge **B** (stone, y 0, z −18..−22). The E→C gap is 6 m at the same height, not jumpable
    (4.8 is needed for flat ground).
  - **Overhead beam O**: from a mirror high on the entry wall, thin (r ≈ 0.4) and descending toward
    −Z. Tune it so that in the jump band (rise 1.3–2.0 at E's lip) its shadow hits C's paper
    **directly above I**, within ±0.9 m. `beam_land(lip, dir, 0.0, lift)` must land in z −8.1..−9.9
    for the whole band. A thin beam narrows the band, and that narrows the spread.
  - **On B**: grate **G_B** (1.6) with a fat low beam **W_B** covering it, exactly as in 1.3. Below
    is the exit corridor (y −4, walled off from the water).
- **Solution:**
  1. At E's lip, jump into O. The ring shows gold on the catwalk. Cast. You come out *under* the
     paper and fall about 2.8 m onto the island.
  2. On I, U owns you and throws your shadow up to the catwalk's underside. Cast. You're **on top**
     of the catwalk.
  3. Walk the catwalk to B.
  4. On G_B, jump out of W_B. The sun drops you to the exit corridor.
- **Why it's hard:** step 1 looks like it will put you *on* the catwalk. The surprise (you go
  under) is the key: the island's up-beam, visible from E, is the only way up. The aha is
  "beneath, then above". Step 4 recombines 1.3.
- **Traps and bypasses:**
  - Casting on the catwalk anywhere drops you through, into the water unless you're over the
    island. That's legitimate, readable and cheap: the checkpoint is at E, and there's a second
    checkpoint on B.
  - An all-paper catwalk is essential. A stone section would let O land you *on* it.
  - U's short length means standing on the catwalk above I doesn't put you in U.
- **Bot:** the E lip, then `jump_cast` onto C with `verify: I` (this measures that you really end up
  on the island). Then `["cast", C]`, the catwalk and B waypoints, `jump_cast` with `verify` onto the
  corridor floor, then `expect_cp`.

#### N1 as built (2026-09-23)
Bot: `--bot=6` passes; required-cast true-success windows are 350–450 ms. The route also walks the
red herring, collects the Stray Minute, and asserts who owns the shadow at each lesson
(`expect_light`). `--bot=6 --shots=DIR` (windowed, not headless) saves a screenshot at each
decision point, including mid-jump.

Deviations from the spec above, and why:
- **1.3: the grate is 7.2 m wide, over a lit lower room; the sun comes from a 1.6 m skylight.**
  With the spec's 1.6 m grate over a 5 m shaft, the drop ring at the apex is hidden behind the
  floor from every normal camera angle, so the aha had no visible payoff. Now only the sunlit
  square (which W covers with 0.6 m to spare) can drop you. Stepping sideways out of W puts you on
  the grate in darkness, so it fails for a readable reason (the eclipsed pip, as on P2).
  Lower room at −4, not −5.
- **1.4: B has a stone portico with the same skylight-and-wide-grate layout**, for the same
  reason and so step 4 echoes 1.3 exactly. The sunlit square sits at the back of the grate, so
  the grate extends toward a camera following from the catwalk.
- **1.4: the island is a pier, z −7.4..−15.2** (not 2.4 × 2.4). Cast keeps horizontal speed, so
  a jump-cast made while running at the lip drifts about 3 m after dropping through the paper.
  With a short island, a full-speed jump-cast succeeded for only 17 ms and otherwise drowned the
  player despite a gold ring. Measured with `run_jump_cast` + `verify`, true-success windows are
  now: standing 367 ms, walking 383 ms, half speed 333 ms, full sprint 117 ms (the whole window).
- **1.4: O's numbers.** O's axis runs 2.3 m over the lip down to the paper at z −9.4, r 0.38, so
  every landing is within ±1.6 m of −9.4. U sits at −9.4.
- **1.3: the closet's "door back" is a window 2.4 m up**, reached by a ramp, so the closet
  can't be walked into from the room. The Stray Minute is on the landing, beside a plaque
  stating a rule: "Every light has edges. Even overhead."
- **1.2: the antechamber is unlit.** Standing, you have no shadow at all (eclipsed pip). Jumping
  into O makes one appear beyond the bars.
- The paper panels in 1.1 are 2.4 m, the rooms are a little larger than specified (for the
  camera), and each mirror is a tilted brass plate in a niche with a visible shaft of sun.

Shared changes this needed (all Book I levels still pass the bot unchanged):
- The shadow ring on **flat paper** is drawn on the paper, on the side the shadow comes from (the
  build note in 1.1). Before, it sat at the arrival point, hidden behind the paper.
- When a valid shadow lies **more than 2.5 m below your feet**, the dotted light line is visible
  from the gnomon downward, so "it's down there" reads even when the ring is out of frame.
- The beam shader fades surfaces within about 2 m of the camera, so a shaft the camera sits in
  no longer fogs the screen.

---

### N2 · The Meridian Hall
*Motto: "My shadow can touch what I cannot."*
**New:** the Noon Mark (latch mode only), gates and lifts. From here on, the shadow is a
**pointer** as well as a destination. Target: 10–15 min.

#### 2.1 Look Down (teach)
- **Layout:**
  - A 6-wide corridor, sunlit, with gate **I** across it at z −10 and gate **II** at z −16.
  - At z −5 there's a 2.4 grate over a 1.5 m pit, with latch mark **I** (1.2 × 1.2) on the pit
    floor. Place it with `shadow_land` so a player standing on the grate's center hits the mark's
    center.
  - Between the gates, mark **II** is inlaid in the *open* stone floor at z −14.
- **Solution:**
  1. Walk over the grate. Mark I brightens as you cross (a partial fill), so the player stops and
     stands. It latches and gate I opens. The player never casts.
  2. Stand on II: nothing happens. **Jump** on II: once your feet are 0.9 m up, the shadow counts.
     It latches and gate II opens.
- **Plaque (by II):** "The mark answers to shadows. Feet do not count."
- **Bot:** `["goto", grate]`, `["point", I, 2]`, `["goto", II]`,
  `["jump_press", II, {"hold": 0.5}]`, `["expect_state", gateII, "open"]`.

#### 2.2 Grey Counts (aha)
- **Idea:** an invalid, grey shadow is still a pointer.
- **Layout:**
  - A 10 × 12 room with a stone floor, the exit gate **III** in the far wall (z −12), and a water
    channel (z −8..−11) in front of it. The channel is only there to make the wall feel
    unreachable.
  - Mirror above the entry door: horizontal beam toward −Z, axis at y 2.3, r 0.6, `occlude`.
  - Mark **III** (latch, 1.2 × 1.0) is on the far wall, centered at y 2.3, directly in the beam's
    line.
- **Solution:** stand under the beam and jump. At the apex band your center is inside the beam, and
  your shadow flies to the wall and sits on III (grey ring). One good jump fills the ~0.3 s latch;
  two partial jumps also work, because the fill decays slowly.
- **Why it's hard:** players have learned "grey = useless". The aha is that a grey ring is still
  your shadow.
- **Bypasses:** none possible. The sun can't reach a wall, and the channel isn't crossable.
- **Bot:** `["goto", spot]`, `["jump_press", III, {"hold": 0.5}]`, `["wait_state", gateIII, "open", 3]`.

#### 2.3 Last Things Last (sequence)
- **Idea:** a light you need *later* is a light you must use *first*, before you remove it.
- **Layout** (a 12 × 14 room, sunlit center, entry at z 0):
  - **Fat beam B** from a west-wall mirror at z −7: horizontal toward +X, axis y 1.0, **r 1.7**,
    `occlude`. Its top edge is at 2.7, so a jump can't escape it (apex center 2.55).
  - **Grate G** (2.4) in B's stripe at (+1, 0, −7), over the lower passage (y −4). The passage runs
    east to **gate IV**, then to the exit. From above, you can see gate IV through G.
  - **Mark IV** (latch) on the east wall at z −7, **y 2.0–2.6**. B's shadow reaches it only when you
    jump inside B.
  - **Lift V**: a stone pillar in a floor slot at x −4.5, z −7 (a brass-edged slot you can see).
    It rises to 3.6 m and blocks B completely.
  - **Mark V** (latch) is under a grate in a side alcove in the NE corner, off the natural path, so
    it isn't pressed by accident.
- **Solution:**
  1. Stand in B and jump; the shadow on the east wall presses IV, and gate IV opens below.
  2. Go to the alcove and press V with a look-down. The pillar rises and B dies.
  3. Stand on G. The sun owns you now; drop, walk through gate IV, and exit.
- **The trap:** most players press V first, because it's the obvious way to kill the beam that
  blocks the drop. Now IV is unpressable. They drop and find gate IV shut. A stair from the passage
  back up lets them look around; R restores the room. The deduction afterwards ("I needed B before
  I killed it") is the reward.
- **Readability:** glyph IV is on both the mark and the lower gate; glyph V is on the mark and the
  pillar top.

#### 2.4 The Mark Beneath the Paper (finale)
- **Idea:** three tricks in one small pit. Then the pit's reward, a released beam, turns straight
  into the next move.
- **Layout** (a 12 × 14 room, fully sunlit, entry at z 0):
  - **Pit Q**: 2.4 × 2.4 inside, 3.6 deep (floor y −3.6), stone walls, at (0, −3.6, −6). Its mouth
    is covered by paper, flush at y 0.
  - On Q's floor: latch mark **VI** (1.2 × 1.2, center), plus floor mirror **U_p**: up-beam,
    **r 1.5** (covers the whole pit interior), **length 1.8**, `shadow_range` 3.5.
  - **Gate VI**: a stone gate in front of a mirror niche in the east wall. Behind it, beam **B_VI**:
    horizontal toward −X, axis y 0.8, r 0.6, `occlude`. It passes over the paper mouth at standing
    height and continues west.
  - **The cage**: bars on its E, N and W sides, a stone gate **VII** on its S side, and a stone
    roof. It stands west of the pit and holds the exit stair. Latch mark **VII** is on the cage's
    inner west wall at y 0.3–0.9, in line with B_VI.
- **Solution:**
  1. Stand on the paper and cast. You drop *under* it into the pit (the N1 lesson).
  2. In the pit, U_p owns you and your shadow points up, so VI can't be pressed. **Jump out of U_p's
     top.** Above center y −1.8, the sun owns you through the paper, and the shadow falls on VI.
     It latches (a ~0.4 s window). Gate VI opens and B_VI shines.
  3. Stand in U_p and cast up. You come out on top of the paper.
  4. On the paper you're now inside B_VI. Your shadow goes west, through the cage bars, and onto
     VII (grey). It latches and the cage gate opens. Walk in and exit.
- **Why it's hard:** step 2 is the crux. The up-beam you *need* to leave the pit is exactly what
  stops you pressing the mark. The solution reuses N1.3 in a new direction (out of the top of a
  vertical beam). Step 4 is a small gift: the room's pieces click together.
- **Bypasses:**
  - VI can't be pressed from above, because paper catches the shadow.
  - VII is reachable only by B_VI; the sun is vertical and the cage roof is stone.
  - The cage can't be entered by casting: VII's wall is grey, and the cage floor isn't in any
    beam's path.
- **Bot:** `["cast", paper]` → `["hold", {"jump": true, "t": 0.6}]` → `["expect_mark", VI, true]` →
  `["cast", paper]` → `["point", VII, 3]` → `["goto", …]` → `expect_cp`.

#### N2 as built (2026-09-23)
Rooms A–D follow 2.1–2.4 with these changes. Bot: `--bot=7`.
- **2.2 Grey Counts is a 3-step room.** Beam B runs north overhead (axis 3.1, r 1.5); a floor jump
  in it presses **IV** (grey), which raises lift IV. A floor jump can't reach **III** (above the
  doorway, y 3.25–4.05); a jump *from the lift* can. III opens a raised doorway across the water
  channel, with a **paper screen** behind it: the only way across is to put your shadow through the
  door and cast.
- **2.3 Last Things Last: the trap springs on its own.** Mark **V** (raises lift V into B's path)
  sits on the east wall at standing height in line with the grate's small sunlit square, so
  *standing on the grate presses V*. B dies, the sun drops you through… to a shut gate IV. Mark IV
  is high on the same wall, at B's north edge (dz 0.8–1.4), away from the path to the grate. The
  sun on the grate is one 1.6 m skylight square inside B (r 1.9: no jumping out of it). Gate IV
  rises through a floor slot, so you can see it open. A hint in the passage offers R, but only if
  gate IV is still shut. The route demonstrates the trap and the reset.
- **2.4:** the pit is 3.2 m (with the up-beam's radius 1.95) for the camera; the cage is deeper
  (bars to z −9.7) so its stair opening lies inside it.

---

### N3 · The Mirror Cellars
*Motto: "Light lent is light owed."*
**New:** `needs_sun` mirrors with shutters, **held** marks, and **sheet (box) beams**. The
signature interaction is a feedback loop. A held mark summons a beam, and the beam steals your
shadow off the mark. The fix is to make the stolen shadow land on brass too. Target: 12–18 min.

#### 3.1 Borrowed Light (teach)
- **Layout:**
  - A cellar in shade, with a stone ceiling.
  - Mirror **M** in a niche on the south wall, under skylight **K**. K is covered by **shutter I**
    (closed).
  - Grate **G** under the room's only other skylight, over a pit with latch mark **I**.
  - M's beam: `needs_sun`, `occlude`, cylinder r 0.9, heading −Z and tilted down about 12°. It
    passes through G's standing spot at center height, and its shadow lands across a chasm on the
    exit ledge. Compute this with `beam_land`.
- **Solution:** stand on G. The sun presses I, the shutter slides off K, and M warms (the shaft
  brightens over 0.4 s). The beam now owns you and your shadow jumps across the chasm. Cast.
- **What it teaches:** mirrors need sun, and there's a visible warm-up. A **latched** mark stays on
  even after the beam steals your shadow. That sets up the contrast in 3.2.

#### 3.2 The Flicker (aha)
- **Idea:** the same room shape, but the mark is **held**. The beam comes on, owns you, pulls your
  shadow off the mark, the shutter closes, the beam dies, the sun puts your shadow back on the mark,
  and round it goes. The beam **pulses** about once a second. It's a visible symptom that invites a
  diagnosis.
- **Layout:**
  - Mirror **M2**: `needs_sun`, a **box** beam (half_w 3.0, half_h 1.2, axis y 0.9), heading −Z,
    **horizontal**. Its shadows land on the far wall, 8 m away across a chasm, and are always grey.
    That's deliberate: a horizontal beam means no cast is possible during the flicker.
  - Held **shutter II** over M2's skylight.
  - Grate strip **G2** (x −1..3, 1.6 deep) under a skylight, over a pit with **held** mark **II_a**.
    II_a is wide: x −0.5..2.5.
  - On the far wall, at center height (y 0.55 ± 0.3): held brass pad **II_b** at x 1.6..2.4.
  - A brass strip (held, also II) runs from the pad toward +X to a **paper screen** at x 4..5 with a
    brass frame. The paper is part of the wall; beyond it is the exit room, at floor level.
- **Solution:**
  1. Stand on G2 at x ≈ 2. The sun holds II_a, the beam comes on, and its shadow lands on the II_b
     pad, which holds the shutter by itself. The beam is **stable**.
  2. Walk toward +X. Your shadow slides along the brass strip onto the paper, which is gold and
     valid. Cast through it.
- **Why it's hard:** the natural spot is the grate center (x 1), and there the beam flickers
  forever. The player must work out *why*: "the beam takes my shadow off the switch". Then they
  realize the fix: stand where *both* of your possible shadows, sun and beam, sit on brass.
- **Bypasses:**
  - During the flicker, the beam's shadow is always on stone wall, so it can't be cast.
  - Walking to the paper first does nothing, because the beam isn't on there.
  - The closing time is short (the shutter releases 0.15 s after your shadow leaves brass, and the
    mirror is dark as soon as it's shaded). You can't run from x 1 to the paper inside the window.
    Keep the strip's start ≥ 2.4 m from any non-brass point where the beam can be started.
- **Bot:** `["goto", (2, 0, z_G2)]`, `["wait_state", shutterII, "open", 3]`, `["expect_light", "beam"]`,
  `["walk_hold", [(4.5, 0, z_G2)], M2]`, `["cast", paper]`.

#### 3.3 Tracing (test)
- **Idea:** with a horizontal sheet beam, your shadow on the far wall sits at **(your x, your
  center height)**. The brass path on the wall is literally the *side view* of the route you must
  walk. Moving in z doesn't move the shadow; ramps do.
- **Layout:**
  - A walk area x −5..5, z 0..−4, with a sheet beam over all of it (half_w 6, half_h 2). Past it, a
    chasm, then a wall at z −11 carrying the brass path.
  - Start: grate + held pit mark + wall pad, as in 3.2, at x −4.
  - Floor: flat at h 0 from x −5..0 in both lanes. A **ramp** from x 0..2 rises to h 1 in lane A
    (z 0..−2). Lane B (z −2..−4) stays flat at h 0 all the way.
  - Brass path: (−4, 0.55) → (0, 0.55) → diagonal up to (2, 1.55) → (4, 1.55). A paper screen with
    a brass frame is at x 4..5, y 1.2–2.2. Band thickness 0.6.
- **Solution:** start the beam, walk lane A up the ramp, and cast into the paper.
- **The trap:** lane B is the obvious straight line to the screen. There, your shadow stays at
  0.55 and falls off the brass at x 0, and the beam dies.

#### 3.4 The Pantograph (finale)
- **Idea:** the same rule at full scale. Several lanes, ramps in **x** (diagonal segments on the
  wall) and **z-ramps between lanes** (vertical segments: height changes while x stays put). The
  wall path has a detour, so the direct route is off the brass.
- **Beam:** one great slot mirror behind the player, `needs_sun`, box half_w 7, half_h 2.5, heading
  −Z. The wall is at z −12, across a chasm.
- **Floor** (x −6..6; three lanes each 2 m deep):

| Lane | z | Profile along x |
|---|---|---|
| A | 4..2 | h 0 from x −6..6. **Start grate** at x −5 (held pit mark under it; wall start pad at (−5, 0.55)). |
| B | 2..0 | h 0 from x −6..−3; ramp up to h 1 from x −3..−1; h 1 from x −1..6 |
| C | 0..−2 | h 0 from x −6..0.4, open to B's low section (a dead-end pocket; from B's h 1 part it's a 1 m drop). **A z-ramp from B up into C spans x 0.4..1.6**: it climbs from B's h 1 to C's h 2 across the lane boundary (26°). Then h 2 from x 0.4..3; a ramp down to h 1 from x 3..5; h 1 from x 5..6. A low wall separates C's h 2 section from B, so the z-ramp is the only way up. |

- **Wall brass** (y = h + 0.55, band ±0.3, grace 0.15 s):
  1. (−5, 0.55) → (−3, 0.55)
  2. diagonal to (−1, 1.55)
  3. (−1, 1.55) → (1, 1.55)
  4. **vertical** at x 0.4..1.6, from 1.55 up to 2.55
  5. (1, 2.55) → (3, 2.55)
  6. diagonal down to (5, 1.55)
  7. the paper screen at x 5..6.2, y 1.0–2.2, with a brass frame
- **Solution:** A (start) → B's ramp → along B to x 1 → the z-ramp up into C → along C → down C's
  ramp → cast into the screen.
- **Why it's hard:** B continues flat at h 1 straight to x 6, right to the screen's height. It's
  the obvious path, but the brass detours up in the middle, so the flat route kills the beam at
  x 1. The player has to read the wall as a side view of the floor, and spot that the vertical
  brass segment means "climb *across* lanes here". The low pocket in C is a second decoy: dropping
  into it from B moves the shadow straight down, off the brass.
- **Build:**
  - Verify with a script that samples the intended polyline every 5 cm and asserts the shadow stays
    in the band. The bot's `walk_hold` does this in practice.
  - Keep the ramps ≤ 26°, so the bot's straight `goto` segments are stable.
  - Jumping lifts your shadow off the band, and the beam dies. That's intended and readable:
    "stop jumping; walk".
- **Bot:** `["goto", start]`, `["wait_state", shutter, "open", 3]`,
  `["walk_hold", [(-3,0,3), (-3,0,1), (-1,1,1), (1,1,1), (1,2,-1), (3,2,-1), (5,1,-1), (5.2,1,-1)], mirror]`,
  `["cast", paper]`.

#### N3 as built (2026-09-23)
Three rooms: 3.1 Borrowed Light, 3.2 The Flicker, and 3.4 The Pantograph as the finale (3.3
Tracing is folded into it). Bot: `--bot=8`.
- **The Pantograph's climb is iron grating** (a grate ramp and a grate stretch of the high walk).
  Under a horizontal sheet, at any x a lower lane is hidden by a higher one: by the higher lane
  in front (your shadow can't reach the wall) or behind (the light can't reach you). In stone,
  the spec's climb from lane B into lane C is unplayable. Grating passes both light and shadows.
- **Fast cut-off, so the flat lane can't be sprinted.** Each shutter's sun probe sits where the
  *closing* edge covers it first, just under the shutter (III slides east, 12.6 m, over 0.5 s).
  The sheet dies about 0.27 s after your shadow leaves the brass. The route runs the decoy lane
  flat-out and asserts the sheet is dark before the screen's frame.
- Walls holding paper screens are 0.25 m thick (the arrival point is 0.6 m behind the paper).
  Camera-only blockers (`cam_block`) sit in the barred mirror slots. Checkpoint stones are kept
  out of sheets of light (stone catches shadows).

---

### N4 · The Sluices
*Motto: "The water rises; the shadow reaches."*
**New:** water level as a mechanism (sluice), and **floats** with a grate well. Water is a hazard:
it catches shadows (red) and kills. It does **not** block light, and it hides whatever is under it.

Standard basin, used in every room here:
- floor at y 0;
- levels **low** (the water top sits at −0.2, under the floor: drained), **mid** (3) and **high** (6);
- float deck at level + 0.3, resting at 0.6 when drained.

Target: 12–18 min.

#### 4.1 Low Water (teach)
- **Layout:**
  - A grate walkway over a flooded chamber (water at y −2, chamber floor at −4, the exit door in the
    chamber wall).
  - Side alcove: a dry pit under a grate, with latch mark **I** (sluice → low).
- **Solution:** on the walkway, the ring is red on the water. Look down in the alcove to press I.
  The water drains, the chamber floor appears, the ring turns gold, and you drop.
- **What it teaches:** marks move water, and water hides floors.

#### 4.2 The Float (aha)
- **Layout:**
  - One basin, 4.8 × 4.8, starting drained, with the float resting at 0.6 in the middle.
  - Dock: y 3.3, on the south side. The exit ledge is at y 6.3 on the north side.
  - On the dock, two look-down marks under dock grates: **HIGH** (radio "level") and **LOW**
    (radio "level").
  - On the basin floor, **directly under the float's grate well**: a second **HIGH** mark, same
    glyph, same radio group.
- **Solution:** drop from the dock onto the float (2.7 m). Stand on the grate well: the shadow
  falls 0.6 m onto HIGH, which is `near`, so nothing happens. **Jump**: HIGH latches, and the basin
  fills with you on the float. At 6.3, step onto the exit.
- **The trap:** the N2-trained move is to look down at HIGH from the dock. The float rises
  *without you*. Then the player uses LOW to bring it back and must work out how to press HIGH while
  standing on the float. The button is under their own feet, visible as a glint through the well.
- **Bot:** `["goto", dock_edge]`, `["hold", {"move": …}]` (drop onto the float), then
  `["goto", well]`, `["jump_press", HIGH_floor]`, `["wait_state", sluice, "high", 6]`,
  `["goto", exit]`.

#### 4.3 The Level Is the Aim (test)
- **Idea:** under a tilted beam, your height decides where your shadow lands. The water level sets
  your height. So does a jump.
- **Layout:**
  - Basin with its float at **mid** (deck 3.3), level with the dock.
  - **Beam T**: a box beam (half_w 1.6, half_h 2.0, axis at center height 5.35 at the float), heading
    north and tilted down 20°. It covers float center heights 3.4–7.3, so it owns you at mid and at
    high.
  - A bars wall north of the basin. Beyond it, two ledges at y 3.0:
    - **P**, 1.5–8.0 m north of the float center. **Latch mark HIGH** covers the stretch reached
      only in a jump's apex band (roughly 5.6–7.8 m).
    - **Q** (exit), 9.5–12 m.
  - Compute every distance with `beam_land`. Standing at mid lands at ~2.3 m; a mid jump at most
    ~7.8 m; standing at high ~10.6 m.
  - P has a service stair back to the dock, so casting onto P is a detour, not a softlock.
- **Solution:** at mid, jump inside T. The shadow sweeps across P's far half and HIGH latches (one
  or two jumps). The float rises to high, and now your standing shadow lands on Q. Cast.
- **Why it's hard:** the ring shows gold on P at every jump. Every instinct says "cast", but P is a
  dead end. The answer is to **point, not go**, so the water can carry the aim further than a jump
  ever could.
- **Bypasses:** jump-casting from mid can't reach Q (7.8 < 9.5). Standing at high never touches P's
  HIGH (you're already high). Verify that T doesn't own you on the dock (keep the dock outside T's
  box).

#### 4.4 Communicating Vessels (finale)
- **Idea:** two basins share one body of water. **One sluice mechanism with three states**:
  - **α**: West high (6), East low (drained)
  - **β**: West low, East high
  - **γ**: both mid (3); the starting state
  
  Water visibly flows through a culvert when the state changes (2 s).
- **Layout** (room x −7..7):
  - **West basin** x −4.8..0 and **East basin** x 0..4.8, each 4.8 deep in z. A dividing wall at
    x 0: solid stone below y 2, **bars** from y 2 to 8.
  - **Float W** centered at x −2.4, **float E** at x +2.4. Both have grate wells.
  - Entry ledge **N_W**: y 3.3, north of the West basin (float W is boardable in γ).
  - Exit ledge **X_E**: y 6.3, on the East basin's east side (reachable from float E in β).
  - **Marks:**
    - **α** (latch, radio "vessels"): on the **East basin's east wall** at y 2.9–3.6.
    - **β** (latch, radio "vessels"): on the **East basin floor, under float E's well**. It's
      submerged in γ and β, exposed only in α.
    - **γ** (latch, radio "vessels"): on N_W's floor, pressed by jumping. It's a visible reset
      lever.
  - **Beam D**: a thin cylinder (r 0.5), shallow (≈ 4° down), heading +X. Its axis passes float
    W's standing center **at mid only** (y 3.85). In γ, D's shadow crosses the bars, passes just
    over float E's deck, and hits the east wall at ≈ y 3.35, onto **α** (grey). It's never
    castable.
    - **Tight spot:** the shadow must clear float E's deck (3.3) by ≥ 0.1 m from *every* spot on
      float W that is inside D. Check it with a probe. If it doesn't clear, shrink D's radius so
      only float W's east half is inside it, or raise D slightly and move α up to match.
  - **Beam F**: thin (r 0.5), steep (≈ 52.5° down), heading +X. Its axis passes float W's standing
    center **at high only** (y 6.85). F's shadow crosses the bars (at x 0 its axis is at ≈ 3.7, in
    the bars band) and lands on **float E's deck when E is drained** (0.6). Tune with `beam_land` so
    the whole float footprint tolerates the standing spot.
  - Keep D and F in the float-W column only (their z extent must not reach N_W), both `occlude`.
- **Solution:**
  1. Board float W at mid (γ). Stand in D. Your shadow sits on α on the far wall. **Don't cast;
     there's nothing to cast to.** α latches. West rises and you rise with it; East drains, and
     float E sinks to the floor, exposing β under its well.
  2. At the top (West high) you're inside F. Its shadow lands on float E far below. Cast. You're
     on float E, on the East basin floor.
  3. Stand on float E's well and **jump**. β latches. The water flows back: East rises with you on
     float E, and West drains.
  4. At 6.3, step onto X_E. Exit.
- **Why it's hard:**
  - Three linked facts must be put together. The lever that lifts *you* also empties the other
    side. The steep beam only exists at the top. The last button is under the other float, and
    it's dry only in the state you create.
  - Each piece was taught (4.2's under-float button, 4.3's level-as-aim, N2's grey counts). The
    finale is recognizing the conservation of water.
- **Traps and bypasses:**
  - Pressing γ on N_W does nothing useful, but it's always safe.
  - Could the player press β early? No: in γ and β it's under water, and in α you can only reach it
    by being on float E.
  - F lands only on the drained float E. In γ or β you're never in F.
  - D is grey everywhere, so there's no "cast to float E at mid" shortcut. That's deliberate: that
    shortcut would let the player press α by jumping on float E's deck and skip F. **Keep α off
    float E's deck.**
  - The East basin has no ledge at mid, so float E is reachable only via F.
- **Bot:** board float W, `["point", α, 3]`, `["wait_state", vessels, "α", 4]`,
  `["expect_light", "beam"]`, `["cast", floatE]` with `verify: floatE`, `["goto", wellE]`,
  `["jump_press", β]`, `["wait_state", vessels, "β", 4]`, `["goto", X_E]`, `expect_cp`.

#### N4 as built (2026-09-23)
Four rooms as specified. Glyphs name the water height: 0, III, VI; the finale's are W, E, =.
Bot: `--bot=9`.
- **4.2:** the dock's marks are 7.6 m from the edge and the basin fills in 1.6 s, so after
  pressing VI there you can't reach the edge in time to hop onto the rising float. The trap
  holds.
- **4.3:** the dock is **beside** the basin (west), outside sheet T's width. Behind it, a tilted
  sheet would catch you on the dock at jump height. T ends at the bars and doesn't `occlude` (a
  short tilted sheet traced back to its plane would hit the south wall). P is roofed at 9 m (in
  the dark, so VI can't be pressed there; above every shadow path). **Bars separate P from Q**:
  the spec's gap was jumpable. P has a one-way way back to the dock.
- **4.4:** beam D is **level** (not 4° down), so from anywhere on float W its shadow clears float
  E's deck and lands on W at 3.85. F lands east of float E's well. The dividing bars reach the top
  of the walls (from float W at high you could otherwise jump them).

---

### N5 · The Clepsydra
*Motto: "The water keeps the hours the sun cannot."*
**New:** `sun_only` on one mark (XII) and `sluice_hold` (the water rises only while a held mark is
held). Everything else is recombined. It's one hall in three acts, with checkpoints at the entrance
(CP0) and on the top gallery (CP1). Target: 15–25 min.

#### Geometry
Room-local, with the origin at the hall center on the ground.

| Part | Spec |
|---|---|
| Hall | x −10..10, z −10..10. Ground at y 0. Roof at y 18, stone. The hall is **in shade**. Entry is a south door at z +10. |
| Column | x −2.4..2.4, z −2.4..2.4. **Bars** on all four sides from y 0 to 14. One opening: a **north doorway at y 12.3–14.3**, leading to gallery **G12** (stone, y 12.3, z 2.4..6), with stairs from G12 up onto the **lid**. |
| Lid | A grate covering the column, top at y 14.0. Above it, the **oculus** in the roof, covered by the **dome** (a shutter, closed). |
| Column water | `sluice_hold` from low (top −0.2) up to 12, at 1.0 m/s. A separate latch **drain** sends it back to low at 1.5 m/s. It starts low. |
| Float | 4.6 × 4.6 deck, with a grate well (1.6) at its center over **XII**. Deck = max(W + 0.3, 0.6). |
| XII | Held mark, **`sun_only`**, 1.0 s hold. It's on the column floor under the well (offset by `shadow_land` for a 14 m drop). **Touching it ends Book II.** |
| Trenches | Hazard water at y −1, filling the strips **east and west** of the column (x ±2.4..±10, z −2.4..2.4). No one can stand in H's band outside the column. |
| **H** | The great sheet mirror in the east wall slot: `needs_sun` (behind **shutter S_H**, closed), `occlude`, a **box** beam heading −X. half_w 2.3 (in z), covering y 0.9 to 17.5. It crosses the trench, the column's bars, the float and the west trench, and throws shadows onto the **west wall** (x −10) at *(your z, your center height)*. |
| **L0** | A thin beam (r 0.45) from a south-wall mirror, heading −Z and tilted down. Its **length stops at the south bars** (so it never owns anyone inside the column). In the jump band from a spot ≈ 2 m south of the bars, its shadow passes the bars and lands on the drained float's deck. Compute with `beam_land`. |

**Marks** (glyph in brackets):

| Mark | Mode | Where | Effect |
|---|---|---|---|
| **Sun** [☉] | latch | SW alcove, under a grate, lit by its own small skylight | opens S_H, so H turns on after warming up |
| Gauge **A** [≈] | held → fill | west wall, z −1.8..−1.2, y 1.0–4.85 | water rises while held; stops at W = 4 |
| Gauge **B** [≈] | held → fill | west wall, z −0.3..0.3, y 4.6–8.85 | 4 → 8 |
| Gauge **C** [≈] | held → fill | west wall, z 1.2..1.8, y 8.6–12.85 | 8 → 12 |
| **Dome** [◯] | latch | west wall, z −0.4..0.4, y 14.3–14.9 | opens the dome over the oculus |
| **Shut** [☉ crossed] | latch | west wall, z 1.2..1.8, **y 16.0–16.8** | closes S_H, so H dies |
| **Drain** [▽] | latch | **on the float deck**, at x 1.5, z −1.5 (1.0 × 1.0), clear of the well | drains the column |
| **XII** | held, sun_only | column floor under the well | the end |

Heights come from one rule: **on the float, your shadow on the west wall is at W + 0.85** (deck
W + 0.3, center + 0.55). Strip tops are placed so the water stops at 4, 8 and 12.

#### Act I: into the column (CP0)
1. The hall is dark, so you have no shadow. The SW alcove has sun: look down at **Sun**. S_H opens,
   and after the warm-up H floods the column in a wall of light. Its shadows land on the west wall,
   so the brass there now means something.
2. From ≈ 2 m south of the column, jump into **L0**. The ring shows gold on the float deck through
   the bars. Cast. You're on the float at the bottom, inside H.
- **The trap:** casting in *before* pressing Sun. The column is dark, you can't cast out, and there
  are bars all round. R costs nothing, because CP0 is right there. That teaches that the light must
  come first.

#### Act II: the gauge
On the float, H owns you, and your shadow sits on the west wall at (z, W + 0.85).
1. Stand in the **z −1.5 lane** of the float. The shadow is on strip A and the water rises. You rise,
   the shadow rises, and the water stops by itself at W = 4, when the shadow reaches A's top.
2. Walk to **z 0**. The shadow enters B, which starts at 4.6, below where you are. The water rises
   to 8.
3. Walk to **z +1.5**. On C it rises to 12. The deck is now level with the north doorway: step out
   onto G12 (CP1).
- **Why it's hard:** it's N3's tracing turned vertical, with the water as your elevator. The player
  must read three brass strips as one broken gauge, and see that *where you stand on the float*
  chooses which strip you're holding. Nobody tells them the strips overlap by 0.25 m on purpose.
  The wall shows it.
- **Stray Minute (optional):** a north doorway at 8.3 into a tiny gallery. Stop at 8 (by staying
  on B), step out, collect, then step back and continue on C.

#### Act III: noon (CP1)
Climb from G12 onto the lid. You're still inside H (the box goes up to 17.5), so your shadow goes
to the west wall, not down. The column below you is still full.
1. Stand on the lid near z 0: the shadow is on **Dome**. The oculus opens, and sunlight pours down
   through the lid.
2. Near z +1.5, **jump**: at the apex the shadow touches **Shut**. S_H closes, and H goes out. The
   gauge strips go dark.
   - **You used the beam's own shadow to put the beam out.**
3. Now the sun owns you. Look down through the lid at the float deck 1.7 m below. Stand over
   **Drain**: the water drains and the float sinks.
4. Stand over the well. Your shadow falls through the lid, through the float's well, and 14 m down
   to **XII**. It holds for one second. The water clock restarts.

**The order trap:** Shut before Dome. H goes out with the oculus still closed. You're in the dark
and nothing works. R restores CP1 (H on, dome closed).

**Also valid:** after steps 1–2, go back down to the float, jump on Drain (the feet rule), ride it
down, and jump on the well over XII (sunlit through the open dome). Both routes need the whole
chain, so that's fine.

**Why XII can't be done early:**
- Before Dome, the column interior has no sun. `sun_only` ignores H and L0.
- Before Drain, XII is under water, so the shadow turns red at the surface.
- Drain can't be pressed while H owns you, because your shadow is on the wall.

So the finale forces this sequence:
light (Sun) → in (L0) → up (gauge lanes) → window (Dome) → put out the borrowed light (Shut) →
empty the clock (Drain) → read the hour (XII).

**Bot:**
`["goto", alcove]`, `["point", Sun, 3]`, `["wait_state", S_H, "open", 3]`, `["goto", L0_spot]`,
`["jump_cast", float, {"verify": float}]`,
`["goto", lane(-1.5)]`, `["wait_state", water, 4.0, 8]`,
`["goto", lane(0)]`, `["wait_state", water, 8.0, 8]`,
`["goto", lane(1.5)]`, `["wait_state", water, 12.0, 8]`,
`["goto", G12]`, `expect_cp 1`, `["goto", lid(0)]`, `["point", Dome, 3]`,
`["goto", lid(1.5)]`, `["jump_press", Shut]`, `["expect_light", "sun"]`,
`["goto", over(Drain)]`, `["point", Drain, 3]`, `["wait_state", water, "low", 12]`,
`["goto", over(XII)]`, `["point", XII, 3]`.

#### N5 as built (2026-09-23)
As specified. Bot: `--bot=10` (it also demonstrates both traps and their resets).
- Glyphs are plain letters: S (H's shutter: the Sun mark opens it, Shut closes it; radio), O (the
  dome), ~ (the gauge), V (drain), XII.
- **XII** is a sun-only latch with a 1 s fill; latching it ends the level (and Book II).
- The gauge's held brass lets go 0.15 s late, so the water stops 0.15 m above each strip's mark:
  the minute's niche sits at 8.45 to match the float's deck.
- L0 has radius 0.3 at 30.8°, and every shadow it throws lands on the float's wood.

---

## 5. Difficulty curve and playtest checklist

| Level | Hardest step | Expected first-time stumbles |
|---|---|---|
| N1 | 1.4: go under the catwalk | tries to jump the 6 m gap; casts on the catwalk mid-span |
| N2 | 2.4: jump out of the up-beam's top | stands on marks; presses V first in 2.3 |
| N3 | 3.4: reading the vertical brass segment | stands at the grate center in 3.2; takes lane B straight |
| N4 | 4.4: realizing α lifts *you* | looks down at HIGH from the dock in 4.2; casts onto P in 4.3 |
| N5 | Act III order, and "put the beam out with its own shadow" | casts into the column before Sun |

For each level, before calling it done:
- [ ] `--bot=N` is green, with `verify` windows ≥ 250 ms on required casts and presses.
- [ ] Every bypass listed in the room's notes is checked with `--probe` or a failing bot route.
- [ ] Hand play (computer-use) from a cold start, logging stumbles.
  - Watch for **accidental solves**: if a room's aha is routinely triggered by wandering, move the
    mark or narrow the beam.
  - Watch for **accidental softlocks** that aren't the designed trap.
- [ ] Each mark's glyph is readable from where the player first sees the mark.
- [ ] Held-mark flicker (N3) reads as a *pulse*, not as a bug. Add a warm-up hum that rises and
  cuts off.

## 6. Deliberately left for later books
These are unused here, and each is enough for its own book:
- the **sun crank** (other hours)
- **pivot mirrors** (laser routing; chaining one mirror's beam into another)
- the **carried lantern**
- lamps and the strongest-light balance points
- clouds and steam (moving and passable shade)
- one-use paper
- sun jars
- crates
- dusk's long-shadow aiming as a puzzle, rather than execution

Book II deliberately keeps to the plumb-line sun, so every horizontal move comes from a mirror.
That constraint is what makes noon feel like its own game.

## 7. Where the systems live (as built)
| System | Code |
|---|---|
| Noon Mark (latch / held, radio, sun_only, fill) | `scripts/props/mark.gd` |
| Mechanism (named states, linked bodies, held → rest_state, continuous level + drain) | `scripts/props/mechanism.gd` |
| Beam `occlude`, `needs_sun` + `warm` + `sun_probe`, `shape = "box"` | `scripts/props/beam.gd`, `shaders/beam_sheet.gdshader` |
| Aim point (`aim`, `aim_kind`, `aim_collider`) | `LightSystem.project` |
| Tick order, checkpoint snapshots, builders (`mark`, `mech`, `gate`, `lift`, `mech_water`, `float_`, `sun_mirror_beam`, `sheet_beam`, `brass_path`, `grate_ramp`, `cam_block`, `hint_if`) | `scripts/levels/noon_base.gd` |
| Bot ops (`point`, `expect_mark`, `expect_state`, `wait_state`, `jump_press`, `walk_hold`, `respawn`, `expect_light`, `expect_minute`, `shot`) | `scripts/qa/route_bot.gd` |
