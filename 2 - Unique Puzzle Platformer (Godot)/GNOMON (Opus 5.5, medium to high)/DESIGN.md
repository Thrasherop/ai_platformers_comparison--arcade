# GNOMON
### *"Wherever your shadow falls, you may follow."*

A 3D precision platformer about the little bronze blade that casts the shadow on a sundial.

---

## 1. Ideation log (what was considered, and why it was cut)

| Idea | Why it was rejected |
|---|---|
| Time-clones / record-and-replay | Braid, Chronotron, The Swapper. Well trodden. |
| Gravity flipping / wall-walking | Mario Galaxy, VVVVVV, Tilt games. |
| Solid-sound / echolocation reveal | Stifled, Perception, "Echo" games. |
| Walk *as* a shadow on walls | Contrast, Lost in Shadow, Schim. |
| Your motion trail hardens into a ribbon | Promising, but tends to collapse into "double jump with extra steps". |
| Pocket / release momentum vectors | Elegant energy-conservation puzzles, but abstract and hard to *feel*. |
| Perspective scaling / folding the world | Superliminal, Fez, Paper Mario. |

**The idea we kept: you teleport to where your own cast shadow lands.**
It isn't "teleport into shadows" (Aragami, Dishonored) and it isn't "be a shadow" (Contrast, Schim).
You are a solid body. Your shadow is a *projection* of you, defined by the light, and it is always
somewhere else. Whoever controls the light controls where you can go. Standing still, jumping, walking
toward a lamp: every one of those moves your shadow in its own 3D way, and the whole level design
grows out of that geometry.

The fiction had to justify the mechanic rather than decorate it. **A gnomon is an object whose only
purpose is to cast a shadow.** That makes it the one thing in the world that would learn to step into
its shadow.

---

## 2. Theme & narrative

The hill town of **Cadran** is built by people who love the sun a little too much. Every wall carries
a sundial, every doorstep is engraved with hour-lines, and bedsheets dry on lines strung between
roofs. On top of the bell tower sits the **Great Dial**, the one the whole town sets its day by.

Last night a storm tore the Great Dial's **gnomon** free and flung it up to the ridge above the
town. A sundial with no gnomon can't tell the hour.

You play the gnomon: a small bronze wedge with a verdigris patina, two stubby legs, and a pinhole
eye. Light shines *through* the eye, so your shadow always carries one bright dot. The walk home
takes one whole day, from dawn to midnight, and the sun keeps moving the whole time. Since your only
way across the world depends on where the light is coming from, **each hour of the day plays like a
different game.**

Nobody tells the story in dialogue. It comes through:
- **Hour cards.** Every level opens on its hour and a sundial motto, in the tradition of mottos carved
  into real dials. (All of ours are original.)
- **Inscriptions.** Small plaques on walls that fade in as you pass. They're the town's quiet voice:
  notes from the people who built the dials, grumbling about the storm, a child's graffiti.
- **The world itself.** Laundry still swaying from last night's wind, a lighthouse that has never
  worked in daylight, lanterns lit one by one as the evening comes on.
- **Ending.** At midnight the gnomon climbs the tower, under moonlight and lanterns, and clicks back
  into the Great Dial. The final shot is the next morning's first sunbeam laying a shadow on the
  numeral **I**. Order is restored by an object going back to the job it loves, not by a hero saving
  anyone.

---

## 3. The novel mechanic: CAST

> Press **Cast** and you dissolve, then stand back up *out of your own shadow*.

### Rules (in the order a player learns them)
1. **Your shadow falls away from the light.** The shadow point is where a ray from the light, through
   your body, lands on a surface. A low sun throws your shadow a long way; a noon sun drops it
   straight down.
2. **Moving your body moves your shadow, and the light amplifies it.** Under a sun 14° above the
   horizon, a 2 m jump moves your shadow about **8 m**. Jumping becomes aiming.
3. **You need to be lit.** If something stands between you and the light (a rock, a roof, a passing
   cloud), you have no shadow and can't cast.
4. **Your shadow has to land on a floor.** Walls and void don't count. Hazards ("gloom", spilled
   night-ink) show your shadow in red.
5. **One cast per airtime.** It recharges when you touch ground or a **Glint** (a floating mote of
   sunlight, Celeste-dash style).
6. **Momentum carries through.** Horizontal velocity is kept, and falling speed is cancelled on
   arrival, which gives a beat of hang time.
7. **Translucent materials.** Cloth and paper catch your shadow, and you come out on the *far side*,
   through the sheet. **Grates** let light straight through: your shadow falls to whatever is below
   the grate, and you follow it through the bars.
