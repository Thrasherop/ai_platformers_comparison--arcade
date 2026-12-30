# The box SKYHOP stands in

Designed by Claude Opus 5.5 (high), from the game's own files and pictures of it. Modelled by GPT-6.3 Astra (high) with a Blender script, from the brief below. 

**Idea.** The box is the end of a SKYHOP level. A thick green checkered platform floats over a pool of deadly water, and on it stands the exit portal: a chunky pale-grey frame with a mint glow inside. The screen is the portal surface itself, and a gold coin turns above it. It's the moment every run aims for, built from the game's own boxes and colours.

**Brief.**
Everything is made of sharp boxes with small 10–15 mm bevels, as in the game, where the whole world is boxes. The silhouette has three parts: a low flat pool at the bottom, a dark gap, then a thick slab with a square gate on it and a gold diamond on top.

1. Pool (deadly floor): a tray, x −0.72…0.72, z −0.48…0.74, y 0…0.10. It has a 0.05 m rim in `core_dark`. Inside, the water surface sits at y 0.08 in `water`.
2. Hidden core: a box, x −0.40…0.40, z −0.38…0.28, y 0.10…0.74, in `core_dark`. It is set well back, so in the dark room the slab seems to float above the water. Keep this gap open and empty.
3. Floating platform: a slab, x −0.70…0.70, z −0.46…0.62, y 0.74…1.08. The sides are `grass_side`. The top is a 4 × 3 grid of tiles (0.35 × 0.36 m) in checker order, `grass_a` and `grass_b`, raised 5 mm. Every tile meets the next with a small bevel.
4. Blob shadow: a flat 12-sided disc, diameter 0.24, 3 mm above the slab top at x 0.14, z 0.38, in `core_dark`. It's the player's landing shadow and rewards a close look.
5. Exit portal frame (`frame`): two pillars, 0.15 wide (x ±0.48…±0.63), z −0.10…0.12, y 1.08…1.70. A lintel lies across them: x −0.66…0.66, y 1.70…1.88, same depth. The opening is 0.96 × 0.62 and reaches right down to the slab top, like a doorway.
6. Portal glow: the four inner faces of the opening, from z 0.06 to 0.12 only, in `glow_portal`. It makes a mint rim around the screen.
7. Coin: a flat square tile, 0.22 × 0.22 × 0.055, standing on one corner like a diamond. It is turned 35° about Y, centred at x 0, y 2.08, z 0.01, floating free above the lintel, in `glow_coin`.

Screen: 0.88 × 0.55, centre (0, 1.375, 0.06), upright, facing +Z, inside the frame opening. Nothing is in front of it. Its bottom edge (y 1.10) sits just above the slab top.

Title: 0.84 × 0.14, centre (0, 0.91, 0.624), upright on the plain front face of the slab (`grass_side`, dark).

Maker: 0.50 × 0.05, centre (0, 1.79, 0.124), on the plain front face of the lintel (`frame`, light).

Materials (none are metal):
- `grass_a` #66b352, roughness 0.8
- `grass_b` #579a45, roughness 0.8
- `grass_side` #2f5e28, roughness 0.85
- `frame` #d9d9e6, roughness 0.6
- `core_dark` #140f1c, roughness 0.9
- `water` #1e56b0, roughness 0.1 (glossy, so it picks up the room's neon)
- `glow_portal` #4dffcc (glows)
- `glow_coin` #ffd926 (glows)

Only the two glow materials shine; nothing else does.

If triangles run short: this design needs well under 2,000, so it shouldn't happen. If it does, first drop the tile bevels and make the top one slab with flat inset tiles, then make the shadow disc 8-sided. Never give up the floating gap, the frame's chunky proportions, the mint rim or the coin.

Avoid:
- a rocky or rounded floating-island underside, grass tufts, trees
- stairs or extra stepping-stone platforms (a box like that exists already)
- a round or arched portal
- thin posts, cables or anything that hangs
- glass, lettering, textures
- any glow on the slab or the pool
- making the coin a cube: it is a thin tile on its corner

## What the designer said after round 1

VERDICT: change this. The colours, the coin and the big gold SKYHOP on the slab work well. But the slab doesn't float: it sits on a big black box like a lectern. And the white frame tightly around the screen reads as a TV on a desk, not as the exit portal.

CHANGES:
1. **Make the platform float.** Shrink the hidden core to x −0.14…0.14, z −0.44…−0.20, y 0.10…0.74, still in `core_dark`. It should be a narrow post at the back that you hardly see from the front, so there's a dark, open gap between the water and the slab's underside. This is the most important change.
2. **Make the gate a doorway with a portal inside.** Make the pillars taller (y 1.08…1.90, same x and z) and move the lintel up to y 1.90…2.04 (x −0.66…0.66). Fill the whole opening (x −0.48…0.48, y 1.08…1.90) with one flat panel in `glow_portal` (#4dffcc) at z 0.05, just behind the screen. Remove the separate glowing reveal faces, because the panel replaces them. The mint field should be larger than the screen, about 0.2 m of glow above it and a little on the sides and below, so it reads as a glowing portal with the game showing inside.
3. **Move the screen and maker up to match.** Screen: same size 0.88 × 0.55, centre (0, 1.40, 0.06), upright. Maker: same size, centre (0, 1.97, 0.124) on the lintel front.
4. **Make the coin smaller and lower so it fits under 2.3 m.** Tile 0.18 × 0.18 × 0.05, still on its corner, turned 35° about Y. Centre (0, 2.16, 0.01). The top must stay below 2.29.
5. **Make the checker visible.** In the room's purple light the two greens merge into one. Change `grass_a` to #7fd05f and `grass_b` to #4a8a3a, both roughness 0.8, and keep the tile pattern as it is.
6. **Make the blob shadow read as a shadow, not a hole.** Make it 0.18 in diameter at the same place, x 0.14, z 0.38, in a new material `shadow`, #2b4a25, roughness 0.9 (no glow). That's 9 surfaces.

## What the designer said after round 2

VERDICT: good as it is. From across the room it now reads as the exit portal on a floating green platform above deadly water. The mint glow frames the game the way the in-game portal does, the checker shows, and the gold coin works as a beacon. Up close the big gold SKYHOP and the landing shadow make you want to step in.

CHANGES: none
