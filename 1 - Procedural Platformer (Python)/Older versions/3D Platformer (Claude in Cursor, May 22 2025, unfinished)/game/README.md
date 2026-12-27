# Procedural 3D First-Person Platformer

A challenging 3D first-person platformer with procedurally generated levels built with Python and OpenGL.

## Features

- First-person 3D movement with jumping and double-jumping
- Procedurally generated levels with increasing difficulty
- Multiple enemy types with unique behaviors
- Environmental hazards and traps
- Score and progression system
- Multiple biomes with unique visual themes
- Linear level progression ensuring a clear path from start to exit

## Installation

1. Ensure Python 3.10 or higher is installed
2. Create and activate a virtual environment:
   ```
   python -m venv venv
   .\venv\Scripts\Activate.ps1  # Windows PowerShell
   ```
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

## How to Play

Run the game:
```
python main.py
```

### Controls

- **WASD**: Move forward/backward/left/right
- **Space**: Jump (press twice for double jump)
- **Mouse**: Look around
- **Left Click**: Attack/Interact
- **ESC**: Pause menu
- **R**: Restart level (when dead)

### Gameplay

- Navigate through procedurally generated levels
- Avoid or defeat enemies
- Collect points and reach the exit
- Each level increases in difficulty
- You have 3 lives - use them wisely!

## Project Structure

- `main.py` - Entry point and main game loop
- `engine/` - Core game engine components
  - `renderer.py` - OpenGL rendering system
  - `camera.py` - First-person camera controller
  - `input_handler.py` - Keyboard and mouse input
- `game/` - Game logic and mechanics
  - `player.py` - Player controller and physics
  - `level_generator.py` - Procedural level generation
  - `enemies.py` - Enemy AI and behaviors
  - `platforms.py` - Platform types and behaviors
  - `game_state.py` - Game state management
- `ui/` - User interface components
  - `hud.py` - In-game HUD
  - `menu.py` - Main and pause menus
- `assets/` - Game assets
  - `shaders/` - GLSL shader files
  - `textures/` - Texture images 