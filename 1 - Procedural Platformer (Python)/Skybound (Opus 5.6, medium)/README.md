# Skybound: Procedural 3D First-Person Platformer

A challenging 3D first-person platformer with procedurally generated levels, built with Python and OpenGL.

## Features

- First-person movement with jumping and double-jumping
- Procedurally generated levels that get longer and harder
- Five enemy types, each with its own behaviour
- Hazards: spikes, retracting spikes, flame jets, saws, laser arms and crushers
- Platforms that move, crumble, blink in and out, or launch you upwards
- Score, coins, chests, lives, extra lives and a saved high score
- Five biomes (a new one every two levels)
- One linear path from start to exit, with every gap checked against the player's real jump distance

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

- You have 3 lives with 3 hearts each. Enemies, traps and falls cost one heart.
- After a fall you return to the last checkpoint. Reaching a checkpoint gives a heart back.
- With no hearts left you lose a life, and R restarts the level. With no lives left, the run is over.
- Every 5,000 points gives an extra life.
- The exit portal has a tall white beam, and checkpoints have yellow ones. Coins mark many of the jumps.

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
  `hazards.py`, `items.py`, `biomes.py`, `effects.py` and `view.py` (what gets drawn)
- `ui/` - `hud.py`, `menu.py`
- `assets/` - `shaders/` and `textures/`
- `tests/` - automated tests, including a bot that plays levels
- `tools/` - regenerates the textures and takes screenshots

`save.json` holds the high score and settings. Delete it to start fresh.

## Tests

```
python -m unittest tests.test_game
python -m tests.survey 12 20      # the bot plays 12 versions of levels 1 to 20 (takes minutes)
```
