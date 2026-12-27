import glfw
import numpy as np
import ctypes
import time

from engine.camera import Camera
from engine.input_handler import InputHandler
from engine.renderer import Renderer
from engine.utils import load_texture

from game.game_state import GameState
from game.level_generator import LevelGenerator
from game.player import Player
from game.enemies import Enemy
from game.platforms import Platform

from ui.menu import create_quad_shader
from ui.hud import HUD

# ----------------------------------------------------------------------
# Window / OpenGL init
# ----------------------------------------------------------------------
glfw.init()
glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)

WIDTH, HEIGHT = 1280, 720
window = glfw.create_window(WIDTH, HEIGHT, "Procedural 3D FPS", None, None)
glfw.make_context_current(window)
glfw.set_input_mode(window, glfw.STICKY_KEYS, True)

from OpenGL.GL import *
glEnable(GL_DEPTH_TEST)

# ----------------------------------------------------------------------
# Core objects
# ----------------------------------------------------------------------
camera = Camera(position=[0.0, 1.8, 3.0])
input_handler = InputHandler(window)

renderer = Renderer("assets/shaders/default.vert",
                   "assets/shaders/default.frag")

# A single texture for world objects
texture = load_texture("assets/textures/wood.png", unit=0)
# A dummy texture used by the HUD (same image for now)
font_tex = load_texture("assets/textures/wood.png", unit=1)

hud_shader = create_quad_shader()
hud = HUD(font_tex, hud_shader)

state = GameState()
current_level = 0
level_gen = LevelGenerator(current_level)
player = Player(start_pos=[0.0, 1.8, 0.0])

# spawn a few enemies
enemies = [Enemy([5.0, 1.8, 0.0]), Enemy([15.0, 1.8, 0.0])]

# ----------------------------------------------------------------------
# Helper functions
# ----------------------------------------------------------------------
def get_view_matrix():
    # The matrix returned by Camera.get_view_matrix() is row‑major.
    # Convert to column‑major before sending to OpenGL.
    return camera.get_view_matrix().T


def get_projection_matrix():
    fov = 45.0
    aspect = WIDTH / HEIGHT
    near, far = 0.1, 100.0
    f = 1.0 / np.tan(np.radians(fov) / 2)
    proj = np.zeros((4, 4), dtype=np.float32)
    proj[0, 0] = f / aspect
    proj[1, 1] = f
    proj[2, 2] = (far + near) / (near - far)
    proj[2, 3] = (2 * far * near) / (near - far)
    proj[3, 2] = -1.0
    # Return column‑major
    return proj.T


def translate(mat, vec):
    """Set the translation part (column‑major)."""
    m = mat.copy()
    m[0, 3] = vec[0]
    m[1, 3] = vec[1]
    m[2, 3] = vec[2]
    return m


def scale(mat, vec):
    m = mat.copy()
    m[0, 0] *= vec[0]
    m[1, 1] *= vec[1]
    m[2, 2] *= vec[2]
    return m


def draw_scene():
    for plat in level_gen.platforms:
        model = np.identity(4, dtype=np.float32)
        model = translate(model, plat.pos)
        model = scale(model, plat.size)
        renderer.draw_cube(model)

    for enemy in enemies:
        model = np.identity(4, dtype=np.float32)
        model = translate(model, enemy.pos)
        renderer.draw_cube(model)


def check_collisions():
    global level_gen, current_level, enemies, player

    p_min, p_max = player.get_aabb()

    # Platform collisions
    for plat in level_gen.platforms:
        m_min, m_max = plat.get_aabb()
        if (p_max[0] < m_min[0] or p_min[0] > m_max[0] or
            p_max[1] < m_min[1] or p_min[1] > m_max[1] or
            p_max[2] < m_min[2] or p_min[2] > m_max[2]):
            continue
        # push player up
        player.pos[1] = m_max[1] + 0.9
        player.vel[1] = 0
        player.on_ground = True
        player.jump_count = 0

    # Enemy collisions
    for enemy in enemies:
        e_min, e_max = enemy.get_aabb()
        if (p_max[0] < e_min[0] or p_min[0] > e_max[0] or
            p_max[1] < e_min[1] or p_min[1] > e_max[1] or
            p_max[2] < e_min[2] or p_min[2] > e_max[2]):
            continue
        # hit enemy
        state.lives -= 1
        if state.lives <= 0:
            state.game_over = True
        else:
            player.pos = np.array([0.0, 1.8, 0.0], dtype=np.float32)
        break

    # Exit
    exit_pt = level_gen.exit_point
    if exit_pt:
        e_min, e_max = exit_pt.get_aabb()
        if not (p_max[0] < e_min[0] or p_min[0] > e_max[0] or
                p_max[1] < e_min[1] or p_min[1] > e_max[1] or
                p_max[2] < e_min[2] or p_min[2] > e_max[2]):
            # finished level
            current_level += 1
            level_gen = LevelGenerator(current_level)
            player.pos = np.array([0.0, 1.8, 0.0], dtype=np.float32)
            enemies = [Enemy([5.0, 1.8, 0.0]), Enemy([15.0, 1.8, 0.0])]


# ----------------------------------------------------------------------
# Main loop
# ----------------------------------------------------------------------
prev_time = glfw.get_time()
while not glfw.window_should_close(window):
    curr_time = glfw.get_time()
    dt = curr_time - prev_time
    prev_time = curr_time

    glfw.poll_events()

    if state.game_over:
        # pause the game – you can add a menu here
        pass

    if not state.paused:
        mx, my = input_handler.get_mouse_delta()
        camera.process_mouse_movement(mx, my)

        player.update(dt, input_handler, camera)

        for enemy in enemies:
            enemy.update(dt)

        check_collisions()

    # ------------------------------------------------------------------
    # Render
    # ------------------------------------------------------------------
    glClearColor(0.4, 0.6, 0.9, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

    glUseProgram(renderer.shader)
    glUniformMatrix4fv(glGetUniformLocation(renderer.shader, "view"),
                       1, GL_FALSE, get_view_matrix())
    glUniformMatrix4fv(glGetUniformLocation(renderer.shader, "projection"),
                       1, GL_FALSE, get_projection_matrix())
    glUniform3f(glGetUniformLocation(renderer.shader, "lightPos"),
                10.0, 10.0, 10.0)
    glUniform3f(glGetUniformLocation(renderer.shader, "viewPos"),
                camera.pos[0], camera.pos[1], camera.pos[2])

    glActiveTexture(GL_TEXTURE0)
    glBindTexture(GL_TEXTURE_2D, texture)
    glUniform1i(glGetUniformLocation(renderer.shader, "texture_diffuse1"), 0)

    draw_scene()

    # ------------------------------------------------------------------
    # HUD – very simple
    # ------------------------------------------------------------------
    glUseProgram(hud_shader)
    glUniform1i(glGetUniformLocation(hud_shader, "tex"), 1)
    glActiveTexture(GL_TEXTURE1)
    glBindTexture(GL_TEXTURE_2D, font_tex)

    # Lives
    for i in range(state.lives):
        hud.draw_text(' ', -0.9 + i * 0.12, 0.8, 0.1)

    # Score (placeholder – just a single quad)
    hud.draw_text(' ', -0.9, 0.7, 0.08)

    glfw.swap_buffers(window)

glfw.terminate()
