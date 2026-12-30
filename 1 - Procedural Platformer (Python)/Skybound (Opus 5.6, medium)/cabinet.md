# The box Skybound stands in

Designed by Claude Opus 5.6 (high), from the game's own files and pictures of it. Modelled by GPT-6.3 Astra (high) with a Blender script, from the brief below. 

**Idea.** The box is your very large hammer from Skybound, blown up to 2.3 m at the moment it lands on a Crawler, the round red enemy you beat by hitting or stomping it. The long side of the hammer head already has the shape of a screen, so you play on the hammer itself, while the flattened Crawler's two big eyes pop out below and stare up at you. A tiny floating island and an arc of gem coins hover beside the handle, as if the next jump leads over it.

**Brief.**
**Overall:** a giant toy-like sledgehammer standing on its head on a squashed red creature, handle up. Extents: x ±0.71, y 0–2.29, z −0.47 to 0.72. From 10 m it must read as "huge hammer on a red blob with eyes".

**Hammer frame:** build the hammer upright, then lean it back 15° as one rigid piece (top towards −Z).
- Local origin: centre of the core's underside, placed at world (0, 0.42, 0.14).
- Local v runs up the handle, local w points out of the front face.
- World y = 0.42 + 0.966v + 0.259w
- World z = 0.14 − 0.259v + 0.966w

**1. Head core (steel):** x ±0.51, v 0–0.90, w ±0.28. Bevel 0.03.

**2. Two striking caps (cyan):** thick square blocks, larger than the core all round.
- |x| 0.51–0.71, v −0.08 to 0.98, w ±0.36. Bevel 0.04.
- On each outer side, a raised square step, 0.02 thick, inside the 0.71 limit. The sides are visible.
- Where each cap meets the core, a glowing cyan band runs all the way round: 0.025 wide, 0.01 proud of the core.

**3. Handle (wood):** 12-sided, radius 0.10, centred, v 0.90–1.90.
- Steel collar at its foot: radius 0.15, 0.08 high.
- Navy grip: three fat rings, radius 0.115, each 0.09 high, between v 1.35 and 1.72.
- Steel pommel: radius 0.12, v 1.80–1.90, bevelled.

**4. Squashed Crawler (red):** a smooth, puffy pancake, clearly soft and squeezed.
- Centre x 0, z 0.16. Half width 0.69, half depth 0.50. Flat on the floor, about 0.45 high.
- Widest at y 0.18, rounding inwards above. Outline scale by height: 0.82 at y 0, 1.0 at 0.18, 0.83 at 0.36, 0.5 at 0.45.
- The head sinks into it. Let the shapes overlap, with no gap.
- Two eyes: spheres, radius 0.13, at (±0.17, 0.365, 0.575), half sunk into the body. Nothing of them above y 0.50.
- Navy pupils: flattened discs, radius 0.065, on the upper front of each eye, looking up at the player and slightly towards each other.
- Two stubby navy feet: flattened ellipsoids at (±0.40, 0.07, 0.57), radii 0.13 × 0.07 × 0.13, splayed outwards.

**5. Tiny floating island (world upright, not tilted):** centre x 0.48, z −0.13.
- Slab 0.38 × 0.34, y 1.78–1.86. Upper third green, the rest wood brown.
- Below it, a navy four-sided pyramid, point down, tip at y 1.53. It hovers; no support.
- Two trees: thick brown trunks with chunky green ball crowns, radii 0.10 and 0.075, tops at most y 2.15. Keep clear of the handle.

**6. Three gem coins (glowing gold):** stretched octahedra, 0.15 wide, 0.22 high, at (−0.56, 1.66, −0.10), (−0.32, 1.98, −0.12) and (0.22, 2.14, −0.12). They hover in an arc towards the island.

**Screen and plates** (all lean back 15° with the head):
- Navy panel on the core's front: x ±0.47, v 0.04–0.86, surface at w 0.29. A steel border stays visible around it.
- `screen`: 0.88 × 0.55, centre v 0.395, w 0.295 = world (0, 0.878, 0.323).
- `title`: 0.70 × 0.13, centre v 0.77, w 0.295 = world (0, 1.240, 0.226).
- `maker`: 0.48 × 0.04, centre v 0.075, w 0.295 = world (0, 0.569, 0.406).

