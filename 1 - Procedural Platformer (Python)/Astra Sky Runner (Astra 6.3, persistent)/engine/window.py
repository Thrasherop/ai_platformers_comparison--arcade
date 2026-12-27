"""SDL window and graphics context creation."""

import pygame


def create_window(size=(1280, 720), *, hidden=False):
    pygame.display.init()
    pygame.font.init()
    pygame.display.set_caption("ASTRA  |  Sky Runner")
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)
    pygame.display.gl_set_attribute(pygame.GL_DEPTH_SIZE, 24)
    flags = pygame.OPENGL | pygame.DOUBLEBUF | pygame.RESIZABLE
    if hidden:
        flags |= pygame.HIDDEN
    for samples in (4, 0):
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, int(samples > 0))
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, samples)
        try:
            pygame.display.set_mode(size, flags)
            window = pygame.Window.from_display_module()
            window.minimum_size = (720, 405)
            return window
        except pygame.error:
            if not samples:
                raise
