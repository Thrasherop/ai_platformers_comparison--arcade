# SKYBOUND

A first-person endless platformer for Python 3.10+ and desktop OpenGL.
On this machine, double-click **Play.cmd** after setup. Press **Enter** at the title screen.

## Windows setup

From this folder in PowerShell:

```powershell
py -3 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

If PowerShell blocks activation, use `venv\Scripts\python.exe` in place of
`python` in the last two commands. The renderer uses desktop compatibility OpenGL.
All shapes and effects are drawn locally. The game has no audio or network requirements.

## Your first crossing

Move with **WASD** and aim with the **mouse**. Face the arrows. Run toward
the edge, tap **Space**, release, then tap again near the top of the jump.
Look down and release movement over the target to drop straight down.
Two mint bars under the reticle show remaining jumps. Short gaps take one jump.

- **Hold left click** to fire. Aim at the body. Two hits destroy a bot within 24 units.
  Pink sentries patrol, red hunters chase on their platform, and orange turrets fire
  straight shots. Strafe to dodge.
- **Gold crystals** earn 50 points. Each new pad earns 10 and bots earn 100.
- **Red edges** warn of spikes down the center. Land along either side.
  **Orange edges** flash for 1.6 seconds before the pad disappears. Keep moving.
- **Green gates** save your checkpoint and heal you. Reach the **gold gate**
  and click near its center to bank 500 points and advance to a new biome.
- Each of three lives has three health points. A fall costs a whole life.
  Press **R** after death to retry the stage from the latest checkpoint.
  Collected crystals and defeated bots stay gone. At zero lives, **R** starts
  a fresh run with a different seed. Scores last for the current run.
- **Esc** pauses or resumes. **Q** quits from menus. Switching windows pauses play.

Routes get longer, platforms shrink, gaps widen and enemies speed up.
Difficulty caps keep jumps viable. The three biomes repeat as long as you survive.

## Checks

```powershell
python -m unittest -v
python main.py --smoke
```

The route test simulates individual crossings with double jumps, independent
of enemy attacks. The smoke test renders each screen in a hidden OpenGL window
and checks the framebuffer for color variation.
