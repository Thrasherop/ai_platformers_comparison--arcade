# SKYHOP: Procedural 3D First-Person Platformer

A challenging 3D first-person platformer with procedurally generated levels, built with Python, pygame and OpenGL (GLSL shaders).

## Features
- First-person 3D movement with jumping and double jumping (plus coyote time and jump buffering)
- **Levels are 3D clouds of floating platforms.** The exit portal is high above the start, so you have to climb. The main route winds around and up the cloud in every direction. Side branches go up, down and sideways, giving alternate routes, shortcuts and bonus gems. Fall and you'll usually land on something lower and lose height, unless you go all the way down to the deadly floor.
- Each level is harder than the last: the goal is higher (14 m on level 1, up to 56 m), the cloud is wider, gaps are longer, climbs are steeper, platforms are smaller, and there are more moving platforms, traps and enemies
- Three enemy types:
  - **Grunt** (red): patrols its platform and charges when you get close. Shoot it twice or stomp it.
  - **Wisp** (purple): floats in the air between platforms and hunts you when you're near. Shoot it or stomp it.
  - **Sentry** (orange turret): fires energy orbs at you. Its barrel glows before it fires. It takes 3 shots and can't be stomped.
- Platform types: static, sliding (blue stripe), lifts that carry you up and down (cyan stripe), crumbling (brown, falls about 0.9 s after you land, then respawns) and bounce pads (yellow, launch you 3.5-5.5 m up to the next ledge)
- Hazards: spike beds, timed laser walls (they flicker orange just before switching on), and a deadly floor
- Finding your way: a compass at the top of the screen points to the exit and shows how far away and how far up it is. A beam of light rises from the portal and shows through fog. An altitude meter on the right shows your current height and the highest point you've reached.
- Checkpoint flags along the main route (red, turning green when touched)
- Score: coins (10 each, 25 for green mid-air coins, 50 for gems at the end of side branches), kills (50/75/100), plus level, time, health and all-coins bonuses. The high score is saved.
- Five biomes, each with its own look: Verdant Meadows, Scorched Dunes, Frozen Peaks (slippery ice), Molten Core (lava) and Void Sanctum. The biome changes every 2 levels.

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
- **R**: restart from your last checkpoint (when dead). To restart the whole level, use Restart Level in the pause menu.

### Gameplay
- Climb from the start pad up to the glowing portal at the top of the cloud.
- You have 3 lives and 100 HP per life. Falling all the way into the floor kills you instantly.
- After a death, press R to go back to your last checkpoint flag (or the start). Coins you collected and enemies you defeated stay that way. Restart Level in the pause menu rebuilds the same layout from scratch and puts your score back to what it was when the level started.
- A blob shadow under you shows where you'll land, which matters when dropping between layers.

## Testing
```
python -m tests.test_levels    # headless; about 30 s
python -m tests.render_check   # opens the game, drives each screen and saves screenshots to ./screens
```
`test_levels` checks:
- **Every level can be finished.** For levels 1-20 x 10 seeds, every step of the main route (about 6,600 jumps) is done with the real player physics: run, jump, double jump at the apex and steer. Nearby platforms are solid during the jump, and moving platforms and lifts are tried at both ends and the middle of their travel. Every step must land.
- **Levels are really 3D.** The exit is at least 13 m up, the route heads in at least 5 of the 8 compass directions, and there are off-route platforms.
- **The cloud is connected.** A physics-checked search from the start reaches the exit. In the sampled levels, every platform in the cloud turned out to be reachable.
- **Checkpoints, restarts and long runs work.** Respawning at a checkpoint and restarting a level behave correctly, and a 60-second random-input simulation on several levels runs without errors.

How the generator guarantees this: each step stays within measured jump limits that leave a big margin. For example, with no height change the generator allows at most 5.5 m, while a perfect run and double jump clears 7.8 m. Climbs are at most 2.4 m (the physical limit is 2.8 m). Platforms stacked above each other keep at least 3.6 m of headroom, bounce pads have 9 m of open sky above them, and no platform may sit in the flight path of a route jump.

## Project Structure
- `main.py`: entry point, app state machine and main loop (fixed 120 Hz physics)
- `engine/`
  - `renderer.py`: OpenGL renderer. Boxes are batched into VBOs; the HUD is drawn as a texture overlay.
  - `camera.py`: first-person camera
  - `input_handler.py`: keyboard and mouse input (mouse grab and relative motion)
  - `glmath.py`: matrix helpers
- `game/`
  - `player.py`: player controller and physics (AABB collision, riding moving platforms)
  - `level_generator.py`: procedural 3D level generation (main route, branches, spacing rules, jump paths) and biomes
  - `enemies.py`: enemy AI and projectiles
  - `platforms.py`: platform types and hazards
  - `game_state.py`: states, session (score, lives, checkpoints, levels) and world simulation
  - `scene.py`: turns game objects into draw batches
- `ui/`
  - `hud.py`: in-game HUD (compass, altitude meter, health, score)
  - `menu.py`: main and pause menus and message screens
- `assets/shaders/`: GLSL shaders
- `assets/textures/`: empty (textures are procedural)
- `tests/`: headless level tests and a render check
