import glfw
from OpenGL.GL import *
from OpenGL.GLU import *
import glm

class Renderer:
    def __init__(self, width, height):
        # initialize OpenGL state
        self.width = width
        self.height = height
        glEnable(GL_DEPTH_TEST)
        glClearColor(0.5, 0.7, 1.0, 1.0)
        self.fov = 60.0

    def render(self, game_state):
        glViewport(0, 0, self.width, self.height)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(self.fov, self.width/self.height, 0.1, 100)

        view = game_state.camera.get_view_matrix()
        glMatrixMode(GL_MODELVIEW)
        glLoadMatrixf(glm.value_ptr(view))

        # draw all platforms
        for plat in game_state.level:
            pos, size = plat['pos'], plat['size']
            glPushMatrix()
            glTranslatef(pos.x, pos.y, pos.z)
            glScalef(size.x, size.y, size.z)
            self._draw_cube()
            glPopMatrix()

    def _draw_cube(self):
        glBegin(GL_QUADS)
        glColor3f(0.7, 0.7, 0.7)
        # front
        glVertex3f(-0.5, -0.5,  0.5)
        glVertex3f( 0.5, -0.5,  0.5)
        glVertex3f( 0.5,  0.5,  0.5)
        glVertex3f(-0.5,  0.5,  0.5)
        # back
        glVertex3f(-0.5, -0.5, -0.5)
        glVertex3f(-0.5,  0.5, -0.5)
        glVertex3f( 0.5,  0.5, -0.5)
        glVertex3f( 0.5, -0.5, -0.5)
        # left
        glVertex3f(-0.5, -0.5, -0.5)
        glVertex3f(-0.5, -0.5,  0.5)
        glVertex3f(-0.5,  0.5,  0.5)
        glVertex3f(-0.5,  0.5, -0.5)
        # right
        glVertex3f( 0.5, -0.5, -0.5)
        glVertex3f( 0.5,  0.5, -0.5)
        glVertex3f( 0.5,  0.5,  0.5)
        glVertex3f( 0.5, -0.5,  0.5)
        # top
        glVertex3f(-0.5,  0.5, -0.5)
        glVertex3f(-0.5,  0.5,  0.5)
        glVertex3f( 0.5,  0.5,  0.5)
        glVertex3f( 0.5,  0.5, -0.5)
        # bottom
        glVertex3f(-0.5, -0.5, -0.5)
        glVertex3f( 0.5, -0.5, -0.5)
        glVertex3f( 0.5, -0.5,  0.5)
        glVertex3f(-0.5, -0.5,  0.5)
        glEnd()