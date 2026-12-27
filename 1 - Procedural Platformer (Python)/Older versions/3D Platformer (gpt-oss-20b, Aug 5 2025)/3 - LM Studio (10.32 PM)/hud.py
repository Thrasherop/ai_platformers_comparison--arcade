# hud.py
import pygame
from OpenGL.GL import *
import numpy as np
from renderer import Renderer


class HUD:
    """
    Simple heads‑up display that shows lives, score and a paused overlay.
    Text is rendered with Pygame surfaces converted to OpenGL textures.
    """

    def __init__(self, renderer):
        self.renderer = renderer

        pygame.font.init()
        self.font = pygame.font.SysFont("Arial", 24)

        # Store textures as {name: (tex_id, width, height)}
        self.textures   = {}
        self.window_size = (renderer.width, renderer.height)

        # Initial draw
        self.update_textures(lives=3, score=0)

    def set_window_size(self, width, height):
        self.window_size = (width, height)

    def create_texture_from_text(self, text):
        surface      = self.font.render(text, True, (255, 255, 255))
        texture_data = pygame.image.tostring(surface, "RGBA", True)
        width, height = surface.get_size()

        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glTexImage2D(
            GL_TEXTURE_2D,
            0,
            GL_RGBA,
            width,
            height,
            0,
            GL_RGBA,
            GL_UNSIGNED_BYTE,
            texture_data,
        )
        glGenerateMipmap(GL_TEXTURE_2D)

        # Linear filtering
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

        return tex_id, width, height

    def update_textures(self, lives=None, score=None, paused=False):
        # Lives
        if lives is not None:
            tex_id, w_l, h_l = self.create_texture_from_text(f"Lives: {lives}")
            if "lives" in self.textures:
                glDeleteTextures([self.textures["lives"][0]])
            self.textures["lives"] = (tex_id, w_l, h_l)

        # Score
        if score is not None:
            tex_id, w_s, h_s = self.create_texture_from_text(f"Score: {score}")
            if "score" in self.textures:
                glDeleteTextures([self.textures["score"][0]])
            self.textures["score"] = (tex_id, w_s, h_s)

        # Paused overlay
        if paused:
            tex_id, w_p, h_p = self.create_texture_from_text("PAUSED")
            if "paused" in self.textures:
                glDeleteTextures([self.textures["paused"][0]])
            self.textures["paused"] = (tex_id, w_p, h_p)
        else:
            # Remove paused texture if it existed
            if "paused" in self.textures:
                glDeleteTextures([self.textures["paused"][0]])
                del self.textures["paused"]

    def render(self):
        """Render the HUD overlay."""
        w, h = self.window_size

        ortho = Renderer.orthographic(0, w, 0, h, -1, 1)
        self.renderer.set_view_projection(np.identity(4), ortho)

        # Disable depth test so UI renders on top
        glDisable(GL_DEPTH_TEST)

        # Lives (top‑left)
        if "lives" in self.textures:
            tex_id, w_l, h_l = self.textures["lives"]
            x = 10
            y = h - 10 - h_l
            self.renderer.draw_textured_quad(tex_id, x, y, w_l, h_l)

        # Score (below lives)
        if "score" in self.textures:
            tex_id, w_s, h_s = self.textures["score"]
            lives_offset = (
                self.textures.get("lives", (None, None, 0))[2]
            )
            x = 10
            y = h - 20 - h_s - lives_offset
            self.renderer.draw_textured_quad(tex_id, x, y, w_s, h_s)

        # Paused overlay (center)
        if "paused" in self.textures:
            tex_id, w_p, h_p = self.textures["paused"]
            x = w / 2 - w_p / 2
            y = h / 2 - h_p / 2
            self.renderer.draw_textured_quad(tex_id, x, y, w_p, h_p)

        # Re‑enable depth test for the rest of the frame
        glEnable(GL_DEPTH_TEST)

    def cleanup(self):
        """Delete all textures on exit."""
        for tex in self.textures.values():
            glDeleteTextures([tex[0]])
