THE HEM OF THE SEA
A tiny backstage platformer for Windows x64 | Godot 4.7.2

Run Hem.exe. Enter starts or continues. Left and right select an unlocked
set on the title screen. Progress saves beside the executable at each spool.
Keep the game in a writable folder.
Player progress goes into hem-player.cfg. A separate rehearsal slot is
used for development playtests (Hem.exe -- --rehearsal).

WASD move relative to view. Shift allows fine positioning.
Hold Space for full height. Release early to cut a jump short.
Q/E orbit. Hold the right mouse button and drag to adjust angle and height.
Optional mouse controls use direction from the centre of the view. Point
up to travel forward. Hold middle to run or left to jump and run.
C faces down the seam or towards the next stepping stone.
R retries this spool. Esc pauses. M toggles sound. X exits from menus.

First stitch
1. Stand in the mint circle on the spool. Hold W and Space together.
   Pass through the eye, then let go of movement when you land.
2. Stand in the brass circle on the receiving board. Press C.
3. Follow the green ribbon. Jump near its tip to the mint-edged board.
4. Press C on each board to face the next one. Jump to the gold doorway.
   Each doorway banks the stitch. Release movement before starting again.

A seam remembers your takeoff depth, sideways motion and height.
Moving backwards before launch adds length. Steer in flight to curve it.
A pink eye mirrors sideways motion. The little mint marks above the eye
show the ideal crossing line when the eye starts moving. Aim there when
the eye is passing through it. The dotted path estimates your stitch.
Try leaving a travelling board as it approaches its destination.

Five acts, six sets each. The Apron has two spools per set. Rain Department,
The Dressing Glass and The Fly Loft have three. Last Curtain has four.

Development
Open project.godot for the source project. The included Windows template is
for exporting from the editor. The playable file is Hem.exe.
For a non-interactive route check run
Hem.exe --headless -- --qa --scenery
The simulation skips save reads and writes. It exercises the same movement
and collision routines as the game. It does not measure human feel or time.
