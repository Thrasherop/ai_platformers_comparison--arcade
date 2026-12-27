from OpenGL.GL import *
from game.platforms import draw_platform
from game.enemies import draw_enemy
import pygame

class Renderer:
    def render(self, state):
        for plat in state.level.platforms:
            draw_platform(plat)
        for enemy in state.enemies.enemies:
            draw_enemy(enemy)

    def render_hud(self, state):
        caption = f"Score: {state.score} | Lives: {state.lives}"
        pygame.display.set_caption(caption)
