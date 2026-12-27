import sys
import pygame as pg
from engine.input_handler import capture, handle
from engine.renderer import Renderer, ASSETS
from game.game_state import Game

STEP = 1/120


def main():
    smoke = "--smoke" in sys.argv
    pg.display.init()
    pg.font.init()
    pg.display.set_caption("SKYBOUND   /   Free Run")
    pg.display.set_icon(pg.image.load(str(ASSETS/"textures"/"icon.xpm")))
    info = pg.display.Info()
    unit = min(80, int(info.current_w*.92/16), int(info.current_h*.86/9))
    size = (16*unit,9*unit)
    pg.display.set_mode(size,pg.DOUBLEBUF | pg.OPENGL | (pg.HIDDEN if smoke else 0))
    renderer = Renderer(size)
    game = Game()
    if smoke:
        from OpenGL.GL import glFinish, glReadPixels, GL_RGB, GL_UNSIGNED_BYTE
        for mode in ("title","play","pause","dead","over","play","play"):
            if mode=="play" and game.mode=="over":
                game.level = 14
                game.load()
                game.checkpoint = max(i for i,p in enumerate(game.pads) if p.kind=="checkpoint")
                game.respawn()
            elif mode=="play" and game.level==14:
                from game.player import Player
                game.player = Player(game.pads[-1])
                game.anchor = len(game.pads)-1
            game.mode = mode
            renderer.draw(game)
            glFinish()
            pixels = glReadPixels(0,0,*size,GL_RGB,GL_UNSIGNED_BYTE)
            assert len(set(pixels)) > 16
            pg.display.flip()
        print("OpenGL smoke passed",size,"shader",renderer.program)
        return
    clock = pg.time.Clock()
    elapsed = 0
    while handle(game):
        elapsed += min(.1, clock.tick(120)/1000)
        keys = pg.key.get_pressed()
        while elapsed >= STEP:
            if game.mode=="play":
                if pg.mouse.get_pressed()[0] and not game.at_exit():
                    game.attack()
                game.step(STEP,keys[pg.K_w]-keys[pg.K_s],keys[pg.K_d]-keys[pg.K_a])
                if game.mode!="play":
                    capture(False)
            elapsed -= STEP
        renderer.draw(game)
        pg.display.flip()


if __name__=="__main__":
    try:
        main()
    finally:
        pg.quit()
