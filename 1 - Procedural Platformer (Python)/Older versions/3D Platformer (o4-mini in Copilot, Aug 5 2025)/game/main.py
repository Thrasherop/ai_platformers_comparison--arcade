import pygame
from pygame.locals import DOUBLEBUF, OPENGL, QUIT

from engine.renderer import Renderer
from engine.input_handler import InputHandler
from camera import Camera
from player import Player
from game_state import GameState

def main():
    # initialize Pygame + OpenGL window
    pygame.init()
    pygame.display.set_mode((800, 600), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Procedural FPS Platformer")
    clock = pygame.time.Clock()

    # subsystems
    renderer = Renderer(800, 600)
    input_handler = InputHandler()
    camera = Camera()
    player = Player(camera)
    state = GameState(player, camera)

    # main loop
    while True:
        delta = clock.tick(60) / 1000.0

        input_handler.poll_events()
        camera.update(input_handler.dx, input_handler.dy)
        state.update(delta, input_handler)

        renderer.render(state)
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
        input_handler.poll_events()
        camera.update(input_handler.dx, input_handler.dy)
        state.update(delta, input_handler)

        renderer.render(state)
        glfw.swap_buffers(window)
        glfw.poll_events()

    glfw.terminate()

if __name__ == "__main__":
    main()
