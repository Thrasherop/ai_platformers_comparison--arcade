# Skybound: Procedural 3D First-Person Platformer

A challenging 3D first-person platformer with procedurally generated levels, built with Python and OpenGL.

## Features

- First-person movement with jumping and double-jumping
- Every level is a cloud of platforms to climb: the exit is at the summit, 20 to 60 m above the start
- No fixed path: two or three separate routes between checkpoints, treasure islands to the sides,
  and any jump you can make is allowed, so routes can be mixed freely
- Procedurally generated levels that get bigger and harder
- Five enemy types, each with its own behaviour
- Hazards: spikes, retracting spikes, flame jets, saws, laser arms and crushers
- Updrafts, elevators, bounce pads and spiral towers to gain height, plus platforms that slide, crumble or blink
- Score, coins, chests, lives, extra lives and a saved high score
- Five biomes (a new one every two levels)
- Every level is checked to be finishable: from every platform there is a way to the exit

## Installation

1. Ensure Python 3.10 or higher is installed
2. Create and activate a virtual environment:
   ```
   python -m venv venv
   .\venv\Scripts\Activate.ps1   # Windows PowerShell
   ```
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

You need a graphics driver with OpenGL 3.3 or newer.

## How to play

```
python main.py
```

Optional: `--level 5` starts at a level, `--seed 42` always gives the same levels.

### Controls

- **WASD** (or arrow keys): Move
- **Space**: Jump (press again in the air for a double jump)
- **Mouse**: Look around
- **Left click**: Attack / interact (chests, barrier switches)
- **ESC**: Pause menu
- **R**: Restart level (when dead)
- **F11**: Fullscreen

Mouse sensitivity, volume, field of view, inverted look and fullscreen are in Settings.

### Rules

- Reach the portal at the top. The gauge on the left shows your height, the checkpoints and the exit;
  markers on screen point to the exit and the next checkpoint.
- You have 3 lives with 3 hearts each. Enemies and traps cost one heart.
- Landing on something lower costs nothing but height. Falling into the void costs a heart and returns you
  to your highest checkpoint. Reaching a checkpoint gives a heart back.
- Landed far below? "Back to checkpoint" in the pause menu takes you up again for one heart.
- With no hearts left you lose a life, and R restarts the level. With no lives left, the run is over.
- Every 5,000 points gives an extra life.
- The exit portal has a tall white beam, and checkpoints have yellow ones. Coins mark some of the jumps.
- The scenery in the distance is out of reach: everything within jumping range is solid.

### Ways up

| Piece | How it works |
|---|---|
| Updraft (spinning fan) | Step in, ride to the top, steer out and jump |
| Bounce pad (green) | Throws you about 7 m up; you still have your air jump |
| Elevator and slider (blue) | Jump off an elevator near the top of its ride |
| Spiral tower | Stones winding around a pillar, with coins on top |
| Crumbling (cracked) and blinking (purple) platforms | Keep moving |

### Enemies

| Enemy | What it does | How to beat it |
|---|---|---|
| Crawler | Walks back and forth | Hit or stomp it |
| Hopper | Leaps at you | Two hits |
| Turret | Shoots slow orbs | Hit an orb to send it back |
| Flyer | Turns red, then swoops | Sidestep, or hit it as it arrives |
| Charger | Winds up, then rushes | Sidestep, then hit it while it is tired |

## Project structure

- `main.py` - Entry point and main game loop
- `engine/` - `renderer.py`, `camera.py`, `input_handler.py`, `meshes.py`, `audio.py` (synthesised sounds)
- `game/` - `player.py`, `level_generator.py`, `enemies.py`, `platforms.py`, `game_state.py`, plus
  `jumps.py` (which jumps are possible), `hazards.py`, `items.py`, `biomes.py`, `effects.py` and `view.py` (what gets drawn)
- `ui/` - `hud.py`, `menu.py`
- `assets/` - `shaders/` and `textures/`
- `tests/` - automated tests, including a bot that plays levels
- `tools/` - regenerates the textures and takes screenshots

`save.json` holds the high score and settings. Delete it to start fresh.

## Tests

```
python -m unittest tests.test_game
python -m tests.survey 6 15       # the bot plays 6 versions of levels 1 to 15 by four different ways
python -m tests.survey 4 12 all   # the bot visits every platform (slow)
```
