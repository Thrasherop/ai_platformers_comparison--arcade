# DEAR ODILE,

*A 3D precision platformer about the comma at the end of the title.*

## 1. The hook

Eleven years ago Pim borrowed a neighbour's boat without asking, put it on the rocks,
walked home, and said the next morning that it must have slipped its mooring.
Odile, who had tied it up, believed them. She has tied every knot three times since.
The whole harbour thinks it's a funny habit.

Pim has been trying to write the letter ever since. No draft has ever got past
the salutation. **You are the comma in "Dear Odile,"** - the last mark on the page that
was ever finished, and the only one whose job is to make sure that something comes next.

Nobody is dead, nobody is chosen, nothing is saved. The stakes are one honest sentence.
The boat was called *Perhaps*, which makes some of the sentences difficult.

### Why this story needs this game
A letter you can't write is made of attempts. So is a hard platformer. The mechanic is
the sentence both of them share: **the thing you got wrong is still a line, and you can
go back over it.**

## 2. The mechanic: KEEPING A LINE

While airborne you trail wet ink. One button, **KEEP**:

| Situation | KEEP does |
|---|---|
| In the air, ink available | Your flight path since you left the ground **dries into a real object**. Hold, and you go straight back over it. |
| Near any dried line | Grab it and ride it, either way. |
| Riding up | You gather speed the whole way. **The top is where you leave it.** |
| Release, or JUMP | You are thrown up as hard as the line has gathered. Up to 0.2 s past the top is still full strength, then it fades out over 0.35 s. |
| Hold on over the top | The throw is gone; the line takes you back to where you started. |

The rule that makes it a platformer and not a grapple:
**a line remembers how hard you fell while drawing it.** The further the fall, the higher its top throws you.

Consequences, none of which are special-cased:

* **Falling stores height.** Drop, keep, ride back up, let go at the top.
  The further you dare to fall, the higher you come out. Depth is a resource.
* **Leap away from where you want to go.** Lines throw you back the way you came.
* **Keep is also "take it back".** Ride a bad jump all the way to its start and you are
  standing where you began.
* **Failure is material.** Dying leaves a red *crossing-out* - the arc that killed you,
  dried. Your next attempt can ride it. (Ink runs out after a set length, so it helps
  without solving the room.)
* One charge of ink per touch of real paper. Drops of ink in the air refill it.

Closest relatives: corpse-platformers leave a *body*, line-drawing games let you draw
*anything*, rewinds undo *time*. Here the only pen is your own body, and what it stores is momentum.

## 3. Five drafts

Each is written on whatever paper Pim had. Each adds one idea and re-asks the old ones.

| # | Draft | Paper / palette | New idea |
|---|---|---|---|
| 1 | *I hope this finds you well* | Good stationery. Cream, morning | Keep, grab, fall-to-climb, leap away |
| 2 | *The weather has been* | Back of a ferry timetable. Sea-green, orange | A line belongs to the boat you leapt from |
| 3 | *What I owe* | Ledger paper. Columns of figures | Up-draughts and springs: draw with borrowed speed, then spend it |
| 4 | *And another thing* | Carbon paper. Indigo, night | Every line you keep also appears on the copy, somewhere else |
| 5 | *Perhaps* | Wet notebook page. Rain, red | Everything, with the tide coming in |

**Ending.** The last crossing cannot be jumped. It is built from the arcs of every jump
you failed during the game. Someone who fell four hundred times gets a cathedral. At the
far side the letter gets finished, and it is short.

Optional: three **unsaid words** per draft, on harder side-routes. Each set adds a
postscript to the final letter.

## 4. Feel targets

* 120 Hz kinematic controller; full run speed in ~0.1 s; stops on a coin.
* Coyote time 0.10 s, jump buffer 0.12 s, variable height, apex hang while held, corner nudge.
* Always-on ground shadow and landing ring: depth is never the thing that kills you.
* Death to control in well under a second. Checkpoints every 20-60 s of play.
* Hard but slightly kinder than Celeste: one free take-back per jump, and failures that help.

## 5. How fairness is proved

A headless **swarm** plays every hop with hundreds of randomised, human-shaped attempts
(reaction-quantised inputs, no frame-perfect tricks). Every hop must be solved, and its
success rate is the difficulty number used to order the rooms. Then I play it by hand.

## 6. Look and sound

Paper sculpture and ink: ruled slabs, folded-paper hills, giant stationery, ink outlines
from depth and normals, a calligraphic stroke that thins as you speed up.
Synthesised felt piano, nib scratches, paper thumps. One accent colour, boat red,
reserved for the truth and for failure.

## 7. What the hands-on playthrough found

