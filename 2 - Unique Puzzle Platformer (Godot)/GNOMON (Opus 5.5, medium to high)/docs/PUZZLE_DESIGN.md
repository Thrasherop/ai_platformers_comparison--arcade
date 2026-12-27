# GNOMON: puzzle design (next phase)

## Where we are
The six existing hours are a **tutorial arc**. Each one teaches a rule of Cast (see MECHANICS.md)
and tests it mostly with **execution**: timing, aim, momentum. The next phase is levels that test
**thinking**.

## The core insight
Where your shadow lands is a function of three things:

> **shadow = f(your body, the light, the geometry)**

In the tutorial the player controls **only their body**. The light is fixed, or moves on its own
schedule (clouds, swinging mirror, lighthouse), and the geometry is fixed.

**Puzzles come from handing the player control of the light and the geometry**, and from goals
other than "reach that platform" (use your shadow to *do* something). Every puzzle idea below is
one of those.

## Design principles
1. **Separate thinking from execution.** Puzzle rooms use generous timing (≥ 300 ms windows, or
   none). Difficulty comes from logic, not reflexes. Keep execution challenges for the corridors
   between puzzles, if at all.
2. **One "aha" per room.** Teach (safe, obvious), then test (needs the idea), then twist (the idea
   in a new context, or combined with an old one). 3–5 rooms per new interactable, then a
   combination room.
3. **Everything readable before commitment.** Light sources are visible. Beams have visible shafts.
   The shadow marker already previews the result of a cast, so lean on it: the player can
   experiment with aiming for free. Real decisions should be **commitments**: casting, placing a
   lantern, tearing paper, spending a glint.
4. **No softlocks.** Every manipulable object resets on respawn (`reset_dynamic()`), or a visible
   **reset bell** in each room restores it. Respawn (R) must always be a full, cheap reset.
5. **Honor the fiction.** A gnomon exists to cast shadows that tell the time. The best puzzles are
   about putting a shadow on the right hour.
6. **Bot-verify every solution.** Each puzzle's `route()` is its canonical solution. If the bot
   can't express it, add a bot op; don't skip verification.

---

## New interactables to build (in suggested order)

### 1. Hour-lock (thematic keystone, build first)
A floor dial with hour marks. A door or mechanism opens when **the gnomon's shadow falls on the
marked hour** (a specific wedge), for example while you stand still for 0.5 s.
- Implementation: an Area or rect on the dial. Each tick, test whether `player.shadow.point` (any
  kind, or only valid floor) lies inside the target wedge. A signal fires on hold.
- Puzzles: you must find *where to stand, and how high*, so your shadow reaches the mark. Raised
  plinths, jumping, lanterns at other heights, and the sun's angle all change it.

### 2. Sun crank / hour lever
A pedestal you turn (new `interact` action) to set the **local sun** to one of N preset hours:
dawn east, noon, dusk west, and so on.
- Implementation: `set_sun_angles()` on interact, with the new sun direction eased over ~0.5 s. The
  state is saved with the checkpoint. The existing clouds, shadows and occlusion all just work.
- Puzzles: "which hour gets me there?"; sequencing (set noon to drop through grates, but the crank
  is up top, so set it before you descend); rooms where different hours open different routes and
  you need two of them in the right order.

### 3. Pivot mirrors
Mirrors you rotate in 45° or 90° steps. They redirect a sun shaft into a beam (the existing `Beam`
already owns your shadow inside it).
- Implementation: a mirror node with a discrete angle. The beam's `dir` is the reflection of the
  incoming light. Chains of mirrors are a laser-routing puzzle. Beams can also hit **light
  sensors**.
- Puzzles: route light into a dark room so you can cast there at all; aim the beam so its shadow
  direction points at the exit; one mirror serves two purposes and must be toggled mid-route.

### 4. Carried lantern
Pick up a lantern (interact) and put it down anywhere. A placed lantern is a normal `Lamp`, so its
shadows point away from it.
- Rule proposal: **you can't cast while carrying it**, because the light is on you and you have no
  shadow. And **casting leaves it behind.** That makes placement a real commitment.
- Implementation: a Lamp parented to the player (with a `zone` that excludes the carrier) or placed
  in the world. Strength rules already arbitrate against the sun and moon.
- Puzzles: plant the lamp low behind you to throw a long shadow in a direction no fixed light
  allows. Ferry puzzles where the lantern can only cross by walking. Two lanterns and one hand.

### 5. Light sensors & shade sensors
- **Sun plate:** active while lit, by the sun or a beam.
- **Shade plate:** active while *shaded*. The gnomon's own body can shade it: stand between the
  light and the plate. Very on-theme.
- Implementation: an occlusion ray from the sensor to the light source (like `dominant_light`),
  which checks both world occluders and the player capsule.

### 6. Shutters, blinds and paper that tears
- **Shutters:** a lever toggles skylights or blinds, which changes which areas are lit (cistern
  style).
- **One-use paper:** a screen that tears after you pass through it once, so it no longer catches
  shadows. That makes order-dependent "graph" puzzles.

