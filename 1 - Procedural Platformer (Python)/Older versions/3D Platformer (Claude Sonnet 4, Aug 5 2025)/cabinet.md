# The box 3D Platformer (Sonnet 4) stands in

Designed by GPT-6.3 Astra (high), from the game's own files and pictures of it. Modelled by GPT-6.3 Astra (high) with a Blender script, from the brief below. The model that made the game isn't available any more.

**Idea.** A double jump frozen in mid-air. Three staggered platforms climb from a red enemy cube at floor level, through the playable screen, to the yellow exit cube overhead. The gaps between them are real, giving the machine the same precarious feeling as the game's platforms hanging in black space.

**Brief.** Build a machine for the row. Metres, Y up, front +Z. All positions below are centres unless specified. Dimensions are width × height × depth. From the front the composition zigzags left, right, left. From the side the platforms retreat towards the wall as they climb.

**First landing.** A squat square block, 0.78 × 0.28 × 0.78, at (−0.31, 0.14, 0.17). Flat grey-green top, darker grey-green sides, black underside. Give its upper edges a single 0.018 bevel. Suspend a 0.21 cube at (−0.48, 0.51, 0.29), turned 18° about Y. This is the game's wandering enemy. Brilliant red front, darker red remaining faces. Absolutely featureless.

**Playable landing.** A broad green block, 0.96 × 0.22 × 0.72, at (0.21, 0.97, 0.35). Leave the space underneath completely open. Its top is the grassy green trapezoid seen at the bottom of the game's first-person view. Keep that surface uninterrupted except for four chunky dark square movement keys in an inverted T on the left, a long space bar below them and a low faceted grey-green trackball on the right. No legends. Maximum control height 0.055 above the deck. Make the front face dark for the maker.

**Screen.** Rising directly from the back of this landing, a thin black rectangular volume 1.16 × 0.86 × 0.25 at (−0.02, 1.51, −0.105). Its left end dramatically overhangs the green block. Grey-green side faces, black front, 0.015 bevels. The screen should nearly disappear into the surround when the game shows empty space. No luminous border.

`screen` centre (−0.02, 1.445, 0.025), size 1.072 × 0.670, vertical, facing +Z. `title` centre (−0.02, 1.855, 0.025), size 1.04 × 0.075, vertical, facing +Z. Both sit 0.005 ahead of the black face. `maker` centre (0.21, 0.97, 0.715), size 0.46 × 0.045, vertical, facing +Z. Each is a separate two-triangle rectangle. Keep the entire screen unobstructed.

**Exit.** A small yellow landing 0.46 × 0.13 × 0.46 at (−0.46, 2.005, −0.13), perched over the screen's left corner. Above it float a 0.16 yellow cube at (−0.46, 2.205, −0.13), turned 35° about Y, catching the spinning goal midway round. Leave daylight beneath it. This little square breaking the skyline is essential.

**Materials.** All nonmetal. Ink #101116 roughness 0.70, sage #93A59F 0.66, slate #495853 0.72, grass #83A65B 0.65, ochre #B5A438 0.58 for the exit landing and cube sides, crimson #AC2028 0.55 for enemy sides. `glowEnemy` #FF3333 and `glowExit` #FFFF35, roughness 0.45, on the cubes' front faces only.

Keep the silhouette, open gaps, cube rotations and screen proportions before spending triangles on controls or bevels. Join the body into one mesh. Stay below 5,000 triangles and 300 kB. No pillars, rear spine, connecting stairs, glass, textures or decorative trim. The impossible suspension is deliberate.

**Lettering.** {"font":"wide","title_color":"#FFFF72","maker_color":"#D3E2D5"}

## What the designer said after round 1

VERDICT: change this. The floating staircase reads immediately and stands apart from the neighbouring cabinets. The green landing washes out under the arcade lighting, and the exit cube looks almost glued to its platform.

CHANGES:
1. Change the control deck's grass material to a more saturated #72C447, roughness 0.65, nonmetal. Carry it down the front and both sides as a continuous 0.045 m thick upper layer, from Y 1.035 to 1.080. Keep the lower fascia black and the maker where it is. The green landing should be recognisable from across the room.
2. Reduce the yellow exit platform to 0.46 × 0.08 × 0.46 m, centred at (−0.46, 1.98, −0.13). Move the yellow cube to (−0.46, 2.205, −0.04), retaining its size, rotation and colours. The resulting 0.105 m air gap should make its suspension clear even from below.
3. Raise the red enemy cube to (−0.48, 0.57, 0.29), retaining its size, rotation and colours. This gives it a more convincing mid-jump position and balances the open space below the controls.

## What the designer said after round 2

VERDICT: good as it is. The staggered platforms and hovering cubes make the game recognisable across the arcade. The brighter green deck holds its colour under purple lighting, and the screen remains the clear focal point.

CHANGES: none
