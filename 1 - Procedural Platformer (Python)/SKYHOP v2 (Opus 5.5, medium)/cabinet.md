# The box SKYHOP v2 stands in

Designed by Claude Opus 5.5 (high), from the game's own files and pictures of it. Modelled by GPT-6.3 Astra (high) with a Blender script, from the brief below. 

**Idea.** In SKYHOP v2 you climb instead of running forward, and two new instruments get you to the top: the compass that points to the portal and the altitude meter that shows how high you are and the best height you've reached. The box is the game's own view stepped out into the room with those two instruments made solid. A sky-blue screen block wears the compass on top like a head, and a tall dark meter stands beside it with a mint glow that fills most of the way up to a glowing GOAL lamp. A white "you are here" arrow points from the screen to the meter.

**Brief.**
**Overall:** A lopsided machine, about 1.4 m wide, 2.3 m tall and 0.9 m deep. A sky-blue block holds the screen. A round compass sits on top of it, and a slim meter tower stands to its right. Everything stands on a slab of deadly water. Use small bevels everywhere (0.01–0.02 m) and keep it chunky low poly. Y is up and the front faces +Z.

**1. Water slab (the deadly floor):** x −0.72…0.72, y 0…0.12, z −0.48…0.40. Material `water`.

**2. Screen block:** x −0.70…0.30, y 0.12…1.82, z −0.40…0.20. Material `sky`. It has no openings, only big flat faces.

**3. Front plate (the HUD panel):** a `charcoal` plate 1.00 wide (x −0.70…0.30), y 0.98…1.82, 0.03 thick, on the block's front. It leans back 6°, hinged at its bottom edge.
- `screen`: 0.84 × 0.525, centre (−0.20, 1.42), 5 mm in front of the plate, leaning back 6° with it. Nothing may stand in front of it.
- `title`: 0.56 × 0.07, centre (−0.20, 1.755), above the screen, 4 mm in front of the plate.
- `maker`: 0.40 × 0.04, centre (−0.20, 1.08), below the screen, 4 mm in front of the plate.

**4. Keyboard shelf:** a `charcoal` slab, x −0.66…0.26, y 0.92…0.98, z 0.20…0.45. On top of it:
- Four `keys` caps in the W-A-S-D layout on the left, each 0.07 × 0.04 × 0.07, chunky with bevels.
- A spacebar in front of them, 0.30 × 0.035 × 0.07, in `glow_mint`. That's the jump key, the heart of the game.
- On the right, a mouse: a squashed half-capsule 0.07 × 0.04 × 0.11 in `keys`.

**5. Altitude meter (the main silhouette shape):** a tall `charcoal` post, x 0.44…0.68, z −0.20…0.04, y 0.12…2.16.
- Its front face has a sunken channel 0.12 wide and 0.02 deep, running from y 0.20 to y 2.10.
- The channel is filled with `glow_mint` from y 0.20 to y 1.62: the best height reached so far.
- Above 1.62 the channel stays dark and empty. End the fill with a flat top.

**6. GOAL lamp:** a block 0.28 × 0.14 × 0.28 at the top of the post (x 0.42…0.70, y 2.16…2.30) in `glow_white`. This is the portal's beacon, the point of the whole climb.

**7. "You are here" arrow:** a flat triangle 0.05 thick in `glow_white`.
- Its vertical base, 0.20 tall, sits on the block's right side at x 0.30.
- Its tip is at x 0.42, at y 1.42 (the same height as the screen's middle), z about −0.06.
- It points at the meter's channel and almost touches the post (0.02 gap).

**8. Compass:** an upright disc, diameter 0.46 and 0.08 thick, in `charcoal`. Centre (−0.20, 2.04, −0.06), above the screen, leaning back 6°.
- A short `charcoal` neck, 0.16 wide, joins it to the top of the block.
- The front rim carries a raised ring in `glow_mint`: 0.035 wide, standing out 0.015.
- In the middle is a flat arrowhead in `glow_white`, 0.20 long, 0.16 wide at the base and 0.02 thick. It points up and 35° to the right, toward the GOAL lamp. This diagonal is the one that matters.
- Keep the disc's top below y 2.30.

**9. Bounce pad:** a `pad` slab 0.26 × 0.05 × 0.26 on the water at the foot of the meter, centre (0.56, 0.145, 0.22), with a 0.02 bevel. In the game it launches you upward, so it is where the climb starts.

**Materials** (none are metal):

| Name | Colour | Roughness | Notes |
|---|---|---|---|
| `sky` | #8fd0ff | 0.75 | |
| `charcoal` | #16191f | 0.6 | |
| `water` | #2566b8 | 0.2 | glossy |
| `keys` | #eef3f5 | 0.5 | |
| `pad` | #f2c83a | 0.5 | |
| `glow_mint` | #5ae6c8 | | glows |
| `glow_white` | #f0fff9 | | glows |

That makes 7 materials plus the 3 rectangles, 10 surfaces in all.

**Triangles:** about 2,500 should be plenty. Use 32 segments for the disc and ring.

**If triangles run short:** keep, in this order, the meter post with its glowing fill and the GOAL lamp, the compass ring and arrow, the white pointer, and the block and front plate. Simplify the mouse and keys first, then the bounce pad.

**Avoid:**
- Anything symmetrical. The meter must stay on the right and stay taller than everything else.
- Tick marks, numbers or any lettering on the meter or compass.
- Checkered surfaces or a portal frame (those belong to SKYHOP v1).
- Floating or staggered platforms.
- Glass, thin rods, and any extra glow beyond the parts listed.

## What the designer said after round 1

VERDICT: change this. The compass, the meter and the white pointer read well and nothing else in the room looks like this. But the compass needle points away from the goal, the GOAL lamp looks like a snow cap, and the lower half is a big pale empty box, so the whole thing looks like an info kiosk.

CHANGES:
1. **Compass needle:** it points up and to the LEFT, away from the meter. Turn the `glow_white` arrowhead so it points up and 35° to the RIGHT, toward the GOAL lamp at (0.56, 2.2). Keep its size: 0.20 long, 0.16 base, 0.02 thick, centred on the disc. The compass pointing at the goal is the idea, so this matters most.
2. **GOAL lamp:** it is now a white overhanging slab that looks like snow on a chimney. Make it a block flush with the post, the same width as the post: x 0.44…0.68, z −0.20…0.04, y 2.08…2.30. Use `glow_mint` (#5ae6c8), with no overhang and 0.015 bevels. Shorten the post to end at y 2.08. Then the glowing channel and the lamp read as one meter that ends in its goal.
3. **Body colour:** in the purple room `sky` turns pale lilac-white. Change it to a deeper, saturated sky blue: #3fa6f5, roughness 0.8, not metal.
4. **Lower body:** make it a narrower pedestal so it stops looking like a kiosk. Below the shelf (y 0.12…0.92) make the block x −0.60…0.20, z −0.36…0.10. Leave the upper part as it is: the front plate, the head from y 0.92 to 1.82 and the shelf. The pedestal sits centred under the screen. This opens a clear gap between the body and the meter, so the meter stands on its own as the tallest shape.
5. **Meter channel:** it is a bit thin to read from 10 m. Widen the channel to 0.15 (keep the post 0.24 wide), and keep the glow fill from y 0.20 to 1.62. Add a 0.02-tall `glow_white` line across the full channel width at y 1.62 to mark "best".
