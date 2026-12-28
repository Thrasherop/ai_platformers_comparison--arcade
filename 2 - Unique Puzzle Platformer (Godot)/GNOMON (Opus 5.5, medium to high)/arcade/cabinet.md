# The box GNOMON stands in

Designed by Claude Opus 5.5 (high), from the game's own files and pictures of it. Modelled by GPT-6.3 Astra (high) with a Blender script, from the brief below. 

**Idea.** The cabinet is the hero himself: Gnomon, the little bronze wedge with a pinhole eye and two stubby legs, grown to 2.3 m and standing on a sundial. From the side, along the aisle, it is a sharp right-triangle blade with a glowing eye. From the front, the screen sits on its sloping back like a sunlit face. On the dial at your feet, its shadow points straight at you and ends in a gold dot, because that is the game's one rule: wherever your shadow falls, you may follow.

**Brief.**
**Big shapes**
- **Sundial disc (on the floor).** A 32-sided cylinder with a 15 mm bevel, centre at (0, 0, 0.12). Radius 0.62 m, scaled in x to 0.70. It runs from y 0 to 0.08, so it spans z −0.50 to 0.74 and x ±0.70.
- **Legs and feet.**
  - Two iron legs, cylinders with r 0.07 and 12 sides, at x ±0.27, z 0.05, from y 0.18 to 0.34.
  - Under each leg, a squashed iron ovoid foot sits on the dial: 0.20 wide, 0.12 high, from z −0.05 to 0.50. The toes poke out just past the plate.
  - These are cute, and they matter: from far away the gap under the body says "this creature walks."
- **Patina plate.** A slab from x ±0.60, y 0.32 to 0.46, z −0.46 to 0.46, with a 30 mm bevel.
- **The bronze wedge (main mass).** Seen from the side it is a right triangle, extruded across x ±0.56. Bevel 15 mm, but keep the edges crisp.
  - Back-bottom corner: (z −0.42, y 0.46)
  - Front-bottom corner: (z 0.42, y 0.46)
  - Apex: (z −0.42, y 2.28). The back edge is truly vertical.
  - The front face is one flat slope that rises 1.82 over a run of 0.84. That is 65.2° from the floor, so it leans back 24.8° from vertical. Its outward normal is (0, 0.42, 0.91).

**On the slope (front)**
- **Screen bezel.** A dark rectangle 0.96 × 0.63, raised 10 mm off the slope. Its centre is at (0, 1.12, 0.115).
- **`screen`.** 0.88 × 0.55, with the same centre and tilt, 3 mm in front of the bezel.
  - The bottom edge sits at about y 0.87, z 0.23. The top edge at about y 1.37, z 0.00.
  - That leaves 8 cm of bronze on each side. Nothing should stick out in front of the screen.
- **Title plaque.** A dark rectangle 0.70 × 0.12, raised 10 mm, 0.48 m higher up the slope than the screen centre. That puts it at (0, 1.56, −0.09).
- **`title`.** 0.62 × 0.085, 4 mm in front of the plaque, with the same tilt.
- Above the title, plain bronze runs up to the apex.

