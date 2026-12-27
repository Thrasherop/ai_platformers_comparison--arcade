import pygame as pg


def capture(active):
    pg.event.set_grab(active)
    pg.mouse.set_visible(not active)
    pg.mouse.get_rel()


def handle(g):
    for e in pg.event.get():
        before = g.mode
        if e.type == pg.QUIT:
            return False
        if e.type == pg.WINDOWFOCUSLOST and before == "play":
            g.mode = "pause"
        if e.type == pg.MOUSEMOTION and before == "play":
            g.camera.look(*e.rel)
        if e.type == pg.MOUSEBUTTONDOWN and e.button == 1 and before == "play":
            g.attack()
        if e.type == pg.KEYDOWN and not getattr(e,"repeat",False):
            if e.key == pg.K_ESCAPE:
                if before == "title":
                    return False
                if before in ("play","pause"):
                    g.mode = "pause" if before == "play" else "play"
            if before != "play" and e.key == pg.K_q:
                return False
            if e.key == pg.K_RETURN and before in ("title","pause"):
                g.mode = "play"
            if e.key == pg.K_SPACE and before == "play":
                g.player.jump()
            if e.key == pg.K_r and before == "dead":
                g.respawn()
            if e.key == pg.K_r and before == "over":
                g.__init__()
                g.mode = "play"
        if g.mode != before:
            capture(g.mode == "play")
    return True
