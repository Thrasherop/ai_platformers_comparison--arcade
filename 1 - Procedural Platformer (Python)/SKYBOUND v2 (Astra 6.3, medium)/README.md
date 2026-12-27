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

## Climb to the summit

Move with **WASD** and look around with the **mouse**. The gold gate is high
above the starting platform. You can leave the center in three directions,
climb around either side of the outer platforms and work back in to a green
checkpoint. Each checkpoint opens another set of routes. The upper-right
display compares your current altitude with the summit height.

The lower-left **radar** rotates with you. Up is straight ahead. Each dot
shows a higher platform you can jump to from the last pad you touched.
Turn until a dot is at the top, then look toward the matching platform.
White arrows on the ground also point to your options. Mint means clear,
pink means a bot, orange means unstable, red means spikes, green means
checkpoint and gold means summit.

Walk a step or two toward your target, tap **Space**, release it, then tap
again near the top of the first jump (about 0.38 seconds later). Every marked
climb needs a double jump. Keep moving until you're over the platform, then
release movement to drop straight down. Look down to check your landing marker.
Two mint bars below the reticle show remaining jumps.

- **Hold left click** to fire. Aim at the body. Two hits destroy a bot within 24 units.
  Pink sentries patrol, red hunters chase on their platform, and orange turrets fire
  straight shots. Strafe to dodge.
- **Gold crystals** earn 50 points. Each new pad earns 10 and bots earn 100.
  You can explore side routes for extra points. Revisiting a pad gives no bonus.
- **Red edges** warn of spikes down the center. Land along either side.
  **Orange edges** flash for 1.6 seconds before the pad disappears. Keep moving.
- **Green gates** save your checkpoint and heal you. Reach the **gold gate**
  and click near its center to bank 500 points and advance to a new biome.
- Each of three lives has three health points. If you miss, steer toward a lower
  platform to save the life and replenish both jumps. Your highest checkpoint
  stays active. Falling below the entire cloud costs a life.
  Press **R** after death to retry the stage from the latest checkpoint.
  Collected crystals and defeated bots stay gone. At zero lives, **R** starts
  a fresh run with a different seed. Scores last for the current run.
- **Esc** pauses or resumes. **Q** quits from menus. Switching windows pauses play.

Stages start with 39 platforms and grow to 77. Later climbs have smaller
landings, greater vertical steps, more hazards and faster enemies. Each section
keeps a continuous route free of traps and bots. Heights and gaps are capped
so every marked jump stays within double-jump range. The three biomes repeat
as long as you survive.

## Checks

```powershell
python -m unittest -v
python main.py --smoke
```

The tests check route connectivity and simulate every marked jump on 42 seeded
levels. They also run 12 complete climbs with enemies and traps active, enter
the gate and check the stage transition. Other tests cover falls, checkpoints,
scoring, combat, controls and traps. The smoke test draws the game in a hidden
OpenGL window and checks the framebuffer for color variation.