### 7. Sun jars (non-respawning glints)
Glints that don't come back until respawn. Routes need exactly N mid-air casts, which turns into
resource planning.

### 8. Pushable crates / blocks
Push them to cast shade on a sensor, block a beam, or become a floor for your shadow. Keep them
grid-snapped for readability.

---

## Puzzle sketches (with solutions)
Each is one room. The mechanic tags show what's needed.

1. **The first lock** (hour-lock). A plinth stands in front of a floor dial, with a dawn sun. Your
   shadow reaches mark III only when you stand on the plinth. *Twist:* the plinth is across a gap
   you cast to from a ledge whose shadow would land on mark I, the wrong hour, which rings a
   "wrong" bell.
2. **Taller than you are** (hour-lock + jump). The mark is only reachable by the shadow at the apex
   of a full jump. The lock accepts a 0.2 s touch, so time the apex over the mark.
3. **Two hours** (sun crank). A grate floor leads down to the exit, and a ledge leads across a
   chasm. At noon you can drop through the grate but can't cross back; at dawn you can cross but not
   drop. Solution: dawn to cross, crank to noon on the far side, drop.
4. **The crank is upstairs** (sun crank, sequencing). The only crank is on the upper floor. Leaving
   at the wrong hour strands you; the reset bell is the safety net. Solution: set dusk *before*
   descending, because the lower room needs long shadows.
5. **Relay** (pivot mirrors). A dark hall lit only by one skylight. Rotate three mirrors so the
   beam passes over the stand spot and points toward the exit ledge. A wrong alignment lights a
   sun plate that closes a gate: a red herring with feedback.
6. **Eclipse** (shade sensor). A door stays closed while its sensor is lit by a beam. Stand in the
   beam to shade the sensor and the door opens. But standing there aims your shadow into a wall, so
   you need a lantern placed to the side to take over (strongest-light rule) while your body still
   blocks the beam.
7. **Lantern ferry** (carried lantern). Carry the lantern across a narrow beam-walk; you can't cast
   while carrying. Put it down at knee height behind you, cast across the chasm, and the lantern is
   left behind. The next chasm needs a light too: its lantern hangs from a crane you trigger with an
   hour-lock using the first lantern's shadow.
8. **Strongest light** (two lamps with toggles). Two lamps at different energies. Walking toward
   one hands your shadow to it. Toggle one off to force the other. The exit needs a shadow pointing
   *between* both lamps' natural directions, reached by standing at the balance point where they
   hand over.
9. **Paper maze** (one-use paper). A 3×3 grid of hanging screens; each tears after one pass. Reach
   the exit cell with the screens in the right order, like a Hamiltonian-path mini-puzzle, with a
   reset bell.
10. **Sun jars** (limited glints). A route with 4 required mid-air casts and only 3 jars. The 4th
    is possible from a moving platform's floor if you notice it.
11. **Clockwork** (hour-lock + moving light). A lighthouse-style sweeping lamp. Each lock mark is
    only reachable when the beam points from the right side. Three marks must be hit in order
    before the gate closes.
12. **The Great Lock** (finale, everything). A giant floor dial whose 12 marks each open part of
    the way up a tower. You set the hour with the crank, carry the lantern, route mirrors, and
    finally put the shadow on **XII**.

## Suggested structure: *Book II: The Workshop*
After the tutorial day, the gnomon is home. The town's **clockmaker's workshop** is a hub with doors
to puzzle wings: **Locks, Cranks, Mirrors, Lanterns**. Each wing has 4–6 rooms and restores one of
the town's small sundials, which unlocks the final **Great Lock**. Reuse the tutorial's hour
palette, one hour per wing, so each wing keeps the visual identity that already works.

## Engineering checklist for the puzzle phase
- [ ] `interact` input action (E / gamepad Y) and an `Interactable` base: prompt label, highlight
      when in range, `state`, `reset()`.
- [ ] State-driven mechanisms: doors, lifts and cranes that ease between states based on
      `level_time` and the time the state changed. Don't use tweens, or the bot's rewind breaks.
      Include puzzle state in `_snap()` and `_restore()` in `route_bot.gd`.
- [ ] DSL helpers: `hour_lock(pos, radius, target_mark, on_open)`, `lever(pos, on_toggle)`,
      `sun_crank(pos, hours)`, `mirror(pos, angles)`, `sensor(pos, kind)`, `reset_bell(pos)`,
      `door(pos, size)`.
- [ ] Carried lantern: a Lamp reparented to the player, the cast rule while carrying, and dropping
      on cast.
- [ ] Save puzzle state on checkpoint activation and restore it on respawn. Or deliberately reset
      rooms, which is simpler and usually better.
- [ ] Bot ops: `["interact"]`, `["set", node, prop, value]`, `["expect_state", node, value]`.
- [ ] UI: a small prompt ("E  turn the crank"). The hour-lock shows a faint highlight on the target
      mark and a chime when the shadow touches it.
