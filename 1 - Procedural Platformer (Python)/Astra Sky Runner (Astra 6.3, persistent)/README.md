# Astra · Sky Runner

A first-person platformer built with Python, pygame-ce and OpenGL 3.3. Jump between floating decks, shoot machines, and reach the green ring. A new run generates a fresh route.

## Play on this PC

Double-click **Play Astra.cmd** in this folder, or open PowerShell here and run

```powershell
.\venv\Scripts\python.exe main.py
```

Select **Start run** or press **Enter**. Hold **W** to build speed. Use a single jump for the first gap. For a long gap, make the second jump near the top of the first one. Release **W** to brake when you are over the next platform.

![First-person view of the opening jump in Sky Gardens](assets/gameplay.png)

## Fresh setup

Use Python 3.10 or newer and an OpenGL 3.3 capable GPU with its graphics driver. No extra downloads are needed for art or sound. The Python launcher on Windows can select an installed Python even when the system's `python` shortcut points to the Microsoft Store.

```powershell
py -3 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

If activation is disabled, use the interpreter directly.

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe main.py
```

On Linux, use `python3 -m venv venv` and `source venv/bin/activate` before installing the requirements. The pause menu shows your run's seed. Use that number in a command like `python main.py --seed 63` to repeat the same courses.

## Controls

| Input | Action |
| --- | --- |
| W A S D | Move forward, left, back, right |
| Mouse | Look and aim |
| Space | Jump. Release and press again for one air jump. |
| Left mouse | Hold to shoot. Click near the ring to exit. |
| Esc | Pause, resume, or return from a submenu |
| R after death | Retry this level, or start a new run after game over |
| F11 | Toggle fullscreen |
| Arrow keys and Enter | Navigate menus and change settings |

Losing window focus pauses the game. Change mouse sensitivity, vertical inversion, field of view, volume and fullscreen under **Settings**.

## Reading a course

- **Cyan arrows** point down the route. **Two gold arrows** mark long jumps. The two bars by JUMP show the jumps still available.
- **Gold shards** are optional. On a spike platform, follow the shard along the clear side. Jump over red lasers or wait until the posts turn green.
- **Purple decks** move sideways. **Orange decks** start collapsing 1.45 seconds after you land.
- **Patrol drones** sweep back and forth. **Sentries** fire aimed bolts. **Hunters** leave their dock and chase you within a limited range. Shoot or evade them. The reticle turns red on a target.
- **The green ring** ends the level. Walk into it or use the left mouse button while standing close. Choose **Next level** to continue.

## Progression and scoring

Each run starts with three lives. The shield can take three hits per life. After a hit you have 1.5 seconds of protection. Falling or exhausting your shield costs one life. Retrying rebuilds the same level and restores the score banked at its start. A clear restores one life up to the three-life cap. After the last life the next run starts at level 1.

| Action | Points |
| --- | ---: |
| Land farther along the route | 25 |
| Collect a shard | 100 |
| Destroy a patrol drone, sentry, or hunter | 150 / 200 / 250 |
| Clear the level | 500 |
| Find every shard in the level | 300 bonus |
| Finish early | 10 per full second under par |

Sky Gardens, Ember Mesa, Frostline and Neon Rift cycle as you progress. Later courses add longer gaps, faster enemies, narrower landings and more hazards. Courses grow from 11 to 24 jumps. There is no final level. Settings and personal bests are stored in `profile.json` alongside the game. Runs are in memory.

## Verification

With the environment active, run the following from the project directory.

```powershell
python -m unittest discover -v
python -m tests.playthrough
python -m tests.render_check
python -m tests.loop_check
```

The first two commands exercise the simulation without a display. The traversal test uses movement keys, mouse aim, firing and timed jumps to complete 96 courses. The last two open hidden OpenGL windows to check rendering, menus and SDL input. Test captures and temporary profiles stay in `.test-output`.

## Source map

- `main.py` handles the window, menu transitions and fixed-step loop.
- `engine/` contains rendering, meshes, scenery, input, camera, audio and profile storage.
- `game/` contains the player, procedural generator, platforms, enemies, combat and scoring.
- `ui/` draws the HUD and menus.
- `assets/shaders/` contains the GLSL programs. Geometry, textures and sound effects are generated locally.
