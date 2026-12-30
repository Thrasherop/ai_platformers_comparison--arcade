# The box 3D Platformer stands in

Designed by GPT-6.3 Astra (high), from the game's own files and pictures of it. Modelled by GPT-6.3 Astra (high) with a Blender script, from the brief below. The model that made the game isn't available any more.

**Idea.** A giant sky-blue weathercock has been put on its arrow backwards. In this platformer the first ten platforms stretch away towards −Z, and pressing W takes you that way, but the camera starts out looking towards +Z. The whole first course runs along the arrow under the bird’s feet, right down to the little purple exit behind its tail.

**Brief.** Build a freestanding weather vane, almost a piece of painted wooden folk art. Seen from the front, a very plump blue rooster looks decisively right while an enormous green arrow points left. The comparison screen fills his breast. Colours and shapes come from the supplied source files since the folder wouldn’t open for inspection.

All dimensions in metres, Y up, front +Z. Centre the sculpture in depth around z=.04.

**Bird.** Make a deep, broad breast spanning x=−.59 to .59, y=.84–1.765, z=−.28 to .365. In front elevation cut .14 diagonals off the bottom corners and .075 off the top ones. Taper the rear half towards a smaller back face, with broad facets catching the room light. Sky blue throughout. Keep the belly visibly round-shouldered around the rectangular display.

Grow a chunky upright neck and head from the right shoulder, x=.095–.515, y=1.56–2.14, z=−.155–.285. Clip the upper corners .065. Give him a magnificent red comb of three joined, unequal, blunt polygonal lobes reaching y=2.29. One solid gold wedge of beak projects from x=.49 to .712, base y=1.855–2.01, tip y=1.925. A red pear-shaped wattle hangs beneath it to y=1.70. One dark octagonal eye, diameter .112, centred (.385,2.025,.297), with a small glowing square gold glint looking right.

Behind the opposite shoulder sweep up two enormous dark indigo tail feathers, thick flattened blades with clipped ends. Start together around (−.26,1.48), flare to tips at (−.705,1.91) and (−.47,2.095). Leave a deep V of daylight between the tips. Stagger them in depth, each .18 thick. Give the taller feather a sky-blue outer facet. Preserve the dip between tail and neck.

**Arrow and stand.** Centre the arrow at y=.54. Its solid grass-green triangular head has tip x=−.71 and vertical base at x=−.395, y=.31–.77, depth .36. Continue right with ten green blocks, each .101 wide × .14 high × .32 deep, on .107 centres starting at x=−.3415. Run a recessed indigo spine through them. Keep the seams dark. On the leftmost block stand a glowing purple exit .075 × .18 × .075. On the ninth put a glowing gold rectangular coin .064 × .048 × .064. These are the game’s actual object proportions.

Two stout gold legs at x=±.18 bridge arrow and belly, with blunt feet pointing left. Support the arrow on a dark indigo octagonal spindle .23 across, swelling into a stepped octagonal foot .68 across and .15 high on the carpet. Add one broad sky-blue collar beneath the arrow.

**Display.** Set a plain midnight inset into the breast, 1.045 × .815, centre (0,1.31,.38), front face z=.390. Three separate two-triangle rectangles, upright, zero tilt, facing +Z:

- `screen` .928 × .580 centred (0,1.295,.395)
- `title` .91 × .068 centred (0,1.650,.395)
- `maker` .43 × .043 centred (0,.954,.395)

No glass, controls or modelled lettering.

**Materials.** Nonmetal throughout. Sky #87CEEB, indigo #3C3C78, grass #78C878, red #C83232 and gold #FFD700 roughness .48. Midnight #1E1E3F roughness .72. Only `glow_coin` #FFD700 and `glow_exit` #A000C8 emit, roughness .4.

Use single-cut .012–.025 bevels. Join the body geometry by material into one mesh. Stay below 5,000 triangles. Simplify the foot and bevels first. Protect the opposing profiles, comb, open tail and ten distinct blocks. Avoid plumage detail, compass letters and anything resembling a conventional arcade pedestal.

## What the designer said after round 1

VERDICT: change this. The backwards weathercock reads immediately, and the screen sits beautifully in the bird. The tail looks a little like two ears, the arrow washes out under the arcade lights, and the purple exit appears to prop up the belly.

CHANGES:
1. Give the tail a more extravagant backward sweep. Raise the taller feather’s tip to (−.55,2.15), curving its outer edge through (−.39,2.09). Broaden the lower feather to .17 m and extend its tip to (−.71,1.96). Keep a pronounced V between them and use the existing sky-blue material on both leading bevels.
2. Deepen the green of the entire arrow, including all ten blocks, to #43B957, roughness .48, nonmetal. It should hold its green against the purple room lighting.
3. Lower the arrow and everything riding on it by .065 m, bringing its centre to y=.475. Lengthen the legs downwards accordingly and shorten the spindle. Reduce the purple exit to .060 × .144 × .060 m and bring its centre forward to z=.15. Leave visible daylight between the exit and belly.
4. Bring the gold beak forward so its broad base spans z=.08–.29 and its tip sits at (.712,1.925,.245). It currently disappears into the head from the left approach.
5. Enlarge `maker` to .72 × .052 m at (0,.954,.395). The unusually long attribution is almost illegible in the room. Keep the screen and title unchanged.
