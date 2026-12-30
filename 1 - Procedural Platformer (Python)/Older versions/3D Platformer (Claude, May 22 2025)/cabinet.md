# The box 3D Platformer (Claude, May 2025) stands in

Designed by GPT-6.3 Astra (high), from the game's own files and pictures of it. Modelled by GPT-6.3 Astra (high) with a Blender script, from the brief below. The model that made the game isn't available any more.

**Idea.** A giant two-second hourglass, with the blue shooter for its upper bulb and a heap of its red ammunition for sand. Claude gave the shooter and the collapsing platforms the same two-second timer, and even the enemies described as spheres in the code came out as cubes. One luminous red cube hangs in the pinch, exactly a quarter of the width of the blue face it came from.

**Brief.** Build an upright, square-section hourglass, 1.40 m wide, 2.28 m tall and 0.90 m deep. From across the room it should read as a great silver X with a solid blue upper half and daylight between the red steps below. Keep the middle extraordinarily narrow. All measurements in metres, Y up, front +Z.

**The frame.** Two identical massive navy end caps, 1.40 × 0.22 × 0.90, centred at (0, 0.11, 0) and (0, 2.17, 0). Chamfer their four plan corners by 0.065 and bevel the edges by 0.014.

Between them run two continuous grey cheeks, like the sides of an hourglass drawn with a broad straightedge. Build the right cheek from these horizontal sections, given as (Y, inner X, outer X, half-depth), centred on Z=0. Mirror for the left.

(0.22, 0.615, 0.690, 0.410)  
(0.46, 0.615, 0.690, 0.410)  
(1.060, 0.155, 0.230, 0.185)  
(1.500, 0.615, 0.690, 0.410)  
(2.060, 0.615, 0.690, 0.410)

Connect with flat facets. Give the long edges a 0.010 bevel. The lower chamber is open front and back.

**The upper bulb.** Fill between the cheeks with rich blue, from Y=1.235 to 2.060, following their inner edges. Front and back at Z=±0.365 above Y=1.39, tapering to ±0.155 at the bottom. Finish with a short square blue outlet 0.31 wide and deep down to Y=1.215. A thin navy surround, 0.990 × 0.645, centred at (0, 1.715, 0.375), fronts the blue mass. Leave its face perfectly flat at Z=0.385.

**The sand.** Each grain is a 0.230 cube, bevel 0.009. Stack five across, then three, then one, centred on X=0, pitch 0.235, row centres Y=0.335, 0.565, 0.795. Make the bottom row three cubes deep, middle two deep, top one deep, all centred about Z=0. Keep readable seams. Suspend one glowing grain at (0, 1.060, 0). Preserve the little gaps above and below it.

**The three planes.** All upright, zero tilt, facing +Z, two triangles each. `screen` 0.920 × 0.575 at (0, 1.715, 0.390). `title` 1.080 × 0.090 at (0, 2.207, 0.455). `maker` 0.580 × 0.044 at (0, 2.119, 0.455). Both labels sit over plain navy. On the lower cap inset one blank green key, 0.360 × 0.041, centred at (0, 0.110, 0.454), recalling the wonderfully empty menu.

**Materials.** Navy #19194D roughness 0.65, shooter blue #3333CC 0.42, ammunition red #CC3333 0.46, all nonmetal. Platform grey #808080 roughness 0.38 metal 0.30. `glow_grain` #FF2424 and `glow_start` #33CC33, nonmetal roughness 0.4.

Join the body into one mesh. Under 5,000 triangles, sacrifice hidden grains and secondary bevels first. Keep the waist, square ammunition and open gaps. No glass, clock hands, numerals, decorative circuitry or extra furniture.

## What the designer said after round 1

VERDICT: change this. The hourglass silhouette reads beautifully across the room, but the falling cube appears welded to the pile, losing the most important part of the idea. The screen also sits slightly above the permitted centre height.

CHANGES:
1. Remove the single top cube of the pile. Keep the five-wide and three-wide tiers, with their existing depths. Move the luminous cube to (0, 0.950, 0.055), retaining its 0.230 m size and #FF2424 glow. Rotate it 12° clockwise as seen from the front and 10° around Y. It should look unmistakably caught in mid-fall, with dark space above and below.
2. Widen the horizontal spacing between the resting cubes to 0.242 m centre-to-centre, keeping each cube 0.230 m wide. Darken their material to #AC2525, roughness 0.55, nonmetal. The individual grains should remain legible under the purple lighting, with the falling one distinctly brighter.
3. Lower `screen` and its navy surround together by 0.025 m, bringing both centres to Y=1.690. Preserve their dimensions, Z positions and upright orientation.