**Materials** (nine, none metallic, since metal turns black in this room):
- steel #9EA8BF, roughness 0.45
- cyan #59D9F2, roughness 0.4
- wood #A0623A, roughness 0.8
- navy #141A2E, roughness 0.7
- red #F2563F, roughness 0.5
- green #5CB84A, roughness 0.8
- glow_cyan #6FF0FF
- glow_gold #FFD133
- glow_eye #FFF4DC

**Triangles:** aim for about 3,500. Spend them on the Crawler's smooth outline, the eyes and the head's bevels. If short, simplify the trees and grip rings first. Never drop the caps, eyes or gems.

**What matters most:** the proportions of the hammer (heavy head, thick handle), the soft creature against the hard steel, and the eyes.

**Avoid:**
- a cabinet with a hammer attached; the head is the cabinet
- a thin handle
- anything in front of the screen
- a base plate, ground platform, water or portal
- buttons or joystick
- cracks, rivets or motion lines
- blood or an injured look; the Crawler is surprised, not hurt

## What the designer said after round 1

VERDICT: "change this". The idea reads at once: a huge hammer on a surprised red creature, unlike anything near it, with the screen firmly in the centre. In the room, though, the handle looks thin and chopped up, the island's rock disappears, the gems look like flat stickers, and the colours wash out to pink and pale blue.

CHANGES:
1. **Thicker, unbroken handle.** Its navy rings vanish against the dark wall, so the handle seems cut into pieces.
   - Handle radius 0.125 (was 0.10), collar radius 0.18, pommel radius 0.145. Lengths stay the same.
   - Grip rings: radius 0.142, in steel instead of navy.
2. **Visible island.** Its navy rock is lost in the dark.
   - Make the whole slab green (0.38 × 0.34, y 1.78–1.86) and the pyramid below it wood brown. Its top is 0.34 × 0.30, so the grass overhangs a little. The tip stays at y 1.53.
   - Move the island to z −0.22.
   - Swap the trees: the big one on the right at x 0.57, the small one on the left at x 0.40, with its top no higher than y 2.00.
3. **Gems with facets, clear of the handle.** They now look like flat yellow diamonds, and the third one crosses the handle and tree from the side.
   - Colour neighbouring facets alternately in glow_gold #FFD133 and a new material, glow_amber #E8961A. This is the tenth and last surface.
   - Turn each gem about 20° around its upright axis, so that two unequal facets show from the front.
   - New positions, level with the handle in depth: (−0.56, 1.66, −0.19), (−0.33, 1.98, −0.28), (0.27, 2.15, −0.32).
4. **Stronger colours.** The room's light bleaches them, and the wood and the Crawler have become almost the same pink.
   - red #E3301C
   - wood #8F5A1E
   - cyan #22B4D8
   - green #3FA535
   - Leave steel, navy, glow_cyan and glow_eye as they are.
5. **Proper striking faces on the caps.** From the side, each cap is a big blank slab with a faint, uneven line.
   - Bring the cap's outer face in to |x| 0.675.
   - Set a centred raised block on it out to |x| 0.71, v 0.08–0.82, w ±0.25, with a 0.025 bevel.
   - Its border should be clearly visible and even on all four sides, and the same on both caps.
6. **Larger lettering.** The maker's name is hard to read, and the title has room to grow. The centres and the tilt stay the same.
   - `title`: 0.82 × 0.15, centre v 0.77, w 0.295.
   - `maker`: 0.60 × 0.05, centre v 0.075, w 0.295.

Leave the Crawler's shape, eyes and feet, the screen, the 15° lean and the glowing cyan bands exactly as they are. They work.

## What the designer said after round 2

VERDICT: "good as it is". The hammer, the squashed Crawler and its upward stare read at a glance and look like nothing else in the row. The handle is now solid, the colours hold in the purple light, the gems and island are clear, and the screen and title stay the centre.

CHANGES: none
