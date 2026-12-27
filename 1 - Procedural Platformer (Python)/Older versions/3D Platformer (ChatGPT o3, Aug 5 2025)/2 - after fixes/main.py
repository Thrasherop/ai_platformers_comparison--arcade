import sys
import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

from engine.camera import Camera
from engine.renderer import Renderer
from engine.input_handler import InputHandler
from game.game_state import GameState

def main():
    pygame.init()
    display = (1280, 720)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Procedural 3D Platformer MVP")
    clock = pygame.time.Clock()

    glEnable(GL_DEPTH_TEST)
    camera = Camera(display)
    renderer = Renderer()
    input_handler = InputHandler()
    state = GameState(camera)

    running = True
    while running:
        dt = clock.tick(60) / 1000.0  # seconds
        for event in pygame.event.get():
            if event.type == QUIT:
                running = False
            input_handler.process_event(event, camera, state)

        input_handler.update(camera, state, dt)
        state.update(dt)

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        camera.apply()
        renderer.render(state)
        renderer.render_hud(state)  # Updates window caption with score/lives
        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