8. **Other lights.** Lanterns (point lights) throw your shadow radially away from themselves; a lamp
   *below* a paper canopy throws it *upward*, and that's how you climb. Brass **mirrors** bend
   sunlight into beams with their own direction. At night the **strongest light touching you** owns
   your shadow.

### Why it produces skill expression
- **Aim is a function of body position and time.** Mid-jump, your shadow sweeps across the world. You
  release Cast when it crosses the target. How fast it sweeps depends on the sun: at dusk it's fast
  and demanding, at noon it barely moves.
- **Chains.** Cast, keep your momentum, jump, grab a Glint, cast again. Expert routes string
  together several shadows without touching ground.
- **Reading light.** Moving clouds, swinging lanterns, a sweeping lighthouse. The *geometry of the
  light* becomes a moving obstacle.

### Fairness systems (slightly kinder than Celeste)
- **The shadow has width.** Five rays sample the shadow; if *any part* of your shadow touches a
  valid floor, the cast succeeds and snaps onto it.
- **A readable marker.** The shadow is rendered as a silhouette decal projected along the real light
  direction. It glows **gold** when a cast is valid, turns **grey** when invalid, **red** over
  hazards, and dims when you have no charge.
- Coyote time 110 ms, jump buffer 130 ms, cast buffer 80 ms, instant respawn (~0.4 s), dense
  checkpoints.
- Every timing window in a required route is designed to be **≥ 120 ms**. A route-bot (see §7)
  measures the real windows.

---

## 4. Controls

| Action | Keyboard / mouse | Gamepad |
|---|---|---|
| Move | WASD | Left stick |
| Jump (hold for height) | Space | A / Cross |
| Cast | Shift, J, or Right Mouse | X / Square, RT |
| Camera | Mouse, or arrow keys | Right stick |
| Respawn at checkpoint | R | Back |
| Pause | Esc | Start |

Movement numbers: run speed 7 m/s, ground acceleration 70 m/s², full jump 2.0 m (apex at 0.35 s),
tap jump ≈0.8 m, rising gravity 32, falling gravity 48, terminal velocity 24 m/s.

---

## 5. Levels: six hours of one day (target 30–45 minutes for a first run)

Each level is one hour. The sun's position is the level's "rule", and each level adds one new idea
on top of the previous ones.

