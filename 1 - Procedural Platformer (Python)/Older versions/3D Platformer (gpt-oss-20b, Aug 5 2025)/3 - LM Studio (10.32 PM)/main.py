# main.py
import glfw
import numpy as np

from OpenGL.GL import *

from camera import Camera
from input_handler import InputHandler
from game_state import GameState
from level_generator import generate_level
from player import Player
from renderer import Renderer
from hud import HUD


def framebuffer_size_callback(window, w, h):
    """Called when the window is resized."""
    glViewport(0, 0, w, h)
    renderer.width = w
    renderer.height = h
    hud.set_window_size(w, h)


# ------------------------------------------------------------------
# Initialise GLFW & OpenGL context
# ------------------------------------------------------------------
if not glfw.init():
    raise Exception("Could not initialize GLFW")

glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_COMPAT_PROFILE)

WIDTH, HEIGHT = 1280, 720
window = glfw.create_window(WIDTH, HEIGHT, "Procedural FP Platformer", None, None)
if not window:
    glfw.terminate()
    raise Exception("Could not create GLFW window")

glfw.make_context_current(window)
glfw.set_input_mode(window, glfw.CURSOR, glfw.CURSOR_DISABLED)

# ------------------------------------------------------------------
# Create core objects
# ------------------------------------------------------------------
input_handler = InputHandler()
glfw.set_key_callback(window, input_handler.key_callback)
glfw.set_cursor_pos_callback(window, input_handler.mouse_move_callback)
glfw.set_framebuffer_size_callback(window, framebuffer_size_callback)

renderer = Renderer(WIDTH, HEIGHT)
camera  = Camera(position=np.array([0.0, 1.8, 5.0], dtype=np.float32))
game_state = GameState()

# Generate first level
platforms, enemies = generate_level(game_state.level)

# Compute start platform top and create player
start_plat = platforms[0]
player_start_y = start_plat['pos'][1] + start_plat['size'][1]/2.0 + 0.9   # half of player height
player_pos = np.array([start_plat['pos'][0], player_start_y, start_plat['pos'][2]], dtype=np.float32)
player = Player(position=player_pos)

hud = HUD(renderer)

glfw.swap_interval(1)      # VSync

# ------------------------------------------------------------------
# Main loop
# ------------------------------------------------------------------
last_time = glfw.get_time()
while not glfw.window_should_close(window):
    current_time = glfw.get_time()
    dt           = current_time - last_time
    last_time    = current_time

    # ---- Input handling ----
    glfw.poll_events()

    # Toggle pause on ESC
    if input_handler.is_key_just_pressed(glfw.KEY_ESCAPE):
        game_state.pause()

    # Restart level when dead and R pressed
    if game_state.state == GameState.DEAD:
        if input_handler.is_key_just_pressed(glfw.KEY_R):
            platforms, enemies = generate_level(game_state.level)
            start_plat = platforms[0]
            player_start_y = start_plat['pos'][1] + start_plat['size'][1]/2.0 + 0.9
            player.reset(np.array([start_plat['pos'][0], player_start_y, start_plat['pos'][2]], dtype=np.float32))
            camera.pos = player.pos
            game_state.state = GameState.RUNNING

    # ---- Update logic (only when running) ----
    if game_state.state == GameState.RUNNING:
        # Camera movement from mouse
        camera.process_mouse_movement(input_handler.mouse_dx, input_handler.mouse_dy)

        # Player physics
        player.update(dt, input_handler, camera, platforms, enemies, game_state)

        # Enemy AI
        for enemy in enemies:
            enemy.update(dt)

        # Collision with enemies
        p_min, p_max = player.get_aabb()
        for enemy in enemies:
            e_min, e_max = enemy.get_aabb()
            if (
                p_min[0] < e_max[0]
                and p_max[0] > e_min[0]
                and p_min[1] < e_max[1]
                and p_max[1] > e_min[1]
                and p_min[2] < e_max[2]
                and p_max[2] > e_min[2]
            ):
                game_state.die()
                break

        # Check for level completion
        exit_plat = platforms[-1]
        if player.pos[2] < exit_plat['pos'][2] + 1.0:
            game_state.level += 1
            platforms, enemies = generate_level(game_state.level)
            start_plat = platforms[0]
            player_start_y = start_plat['pos'][1] + start_plat['size'][1]/2.0 + 0.9
            player.reset(np.array([start_plat['pos'][0], player_start_y, start_plat['pos'][2]], dtype=np.float32))
            camera.pos = player.pos

        # Update score (time‑based)
        game_state.score += int(dt * 10)

    else:
        # Even when paused, update camera orientation
        camera.process_mouse_movement(input_handler.mouse_dx, input_handler.mouse_dy)

    # Keep camera at player's position
    if game_state.state != GameState.DEAD:   # during death we keep the dead pose
        camera.pos = player.pos

    # ---- Update HUD textures ----
    hud.update_textures(
        lives=game_state.lives,
        score=game_state.score,
        paused=(game_state.state == GameState.PAUSED),
    )

    # ---- Rendering ----
    glClearColor(0.5, 0.7, 1.0, 1.0)   # light blue sky
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

    width, height = glfw.get_framebuffer_size(window)
    aspect = width / height if height > 0 else 1

    proj_matrix = Renderer.perspective(45.0, aspect, 0.1, 100.0)
    view_matrix = camera.get_view_matrix()

    renderer.set_view_projection(view_matrix, proj_matrix)

    # Draw platforms
    for plat in platforms:
        color = (0.4, 0.4, 0.4, 1.0) if plat["type"] == "normal" else (0.2, 0.8, 0.2, 1.0)
        renderer.draw_cube(plat["pos"], plat["size"], color)

    # Draw enemies
    for enemy in enemies:
        renderer.draw_cube(enemy.pos, enemy.size, (1.0, 0.0, 0.0, 1.0))

    # Render HUD on top
    hud.render()

    glfw.swap_buffers(window)

    # ---- Reset per‑frame input state ----
    input_handler.reset()

# ------------------------------------------------------------------
# Cleanup
# ------------------------------------------------------------------
hud.cleanup()
glfw.destroy_window(window)
glfw.terminate()
