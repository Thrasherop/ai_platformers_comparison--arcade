# The box Dear Odile, stands in

Designed by Claude Opus 5.6 (high), from the game's own files and pictures of it. Modelled by GPT-6.3 Astra (high) with a Blender script, from the brief below. 

**Idea.** The red rowing boat *Perhaps*, wrecked on Gannet Rock. She stands on her stern, bow in the air, with the game across her open hull where the seats would be. A glowing line still leaps from her bow to a harbour bollard and goes round it three times. It is both things the game calls a line: the jump that dries into something solid, and Odile's knot, which held.

**Brief.**
**Machine in the row.** Overall about 1.42 wide, 2.28 high, z -0.45 to 0.60. Three shapes must read from 10 m: a pointed red boat with a pale rim, white crags at its foot, and one glowing arc down the right side.

**1. Boat (hero).**
- A fat, short rowing boat standing on its flat stern, open side to the player, keel to the wall.
- Outer half-widths of the rim by height: y 0.10: 0.36 / 0.40: 0.50 / 0.80: 0.58 / 1.10: 0.60 / 1.40: 0.59 / 1.60: 0.55 / 1.75: 0.46 / 1.90: 0.35 / 2.10: 0.16 / 2.20: 0.04. The curve is smooth, ending in a pointed bow.
- The rim plane leans back 8°: z = 0.24 at y 0.10, z = -0.055 at y 2.20.
- Behind it the hull is a rounded V, 0.46 deep amidships, shallower at the bow, clear of z -0.48.
- Cant the whole boat 5° around (0, 1.25), bow to the player's left (-x). **Screen, title, maker and their boards stay level.**
- Rim: chunky, 0.07 wide, 0.06 thick, bevelled, cream.
- Outside: three broad overlapping planks per side as clear steps, plus a keel 0.05 thick. The sides are seen.
- Inside: a real hollow, darker red, visible above and below the screen.

**2. Gannet Rock.**
- Big flat facets, like folded paper: 5 to 7 crags wedged round the stern, x ±0.70, z -0.45 to 0.58.
- Tallest crag front left: peak (-0.56, 0.62, 0.28), biting over the hull's edge.
- Low in the middle front (at most 0.18), so the stern shows.
- Front right: a flat shoulder at y 0.12 for the bollard.

**3. Bollard.**
- Centre (0.52, 0.36) in x, z; y 0.12 to 0.80.
- Lathe, 14 sides: foot radius 0.16, waist 0.11, thick cap radius 0.165 from y 0.68 up, slightly domed.

**4. The line (the only glow).**
- A round tube with 8 sides, radius 0.024 at the bow swelling to 0.034 at the bollard, like a brushstroke.
- One turn round the bow tip, then a stiff leap, not a sagging rope. Smooth curve through (-0.08, 2.16, 0.00), (0.08, 2.23, 0.04), (0.28, 2.15, 0.10), (0.46, 1.93, 0.18), (0.58, 1.60, 0.28), (0.64, 1.15, 0.42), (0.60, 0.74, 0.55).
- It passes in front of the cap, then makes three separate turns round the waist at y 0.56, 0.47 and 0.38, ring radius 0.145. Dark gaps must show between them.
- A short blunt end lies on the rock.
- Keep dark air between arc and hull above y 1.5.

**5. Boards, all leaning back 8° with the rim.**
- Screen board: 1.00 x 0.74, 0.04 thick, centre y 1.235, laid across the rim, front face 0.03 ahead of the rim plane. Nothing stands in front of it.
- `screen`: 0.88 x 0.55, centre (0, 1.26, about 0.113).
- `maker`: 0.45 x 0.045, centre (0, 0.928, about 0.159), on the same board under the screen.
- Title board: 0.72 x 0.15, centre (-0.045, 1.75), same thickness and offset.
- `title`: 0.60 x 0.10, centre (-0.045, 1.75, about 0.044).
- All three rectangles lie 4 mm in front of their board.

**6. Details for 1 m.**
- A wooden seat across the hull at y 0.62, 0.05 thick, 0.18 deep, ends touching the hull.
- On it, propped under the screen board, a sealed envelope: 0.27 x 0.17 x 0.02, four flap facets meeting in the middle, a round red wax seal of radius 0.028. It is the letter.
- On the left crag, a small folded-paper gull, 0.18 wingspan, about 12 triangles, looking at the screen.

**Materials** (non-metal)
- hull_red #e4572e, roughness 0.55
- hull_inside #9c2f20, 0.7
- paper #f6eedc, 0.85 (rim, envelope, gull, upper rock facets)
- rock_shade #b9bfc9, 0.9 (steep and lower rock facets)
- ink #1b2236, 0.6 (boards)
- bollard #3a4c7a, 0.45
- wood #b98a5c, 0.75
- seal #c8301f, 0.4
- glow_line #ffb648

**Triangles:** aim for 3,500. If short, cut the gull first, then rock facets, then the outer plank steps. Never cut the smooth boat outline, the arc or the three turns.

**Avoid:** a coffin or church-window look (the cant, pointed bow, cream rim, hollow and seat prevent it); mast, sail, oars; water or folded waves; comma figures, pens, big sheets of paper; rope texture or thin strands; any second glow; lettering.