The finished build was played start to credits with a real keyboard (Claude, driving the
host's input). Every main-route jump was landed for real; none was bypassed. To get round
inference latency the pause menu was used to plan, including in mid-air, so reactions were
**not** tested, only the jumps. 27 crossings-out, 22:30 on the game clock (pauses excluded),
1 of the 15 optional unsaid words collected.

Changed because of it:

| Found while playing | Change |
|---|---|
| KEEP re-grabbed the line just left instead of the blue copy | Other strands in reach win over the one just left |
| KEEP pressed early while rising stuck you back on the old line | Ignored until the rise is nearly over |
| KEEP pressed a moment before a line came into reach wasted the ink on a new one | 0.12 s catch buffer, same as the jump buffer |
| A late KEEP under the ink-drop pillar in *Perhaps* meant bonking on its underside | Pillar made longer, same jump |
| Boat-to-pillar climb in *Perhaps* and the quarter-turn in *And another thing* were the two tightest hops by a distance | Lowered by 0.7 m each |
| Level card showed time since the last "Go on", not for the level | Clock and crossings-out are saved with the checkpoint |
| Unsaid words were hard to read against bright paper | Now a torn scrap in boat red that turns to face you |
| The swarm rated the double ink-drop flight in the *first* draft the tightest hop in the game | Gaps shortened (success under human-like noise 0.09 to 0.86) |
| Lines of the final letter overlapped as you walked | Each now fades before the next arrives |

## 8. Changed after the first human played it

The player: *"It isn't quite clear how to actually get higher... it kinda just became do it over and
over again until you get lucky."* And then the reason: *"To get more speed, it intuitively seems
like you should still let go at the top, not at the bottom where you're lowest."*

They were right, and it was the rule, not the wording. A line used to play the fall backwards, so it
was fastest at the bottom and had nearly stopped at the top. A speed cap also made very long
falls pay *less* if you let go at once. Highest point reached above the page (m), `tools/bench.sh`:

| Fell | Before: at once | Before: at the top | Now: at once | Now: at the top |
|---|---|---|---|---|
| 3 m | 7.6 | 4.7 | 0.9 | **7.3** |
| 7 m | 10.1 | 5.5 | -2.7 | **9.9** |
| 12 m | 6.6 | 6.2 | -7.2 | **12.5** |

You are also thrown the way you are leaning, not backwards along your old arc.

The swarm missed all this because it searches for whatever works; it never asks what a person would
try first. Two tests now do. `tools/human.sh` is a plain player with no search: leap, fall a set
distance, hold, let go at the top, steer at the next thing. It crosses 117 of the 149 jumps that way.
`TOP=1 tools/hops.sh` is the swarm, only ever allowed to let go at the top; it covers the springs, draughts
and floating words the plain player can't judge. Between them every jump passes. To get there, ink drops
moved to where a good throw comes down (drafts 1, 2, 5), and five ledges came slightly closer.

Teaching, in order: a pale comma performs the move at the first wall that can't be jumped; a bead
marks the top of your line, with dots rising to the height it will throw you; and the game
says "too soon" or "held on past the top". After five good throws the words, the bead and the dots all go.

## 9. The new throw, played by hand

Claude played this version on the real keyboard and mouse: draft 1 start to finish, draft 2 as far as its
sixth room, three carbon rooms of draft 4, and the first tide room and the whole last room of draft 5 (one life). Draft 3,
the last two rooms of draft 2 and the rest of 4 and 5 were
**not** replayed by hand on this version; the bots cover them.

| Found while playing | Change |
|---|---|
| You cross the top so fast there is hardly a "top" to see; 0.2 s late was a full throw, 0.21 s was nothing | The ride eases off as the line flattens, and a late throw fades instead of vanishing |
| Letting go too soon carried you over your own line; holding again caught it at the crest and gave nothing | A line always throws as hard as you fell drawing it, wherever you catch it |
| KEEP before any fall just slid you home in silence, the likeliest first mistake | "fall first, then hold". And "too soon!" now adds "hold again", because that works |
| Your own line ran through the camera and hid you | Lines thin to a hair near the camera |
| Falling further is rewarded, but many walls ended a few metres down, so a good long drop took you underneath | 45 climbing walls reach 12.5 m below where you leap from |
| A boat pushing your line into a wall ended the ride | Rides scrape along walls; only being held 2 m off the line ends one |
| Catching another line while rising from a good throw could swap 24 m/s for 7 | While rising, only a line that takes you higher can be caught |
| A boat's drift lasted the whole flight, and flights are now 2 s, not 0.8 | It fades after the first half second |
| Ink drops were missed by a metre at the new falling speeds | Pickup radius 1.7 to 2.2 m |
| The quarter-turn ledge in *And another thing* was still the hardest by a distance | 1 m closer |

**Is it too easy now?** The climb itself is, on purpose: it can be learned as a rhythm. What is left to be good at
is steering, how far to fall (too far sails you over the ledge), boats, drops, and catching copies at speed.
