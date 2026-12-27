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
| Release / run off an end | You are let go at the speed you were travelling. |
| JUMP while riding | You are let go at that speed **plus** a jump. |

The rule that makes it a platformer and not a grapple:
**a line remembers how fast it was drawn, at every point along it.**

Consequences, none of which are special-cased:

* **Falling stores height.** Drop, keep, ride back up at the speed you fell, jump off.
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