| # | Hour | Place | Sun | New idea | Escalation |
|---|---|---|---|---|---|
| 1 | **Dawn** | The Ridge | 14° from the east, long shadows | Cast, shadow amplification by jumping, shade blocks casting, Glints | Casts across gaps, then jump-timed casts, then a chain over the gorge |
| 2 | **Morning** | The Laundry Terraces | 32° | Cloth: shadows land on sheets and you come out through them. Sheets slide along washing lines | Moving targets, cloth awnings, casting *through* walls of laundry |
| 3 | **Noon** | The Cistern | 86°, nearly overhead | Grates (light passes, you can't), brass mirror beams bend light sideways, floor mirrors throw light **up** through paper | A vertical descent into the cistern, then a climb back out on upward shadows |
| 4 | **Afternoon** | Cloudbreak Aqueduct | 40°, moving clouds | Clouds put you in shade, so casting depends on the cloud gaps | Timing over a long aqueduct and water-wheel platforms |
| 5 | **Dusk** | The Long Shadow (rooftops) | Sets **as you progress**, 24° down to 3° | Shadow reach grows through the level until single casts cross whole streets | Hyper-sensitive aiming by the end, and the first lanterns come on |
| 6 | **Night** | Lantern Night & the Bell Tower | Moon plus lanterns | Point lights (radial shadows), swinging lanterns, paper lanterns for climbing, the lighthouse sweep | Every rule combined in the climb up the tower |
| — | *Next morning* | The Great Dial | — | Epilogue | The first shadow falls on **I** |

Optional collectibles: **Stray Minutes**, small ticking brass minute-marks hidden behind harder
optional routes (Celeste strawberries). Counted per level and shown on the pause and end screens.

---

## 6. Aesthetics

- **Rendering:** Forward+, soft directional shadows, SSAO, glow, volumetric fog for god-rays at dawn
  and dusk, filmic tonemapping, and a sky, fog and colour grade tuned per hour.
- **Palette by hour:** Dawn is peach and lavender. Morning is whitewash and cobalt. Noon is bleached
  and high-contrast. Afternoon is honey with cloud shadows. Dusk is crimson and violet. Night is deep
  blue with warm lantern pools.
- **Materials:** whitewashed stucco, terracotta, sandstone, brass with verdigris, cloth and paper
  lit from behind.
- **Assets:** the gnomon character, sundials, lanterns and props built procedurally in **Blender**
  (Python, headless) and exported as glTF.
- **Audio:** all synthesized offline in Python (bells, plucks, cloth whooshes, a clock-tick rewind on
  death). The music is **generative and in-engine**: a pentatonic/modal sequencer over a drone, one
  mode per hour, and **every cast plays a note in the current key**, so a good chain sounds like a
  phrase.

---

## 7. Engineering & QA plan

- The **level builder DSL** (`LevelBase`) builds geometry from data: `block`, `cloth`, `grate`,
  `mirror_beam`, `lamp`, `glint`, `checkpoint`, `mover`, `cloud`, `plaque`, `goal`.
- The **LightSystem** holds the sun, lamps and beams. It works out which light dominates the player,
  whether the player is lit (occlusion ray), and runs the 5-ray shadow projection.
- The **route-bot** is a headless autopilot that plays each level from scripted *intent* ("jump
  toward X, cast when the shadow touches platform Y"). It reports pass/fail per segment and
  **measures the width of every cast window in milliseconds**, so difficulty is checked against
  human reaction times, not the AI's.
- **Headless smoke tests:** each level builds, the player spawns, there are no script errors, and
  every checkpoint is reachable.
- **Final playtest:** the game is played directly with keyboard and mouse through computer-use,
  under the latency exception rules in the brief.

The brief mentions a dual-compute setup. This agent is running directly on the local machine
(i7-12650H / RTX 3070 Laptop). Long jobs like Blender asset generation and audio synthesis run as
background processes while engine code is written in the foreground.

---

## 8. Playtest report (hands-on, keyboard via computer-use)

All six hours were played by hand, from the title screen through the ending, then the new
sections were re-played after the changes. Clear times from the first run (reached by retrying;
Noon's is from the landing checkpoint onward, because the ferry dismount was bypassed):

| Hour | Time | Falls | Notes |
|---|---|---|---|
| Dawn | 2:44 | 0 | Too gentle, so **The Needles** was added (a hop-cast plus a mandatory rising chain) |
| Morning | 1:18 (clean run) | 0 | Several fairness fixes (below); **the drying yard** added |
| Noon | 1:10 (from landing) | 0 | Sun Well was trivial, so it became a **spiral** and gained a **swinging mirror** |
| Afternoon | 6:00 | 7 | Best rhythm in the game: four run-jump-casts in about 5 s |
| Dusk | 3:59 | 2 | Growing reach plus hop-aiming works exactly as designed |
| Night | 5:44 | 0 | The lamp-cart cast (about 20 m) is the showpiece |

### What the playtest changed
- **Readability:** the aim line now shows even when the shadow lands nowhere. The HUD shows an
  "eclipsed" pip when you're in shade (clouds over gaps were invisible otherwise). Cloth dissolves
  with an ordered dither between the camera and the gnomon. Warm lanterns mark the ferry dock.
- **Fairness:** checkpoints respawn you *beside* the hour-stone (you used to spawn facing into it)
  and have a larger trigger. Morning's post-sheet terrace moved closer, so the right moment to cast
  is no longer a hidden, strict constraint. Glint rows span the whole washing line. The valley
  floor is below the kill plane (it used to strand you alive).
- **Exploits removed:** a stale physics overlap let a glint refill you *after* you'd cast away from
  it. The Sun Well's upward light could throw your shadow 17 m through the spiral. Lights now have
  a crisp-shadow range.
- **Bugs:** the pause key was swallowed by focused menu buttons, and paused levels couldn't be
  unpaused with the keyboard. Grabbing the mouse sent a camera jump. The goal dial rim was a step
  you couldn't walk onto.

### Latency exception
My observe→act loop is roughly 2–7 s, with about 70–100 ms of jitter per key action. For short
timing windows I used the cast buffer (press Jump and Cast together, or tap Cast repeatedly), which
any player can also use. **One obstacle was bypassed:** the Noon ferry's step-off (a 2.2 s dock
pause, comfortable for a human). I started from the landing's hour-stone with `--cp`. Its timing
was **not** changed; I only added a readability cue (the dock lanterns). No jump arc, window or
speed was loosened for my latency. The changes in Morning and Noon fix problems a human would hit
too (unreadable cast timing, a trivial climb).

### Difficulty
The narrowest mandatory windows are the early rising casts in Dawn's finale, about 100 ms, but the
cast buffer makes them a chord press rather than a reflex test. Everything else lands at 267–650 ms
of true success window. Expected first playthrough: about 30–40 minutes.