**Sides (the neighbours see these, so they are the character's "face")**
- **Eye.** One on each side face. A round recess with r 0.08, 16 sides and 30 mm deep, at z −0.27, y 1.55. The bottom of the recess is a glowing gold disc, with a bronze lip around it.
  - This is the gnomon's pinhole eye, with sunlight shining through it.
  - It must stay at least 8 cm from the slope edge.
- **Rivets.** Three on each side face: hemispheres with r 0.04, flattened to half depth, in patina. Place them at (z −0.32, y 0.62), (z 0.12, y 0.62) and (z −0.35, y 1.95).

**On the dial**
- **Hour ticks.** Bronze bars 0.09 × 0.02 × 0.025 on the dial top at radius 0.55. Only model the front half: 6 ticks, each pointing at the centre. Leave the frontmost position (straight ahead, at z 0.67) without a tick.
- **The shadow.** A flat dark triangle 2 mm above the dial top. It starts under the plate front at z 0.46, 0.30 wide (x ±0.15), and tapers straight toward the player to 0.06 wide at z 0.64.
- **The sun dot.** A glowing gold disc at its tip: r 0.045, 2 mm high, at (0, 0.083, 0.68).

**Maker**
- **Base inscription.** A dark strip 0.48 × 0.07 × 0.01 on the front face of the patina plate, centred at (0, 0.39, 0.465).
- **`maker`.** 0.40 × 0.045, 4 mm in front of the strip, upright. It is the "engraved on your base" from the game.

**Materials** (all non-glow at the given roughness)
| Material | Colour | Roughness | Metal | Used for |
|---|---|---|---|---|
| bronze | #b8692e | 0.38 | 0.8 | wedge, eye lip, ticks |
| patina | #4f9e88 | 0.7 | 0.2 | plate, rivets |
| iron | #1a1416 | 0.55 | 0.5 | legs, feet |
| dialstone | #e9dcc0 | 0.85 | no | the dial |
| shadow | #2a1a33 | 0.9 | no | bezel, title plaque, maker strip, cast shadow |
| glow_sun | #ffbf4d | – | – | glows: the eyes and the sun dot only |

That makes 6 surfaces, plus the three rectangles.

**Triangle budget** (about 2,000 expected, 5,000 allowed). If you run short, cut in this order: rivets first, then ticks, then the dial down to 24 sides, then the feet simplified. Never compromise these:
- the clean triangle profile with its vertical back edge
- the glowing eyes
- the screen, bezel and title layout
- the shadow and its dot

**Avoid**
- Rounding or softening the wedge into a blob. It is a sharp, heavy blade.
- A sun on a stick, clock hands, numerals or any lettering.
- Glass or a hood over the screen.
- Extra glow strips. The two eyes and one dot are the whole light show; the room's neon will reflect in the bronze.
- Thin spikes at the apex. Keep the 15 mm bevel.
- Making the plate or dial bigger than given, because the dial already touches the limits in x and z.

**Lettering.** {"font": "round", "title_color": "#ffc96b", "maker_color": "#e9dcc0"}

## What the designer said after round 1

VERDICT: change this. The idea mostly works: from the aisle it reads as a big bronze wedge on little legs with a glowing eye, it looks like nothing else in the room, and the screen and title are clean and centred. But four things let it down:
- The bronze shows as flat coral plastic in the purple light, so it looks like a leaning sandwich board.
- The eye, the one feature that says "character", is a tiny yellow lozenge.
- On the floor, the two dark feet, the centred triangle and the dot make an accidental panda face instead of a cast shadow.
- The big triangle has no edges that catch the eye.

CHANGES:
1. **Make the bronze richer.** Change `bronze` to #a65e24, roughness 0.42, metal 0.7. It currently turns salmon pink under the room light and blends into the pink neon. It needs to read as warm, aged metal.
2. **Outline the triangle in verdigris.** On both side faces, add a raised `patina` band 0.05 m wide and 8 mm proud, running inside the edge along the full hypotenuse and the full vertical back edge. That runs from (z 0.42, y 0.46) up to the apex (z −0.42, y 2.28) and down the back edge to (z −0.42, y 0.46). Bevel the band 3 mm and mitre it cleanly at the apex. Seen from the side, this traces the gnomon's triangle in teal against the purple wall; seen from the front, it gives the slab two teal side edges.
3. **Make the eye big and clear.** Move it to z −0.22, y 1.35 on both sides.
   - The glowing `glow_sun` disc gets radius 0.10, recessed 25 mm.
   - Around it, a flat `shadow` (#2a1a33) ring from radius 0.10 to 0.135, flush with the side face, with a 5 mm bronze lip at the outer edge.
   - Use 20 segments. Keep at least 6 cm clear of the slope and back edge and their new patina bands. Shrink the ring, not the glow, if it collides with the bands.
4. **Replace the shadow on the dial with the gnomon's own shadow.** Delete the centred tapered triangle and the centred dot.
   - In their place, a flat right triangle in `shadow` lying 2 mm above the dial top (y 0.082). Its corners are (x 0.05, z 0.46), (x 0.42, z 0.46) and (x 0.05, z 0.70), with the right angle at front-left under the plate edge.
   - Add the glowing `glow_sun` dot (radius 0.045, 2 mm thick, 16 sides) *inside* the shadow at (x 0.14, z 0.56). That is the eye's light carried in the shadow, as in the game.
   - The off-centre, lopsided shape kills the "face" and reads as a cast shadow.
5. **Shorten the feet so they stop reading as eyes.** Each foot runs from z −0.10 to 0.44 (it ends under the plate front), 0.18 wide, 0.11 high, with the toes turned outward 12° (left foot to −x, right foot to +x). Legs and x positions stay the same. They should read as stubby feet in the gap under the plate, not as two dark blobs lying on the dial.
6. **Shade the frontmost ticks.** Move the hour tick nearest the shadow's front tip (the one at about x 0.0–0.1, z 0.67), if one exists, so it doesn't sit under the shadow. Keep the other ticks as they are; they look good.

## What the designer said after round 2

VERDICT: change this. It now works: the teal edges trace the gnomon's triangle against the purple wall, the big gold eye reads from the aisle, and the shadow with its dot no longer makes a face. One thing is still wrong: in the room the bronze still reads as flat coral paint, too close to the pink neon and the red-orange of the cabinet next to it.

CHANGES:
1. Change `bronze` to #b07020 (yellower and deeper, so the purple light pulls it toward bronze rather than salmon), roughness 0.36, metal 0.75. Change nothing else.
