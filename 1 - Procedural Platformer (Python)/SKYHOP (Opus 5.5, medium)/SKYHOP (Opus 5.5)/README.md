# SKYHOP: Procedural 3D First-Person Platformer

A challenging 3D first-person platformer with procedurally generated levels, built with Python, pygame and OpenGL (GLSL shaders).

## Features
- First-person 3D movement with jumping and double jumping (plus coyote time and jump buffering)
- Procedurally generated levels that get harder each level (wider gaps, smaller platforms, more traps and enemies)
- Three enemy types:
  - **Grunt** (red): patrols its platform and charges when you get close. Shoot it twice or stomp it.
  - **Wisp** (purple): floats over gaps and hunts you when you're near. Shoot it or stomp it.
  - **Sentry** (orange turret): fires energy orbs at you. Its barrel glows before it fires. It takes 3 shots and can't be stomped.
- Platform types: static, sliding (blue stripe), rising/sinking (cyan stripe), crumbling (brown, falls after about 0.6 s, then respawns) and bounce pads (yellow)
- Hazards: spike beds, timed laser walls (they flicker orange just before switching on), and a deadly floor
- Score: coins (10, or 25 for green gap coins), kills (50/75/100), plus level, time, health and all-coins bonuses. The high score is saved.
- Five biomes, each with its own look: Verdant Meadows, Scorched Dunes, Frozen Peaks (slippery ice), Molten Core (lava) and Void Sanctum. The biome changes every 2 levels.
- Linear levels: one chain of platforms from the start pad to the exit portal, with a progress bar on the HUD

## Installation
1. Make sure Python 3.10 or higher is installed.
2. Create and activate a virtual environment:
```
python -m venv venv
.\venv\Scripts\Activate.ps1 # Windows PowerShell
```
3. Install the dependencies:
```
pip install -r requirements.txt
```

## How to Play
```
python main.py
```
Optional: `--level N` (start on level N), `--seed S` (a fixed world seed), `--fullscreen`.

### Controls
- **WASD**: move
- **Space**: jump (press again in the air to double jump)
- **Mouse**: look around
- **Left Click**: fire an energy bolt (hold to keep firing)
- **ESC**: pause menu
- **R**: restart the level (when dead)

### Gameplay
- Get from the start pad to the glowing portal.
- You have 3 lives and 100 HP per life. Falling into the floor kills you instantly.
- Restarting a level after a death rebuilds the same layout, and your score goes back to what it was when the level started.
- A blob shadow under you shows where you'll land.

## Testing
```
python -m tests.test_levels    # headless: physics-checks that every generated jump is possible, plus a smoke simulation
python -m tests.render_check   # opens the game, drives each screen and saves screenshots to ./screens
```
`test_levels` generates 25 levels × 12 seeds and performs every jump with the real player physics. All of them must land. The generator's largest gap is 6.0 m. With a perfect double jump the player can clear about 8 m, so there is room for human error.

## Project Structure
- `main.py`: entry point, app state machine and main loop (fixed 120 Hz physics)
- `engine/`
  - `renderer.py`: OpenGL renderer. Boxes are batched into VBOs; the HUD is drawn as a texture overlay.
  - `camera.py`: first-person camera
  - `input_handler.py`: keyboard and mouse input (mouse grab and relative motion)
  - `glmath.py`: matrix helpers
- `game/`
  - `player.py`: player controller and physics (AABB collision, riding moving platforms)
  - `level_generator.py`: procedural level generation and biomes
  - `enemies.py`: enemy AI and projectiles
  - `platforms.py`: platform types and hazards
  - `game_state.py`: states, session (score, lives, levels) and world simulation
  - `scene.py`: turns game objects into draw batches
- `ui/`
  - `hud.py`: in-game HUD
  - `menu.py`: main and pause menus and message screens
- `assets/shaders/`: GLSL shaders
- `assets/textures/`: empty (textures are procedural)
- `tests/`: headless level tests and a render check