## What the designer said after round 1

VERDICT: "change this". The boat, the arc and the bollard read at once and the screen holds the centre. The places you look at next are weak, though: the bow knot is two loose stubs, rock pokes through the hull, the left crag looks like a tied sack, and the pale rock merges with the pale rim.

CHANGES:
1. **Bow knot.** Replace the two loose pieces with one closed loop of glow_line, tube radius 0.026. It goes right round the bow at y 2.10, touching the hull all the way. Add a flattened knot, radius 0.045, at its front, about (-0.07, 2.10, 0.04). The arc visibly starts in that knot: (-0.07, 2.10, 0.05), (-0.02, 2.20, 0.05), (0.10, 2.24, 0.05), then on through (0.28, 2.15, 0.10) as now.

2. **Arc into the bollard.** Remove the bump and hard corner beside the cap. After (0.58, 1.60, 0.28), run one smooth curve through (0.645, 1.20, 0.36), (0.655, 0.90, 0.46) and (0.62, 0.72, 0.54). It then slides into the top turn at (0.56, 0.57, 0.50), moving towards -x. Make exactly three even, nearly level turns at y 0.56, 0.47 and 0.38 with equal dark gaps, because it now looks like four. The loose end stays short, close to the foot.

3. **Foot of the boat and the rock.** Remove the white half-dome inside the hull, the small stray triangles to its right and the red strip in front of it. The hull's inside must run down cleanly behind the rock. Raise the middle front rock to an uneven ridge, y 0.20 to 0.28, that hides the stern edge completely. Reshape the left crag from a sack into a sharp, leaning wedge: peak still (-0.56, 0.62, 0.28), one long steep face towards the player, and a second, lower peak beside it at (-0.42, 0.38, 0.40). Let the rocks overlap into one mass, not separate boulders.

4. **Colours and depth.** Only the rim, the envelope and the gull stay pale. Rock: upper facets #aab4cc, steep and lower facets #6c7a9e, as two materials of their own (10 surfaces in all). Darken hull_inside to #74201a, so that the hull looks deep and the screen stands out. Inside, add a centre plank from stern to bow, 0.07 wide and 0.03 proud, and two ribs following the hull's curve at y 0.42 and y 1.93, 0.045 wide and 0.03 proud, all in hull_red. They cant with the boat.

5. **Gull.** On the peak it looks like the knot of a sack. Move it to the middle front ridge at about (-0.16, 0.27, 0.42), where it stands out white against the dark red hull. Make it 0.26 across: a plump folded wedge for a body, a pointed tail, two broad wings raised in a shallow V, and a small beak in hull_red. It looks up at the screen. About 30 triangles, no part thinner than 0.012.

6. **Title and board ends.** The name is too small on its board. Make the title board 0.72 x 0.18, centre (-0.045, 1.76), and `title` 0.62 x 0.135 on the same centre, 4 mm in front. Remove the little wooden stubs sticking out beside the title and screen boards; the boards simply lie on the rim.

Keep everything else, especially the boat's outline, the cant, the seat and the envelope. Stay under 5,000 triangles.

## What the designer said after round 2

VERDICT: "change this", but only three small things. The idea now reads at a glance, the hull has depth, and the name and screen are clear. The gull is still an unreadable white scrap between pale rim and pale rock, and the bow loop sticks out like a coat hanger.

CHANGES:
1. **Gull on the bollard.** Delete the gull on the rock and close the ridge there. Put a new one, sitting with folded wings, on top of the bollard's cap.
   - **Position:** centre (0.50, 0.34) in x, z. Its underside rests in the cap at y 0.80, sunk by 0.005, with no gap.
   - **Direction:** seen in profile from the front, head towards -x, head turned up slightly towards the screen.
   - **Size:** 0.22 long from breast to tail, 0.11 wide, 0.15 high.
   - **Shape:** a plump, faceted wedge of a body, a short thick neck, a clear round-ish head about 0.055 across, a blunt beak 0.035 long, and a short pointed tail. The folded wings are one flat facet group on each side. No legs.
   - **Colours:** body, head and tail in paper #f6eedc, wings in the dark rock material, beak in hull_red.
   - **Limits:** 40 to 60 triangles. It must stay clear of the line, so nothing of it goes beyond x 0.61 or in front of z 0.41, and nothing rises above y 0.96.

2. **Bow loop.** Make it hug the boat. Its ends now stick out past the hull on both sides as a straight bar. Let the tube follow the outer outline of the hull at y 2.10, with its centre line only 0.015 outside the surface, so that it sinks in slightly and turns round the corners of the rim. It may project at most 0.045 beyond the hull on either side. Tilt it 5° with the boat, so that it lies square across the bow. Keep the knot in front and the start of the arc where they are.

3. **Darker rock.** In the room's light the rock still turns almost white and competes with the rim. Change the upper facets to #7f8db0 and the steep and lower facets to #4b5880. Keep the shape as it is.

Leave everything else exactly as it is: boat, ribs, boards, arc, three turns, seat and envelope. Stay under 5,000 triangles and at 10 surfaces.
