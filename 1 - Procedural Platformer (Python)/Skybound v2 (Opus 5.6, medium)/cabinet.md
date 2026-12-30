# The box Skybound v2 stands in

Designed by Claude Opus 5.6 (high), from the game's own files and pictures of it. Modelled by GPT-6.3 Astra (high) with a Blender script, from the brief below. 

**Idea.** The box is the updraft, one of the ways up in v2's climb. A big square fan lies on the floor, and the air it throws up has become one enormous solid ribbon that corkscrews to the ceiling with the screen riding in its coil. Skybound v2 is no longer a run along islands but a climb. In this column of air you step in, ride up past the gold coins and steer out, so you stand at the fan's edge and play where the wind would carry you.

**Brief.**
**Overall form.** Three big shapes: a heavy square fan base, one wide ribbon spiralling up from it, and a dark screen panel held inside the spiral. From 10 m it should read as a giant corkscrew of wind standing on a fan. Total size: x ±0.71, y 0 to 2.28, z -0.48 to 0.68.

**1. Fan base**
- Earth block: x ±0.66, z -0.46 to 0.66, y 0 to 0.22, bevel 0.02.
- Metal plate on top: x ±0.68, z -0.48 to 0.68, y 0.22 to 0.30, bevel 0.015.
- Round well in the plate, centre (x 0, z 0.10), radius 0.50, floor at y 0.20. The floor is a glowing disc of radius 0.46.
- Dark ring around the well: radius 0.50 to 0.57, top at y 0.34, 28 sides.
- Four broad blades in a cross, turned 20° so they aren't square to the front. Each is 0.36 long, 0.20 wide and 0.035 thick, pitched 25°, centred at y 0.33. The light must show between them.
- Dark hub: radius 0.11, y 0.22 to 0.40, with a softly domed top.
- One chunky hexagonal bolt on each plate corner, radius 0.045, height 0.025.

**2. Wind ribbon (the most important shape)**
- One continuous band, 0.18 high and 0.06 thick, standing upright with its broad side facing outwards. Bevel the edges.
- Path, with angle a = 0 at the front and rising towards +X: x = Rx·sin(a), z = 0.08 + Rz·cos(a), y = 0.62 + 1.36·a/360.
- Run a from -70° to 410°, about 48 segments.
- Rx grows from 0.44 at -70° to 0.64 at 60°, then slowly to 0.67 at the end. Rz grows from 0.38 to 0.50 by 0° and stays there.
- Taper the height to a blunt point over the first 40° (as if thrown off the blades) and the last 40°.
- It therefore crosses the front twice: below the screen (y 0.62 in the middle) and above it (y 1.98 in the middle). In between it passes behind the panel. It must never cross the front between y 0.90 and 1.70.
- Along its lower edge, on the outside, runs a glowing strip 0.045 high, standing 0.01 proud and following the full length.

**3. Screen panel**
- Slab 1.06 wide, 0.80 high, 0.08 thick, bevel 0.02. Its front face is centred at (0, 1.30, 0.17), and the whole panel leans back 10°.
- The front is one flat dark face, with no raised frame.
- Behind it, a metal shell tapers from 0.90 x 0.62 to 0.28 x 0.16 and touches the ribbon at (0, 1.30, -0.39). The ribbon carries the panel, so there is no post or leg.

**4. Rectangles.** All lean back 10° with the panel, 5 mm in front of its face.
- `screen`: 0.92 x 0.575, centre (0, 1.291, 0.177).
- `title`: 0.72 x 0.10, centre (0, 1.631, 0.117).
- `maker`: 0.42 x 0.045, centre (0, 0.956, 0.236).

**5. Details**
- Two gold gems, eight-sided double pyramids 0.20 wide and 0.26 high, floating upright. One is under the ribbon at lower right (0.40, 0.53, 0.42). The other is above it at upper left (-0.40, 2.13, 0.48).
- Three upright jets of air between fan and panel, 0.06 square with pointed tops, at x -0.26, 0 and 0.26, z 0.02. They start at y 0.44 and end at 0.74, 0.86 and 0.79.

**Materials (seven)**

| Name | Colour | Roughness | Metal | Used for |
|---|---|---|---|---|
| wind | #CFEFFA | 0.5 | no | ribbon, blades |
| glow_air | #8CF0FF | – | – | ribbon strip, well floor, jets |
| glow_gold | #FFD133 | – | – | gems only |
| earth | #7B5A3A | 0.9 | no | block |
| metal | #AAB2BF | 0.45 | yes | plate, bolts, shell |
| dark | #29333F | 0.6 | no | ring, hub |
| navy | #1B2440 | 0.7 | no | panel |

**If triangles run short.** Aim for about 3,500. Keep the ribbon smooth and the blades thick. Drop the bolts first, then the jets, then the small bevels.

**Avoid**
- A thin, wiry spiral: it is a broad band, like a slide.
- A glowing ribbon body: only the strip glows, or it outshines the screen.
- A second ribbon, transparent parts, grass, trees, islands, floating platforms, a hammer or creatures.
- Anything in front of the screen, title or maker.
- Lettering of any kind.

## What the designer said after round 1

VERDICT: change this. The corkscrew around the screen reads at once and looks like nothing else in the room. But the fan that explains it is lost, pale blades on a pale glowing floor, and the three jets look like fence pickets.

CHANGES:
1. **Make the fan readable (most important).**
   - Well floor: change it from glow_air to dark #29333F.
   - Light: put a glowing ring (glow_air) inside the well, against its wall, radius 0.45 to 0.50, y 0.24 to 0.28.
   - Blades: keep them in wind #CFEFFA, but make them bigger and paddle-shaped. They run from radius 0.09 to 0.44, 0.15 wide at the hub and 0.27 at the tip, 0.04 thick, pitched 20°, centred at y 0.31. All four must be joined to the hub, evenly spaced and clearly seen as one propeller against the dark floor.
2. **Remove the three upright jets.** The space between fan and panel should be open, so that the screen seems to ride on the ribbon.
3. **Move the lower gem.** It now looks stuck to the ribbon's edge. Put it inside the coil at (-0.26, 0.745, 0.30), same size, touching neither ribbon nor panel. The upper gem stays where it is.
4. **Improve the ribbon's two ends and let it swell.**
   - Start: at a = -55° instead of -70°, so that it no longer cuts into the blades. Taper it to a point over the first 35°.
   - Height: 0.18 up to a = 180°, growing evenly to 0.24 at a = 330°.
   - End: the top now looks sawn off. From a = 350° to 410°, narrow it smoothly to a rounded tip about 0.03 high and 0.03 thick. The glowing strip narrows with it and ends at the tip.
   - Keep the path the same, and everything below y 2.29.
5. **Give the base the game's colours.** It is now a plain pinkish box with a pale lid.
   - Earth: darken it to #5E3D24, y 0 to 0.16.
   - Grass: add a band above it, x ±0.675, z -0.475 to 0.675, y 0.16 to 0.22, bevel 0.015. It is a new material, grass #5DB03A, roughness 0.9, not glowing.
   - Metal: darken it to #6F7A8C, so that the ring of light and the ribbon stand out against it.
6. **Remove the four corner bolts.** They look like stray chips on the plate.
