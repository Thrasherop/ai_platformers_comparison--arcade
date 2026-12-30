# The box SKYBOUND v2 stands in

Designed by GPT-6.3 Astra (high), from the game's own files and pictures of it. Modelled by GPT-6.3 Astra (high) with a Blender script, from the brief below. 

**Idea.** The three-way radar from SKYBOUND v2 has sprung out of its little circle and become a giant standing jack. Two enormous radar dots plant themselves on the carpet, one pink for a guarded landing and one mint for a clear one. The third stands high above the screen, lined up with the white player arrow exactly as you want it before you jump.

**Brief.** Build a row machine. Metres, Y up, front +Z. From across the room it should read as three round ends on a great inverted Y, with a broad fan opening upwards from the fork. Keep the triangular daylight between the legs completely open.

**The three dots.** Make three identical chunky 16-sided drums, axes along Z, radius 0.205, depth 0.38. Centres at (-0.505, 0.205, 0.405), (0.505, 0.205, 0.405) and (0, 2.085, -0.105). Give the bottom two a short flat sole at Y=0. Each drum has a dark barrel, a broad blue chamfer rolling into the front face and a luminous circular inset of radius 0.143, recessed 0.012 into the lip. Left foot pink, right foot and crown mint. Carry the colour around each barrel in a single 0.035-wide inset band just behind the lip. The dots should be unmistakable from down the aisle.

**The fork.** Join the drum centres to a common knuckle at (0, 0.755, 0.075) with stout six-sided beams, 0.175 wide across the front and 0.24 deep. The legs stride out towards the player while the upper arm leans away. Blue forward facets, deep blue sides. A broad pale-blue stripe down each front facet reproduces the radar’s fine connecting lines at architectural scale. Let the upper beam emerge visibly above the fan to meet the crown. No pedestal.

**The fan and picture.** Enlarge the radar’s shaded forward viewing sector into a solid blue wedge behind the display. In front elevation its corners are (0, 0.70), (-0.68, 1.85), (0.68, 1.85). Extrude from Z=-0.32 to 0.015. Clip the two outer tips by 0.045. Give its sloping edges generous lighter facets. Nest a dark ink display housing across it, 1.16 wide, Y=0.935–1.855, front Z=0.205, back Z=-0.105. Clip its corners by 0.055 and bevel the edges by 0.012. Keep the broad blue shoulders visible above and beside it.

Three separate two-triangle rectangles, all upright, facing +Z, zero tilt, centred as follows:

- `screen` 1.04 × 0.65 at (0, 1.385, 0.211).
- `title` 0.84 × 0.105 at (0, 1.785, 0.211).
- `maker` 0.40 × 0.044 at (0, 0.995, 0.211).

Keep the ink face plain behind both names. Nothing projects across the picture.

**At the knuckle** put the game’s white player arrow, a solid pointed dart with a V bitten out of its tail. Tip at (0, 0.914), wings at (±0.155, 0.660), notch at (0, 0.715). Extrude Z=0.175–0.265. It aims straight through the picture at the high mint dot.

**Materials.** All nonmetallic. Ink #0A1729 roughness 0.60, deep blue #19334C 0.52, blue #39627A 0.44, pale blue #84DDD9 0.48, white #F0FFFF 0.38. Only `glow_clear` #60FFDA and `glow_guarded` #FF78BB emit, roughness 0.35.

Join the body into one mesh. Stay below 5,000 triangles and 300 kB. Sacrifice bevel segments first. Preserve the open fork, the deep round ends and the arrow. No enclosing radar ring, ticks, lettering, glass, bots or miniature platforms.

## What the designer said after round 1

VERDICT: change this. The three glowing dots and white arrow read beautifully in the arcade, but the viewing sector has almost disappeared behind a rectangular monitor. Give the upper half the same distinctive geometry as the legs.

CHANGES:
1. Reshape the display housing into a flared trapezoid. In front elevation, use mirrored outline points (±0.40, 0.935), (±0.555, 1.045), (±0.69, 1.785), (±0.64, 1.855). Keep its existing depth, bevels and all three lettering and screen rectangles unchanged. Merge the little projecting rear corners into this silhouette.
2. Give each flared shoulder a broad blue #39627A facet running the full slope from Y=1.045 to 1.785. Its inner boundary runs vertically at X=±0.55, leaving the screen surrounded by dark ink. Carry a 0.025-wide pale-blue #84DDD9 bevel along the outer slope into the side face. Keep both non-emissive. These two widening facets should make the arrow below appear to project the whole picture upwards.
