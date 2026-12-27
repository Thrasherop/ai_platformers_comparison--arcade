"""Compatibility OpenGL. All meshes and colors are generated locally."""
import math
from pathlib import Path
import pygame as pg
from OpenGL.GL import *
from ui.hud import overlay

GOLD = (1,.84,.23)
RED = (1,.17,.24)
WHITE = (.94,1,1)
DARK = (.05,.09,.17)
GREEN = (.31,1,.53)
ORANGE = (1,.47,.12)
ASSETS = Path(__file__).resolve().parents[1] / "assets"


def world_program():
    if not glCreateShader:
        return 0
    from OpenGL.GL.shaders import compileProgram, compileShader
    source = ASSETS / "shaders"
    try:
        return compileProgram(
            compileShader((source/"world.vert").read_text(), GL_VERTEX_SHADER),
            compileShader((source/"world.frag").read_text(), GL_FRAGMENT_SHADER))
    except RuntimeError as error:
        print("Using fixed-function shading:", error)
        return 0


def color(code):
    return tuple(v/255 for v in bytes.fromhex(code))


def box(x,y,z,w,h,d,c):
    glPushMatrix()
    glTranslatef(x,y,z)
    glScalef(w,h,d)
    glColor3f(*c)
    glCallList(1)
    glPopMatrix()


def diamond(x,y,z,r,h,c,spin=0):
    glNormal3f(0,1,0)
    glPushMatrix()
    glTranslatef(x,y,z)
    glRotatef(spin,0,1,0)
    glBegin(GL_TRIANGLES)
    corners = [(r,0),(0,r),(-r,0),(0,-r),(r,0)]
    for i, ((a,b),(u,v)) in enumerate(zip(corners,corners[1:])):
        for sign in (1,-1):
            shade = (.75 if i%2 else 1)*(.7 if sign<0 else 1)
            glColor3f(*(k*shade for k in c))
            glVertex3f(0,h*sign,0)
            glVertex3f(a,0,b)
            glVertex3f(u,0,v)
    glEnd()
    glPopMatrix()


def screen():
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_FOG)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0,1,1,0,-1,1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


class Renderer:
    def __init__(self, size):
        self.size = size
        glViewport(0,0,*size)
        self.program = world_program()
        glNewList(1, GL_COMPILE)
        glBegin(GL_QUADS)
        for axis in range(3):
            for sign in (-.5,.5):
                normal = [0,0,0]
                normal[axis] = sign*2
                glNormal3f(*normal)
                for a,b in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)):
                    v = [sign,a,b]
                    glVertex3f(*(v[-axis:]+v[:-axis]))
        glEnd()
        glEndList()
        self.tex = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D,self.tex)
        for param in (GL_TEXTURE_MIN_FILTER,GL_TEXTURE_MAG_FILTER):
            glTexParameteri(GL_TEXTURE_2D,param,GL_LINEAR)
        self.canvas = pg.Surface((1024,576),pg.SRCALPHA)
        glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,1024,576,0,GL_RGBA,GL_UNSIGNED_BYTE,None)
        glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
        glFogi(GL_FOG_MODE,GL_LINEAR)
        glFogf(GL_FOG_START,12)
        glFogf(GL_FOG_END,64)

    def draw(self,g):
        sky,horizon,rock,top,trim,sun = map(color,g.biome[1:])
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        screen()
        mid = max(.03,min(.97,.5+.65*math.tan(g.camera.pitch)))
        glBegin(GL_QUAD_STRIP)
        for y,c in ((0,sky),(mid,horizon),(1,rock)):
            glColor3f(*c)
            glVertex2f(0,y)
            glVertex2f(1,y)
        glEnd()
        glEnable(GL_DEPTH_TEST)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        glFrustum(-.088,.088,-.0495,.0495,.07,160)
        glMatrixMode(GL_MODELVIEW)
        glRotatef(-math.degrees(g.camera.pitch),1,0,0)
        glRotatef(math.degrees(g.camera.yaw),0,1,0)
        glColor3f(*sun)
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(34,19,-95)
        for i in range(65):
            glVertex3f(34+10*math.cos(i*math.pi/32),19+10*math.sin(i*math.pi/32),-95)
        glEnd()
        p = g.player
        glTranslatef(-p.x,-p.y-1.5,-p.z)
        glEnable(GL_FOG)
        glFogfv(GL_FOG_COLOR,(*horizon,1))
        if self.program:
            glUseProgram(self.program)
        for k in range(24):
            radius = 32+(k*17)%15
            x = radius*math.cos(k*math.pi/12)
            z = radius*math.sin(k*math.pi/12)
            y = (k*37)%43-10
            box(x,y-30,z,5,60,5,rock)
            if g.biome[0]=="ORCHID":
                diamond(x,y+2,z,2,4,trim)
            elif g.biome[0]=="CINDER":
                box(x,y-1,z,5.1,.45,5.1,trim)
            else:
                box(x,y,z,5.2,.5,5.2,top)
        for i,pad in enumerate(g.pads):
            if not pad.solid or abs(pad.y-p.y)>26 and pad.kind!="exit":
                continue
            x,y,z,w,d = pad.x,pad.y,pad.z,pad.width,pad.depth
            edge = {"fragile":ORANGE,"spikes":RED,"checkpoint":GREEN,"exit":GOLD}.get(pad.kind,trim)
            if pad.timer>=0 and int(pad.timer*9)%2:
                edge = WHITE
            box(x,y-.38,z,w,.36,d,rock)
            box(x,y-.15,z,w+.02,.16,d+.02,edge)
            box(x,y-.05,z,w,.1,d,top)
            for s in (-1,1):
                box(x+s*(w/2-.12),y+.01,z,.12,.02,d,edge)
                box(x+s*.65,y+.02,z+d/2-.16,1,.03,.12,edge)
            for j in pad.routes:
                nxt = g.pads[j]
                if not nxt.solid:
                    continue
                angle = math.atan2(x-nxt.x,z-nxt.z)
                glPushMatrix()
                glTranslatef(x,y+.055,z)
                glRotatef(math.degrees(angle),0,1,0)
                glTranslatef(0,0,-w/2+.51)
                glColor3f(*(GOLD if nxt.kind=="exit" else WHITE))
                glNormal3f(0,1,0)
                glBegin(GL_TRIANGLES)
                for a,b in ((0,-.43),(-.55,.34),(0,.16),(0,.16),(.55,.34),(0,-.43)):
                    glVertex3f(a,0,b)
                glEnd()
                glPopMatrix()
            if pad.gem:
                diamond(x,y+.93+.11*math.sin(g.time*3),z,.33,.52,GOLD,g.time*96)
            if pad.kind=="spikes":
                box(x,y+.02,z,1.66,.04,2.3,RED)
                for a in (-.5,0,.5):
                    for b in (-.8,0,.8):
                        diamond(x+a,y+.06,z+b,.32,.75,WHITE,45)
            if pad.kind in ("checkpoint","exit"):
                for s in (-1,1):
                    box(x+1.55*s,y+1.6,z,.21,3.2,.25,edge)
                box(x,y+3.2,z,3.3,.22,.25,edge)
                if pad.kind=="exit":
                    diamond(x,y+1.55,z,.78,1.25,GOLD,g.time*70)
                    box(x,y+7,z,.18,8,.18,GOLD)
                    diamond(x,y+11,z,.85,1.5,GOLD,g.time*45)
        # Landing marker
        for pad in g.pads:
            if pad.solid and p.y>=pad.y and pad.contains(p.x,p.z):
                box(p.x,pad.y+.045,p.z,.46,.018,.46,DARK)
        for b in g.bots:
            c = {"hunter":RED,"patrol":(1,.25,.67),"turret":ORANGE}[b.kind]
            glPushMatrix()
            glTranslatef(b.x,b.y,b.z)
            glRotatef(math.degrees(math.atan2(p.x-b.x,p.z-b.z)),0,1,0)
            box(0,0,0,1,.88,.84,c)
            box(0,.04,.43,.83,.35,.04,DARK)
            box(0,.04,.46,.23*b.hp,.13,.04,WHITE)
            if b.kind=="turret":
                box(0,-.6,0,.67,.5,.67,DARK)
                box(0,-.26,.54,.33,.22,.43,DARK)
            else:
                for s in (-1,1):
                    box(s*.56,.26,0,.12,.68 if b.kind=="hunter" else .18,.28,c)
            glPopMatrix()
        for x,y,z,*_ in g.bolts:
            diamond(x,y,z,.24,.24,RED,g.time*150)
        if self.program:
            glUseProgram(0)
        screen()
        overlay(self.canvas,g)
        glEnable(GL_BLEND)
        glEnable(GL_TEXTURE_2D)
        glTexSubImage2D(GL_TEXTURE_2D,0,0,0,1024,576,GL_RGBA,GL_UNSIGNED_BYTE,
                        pg.image.tobytes(self.canvas,"RGBA"))
        glColor3f(1,1,1)
        glBegin(GL_QUADS)
        for a,b in ((0,0),(1,0),(1,1),(0,1)):
            glTexCoord2f(a,b)
            glVertex2f(a,b)
        glEnd()
        glDisable(GL_TEXTURE_2D)
        glDisable(GL_BLEND)
