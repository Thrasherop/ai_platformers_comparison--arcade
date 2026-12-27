import pygame as pg
from .menu import INK, MINT, WHITE, GOLD, MUTED, label, menu


def overlay(s,g):
    if g.mode != "play":
        menu(s,g)
        return
    s.fill((0,0,0,0))
    if g.hp<3 and g.invulnerable>.85:
        s.fill((255,32,52,48))
    pg.draw.rect(s,INK,(22,20,234,69),border_radius=9)
    label(s,f"{g.level:02}   /   {g.biome[0]}",38,32,25,MINT)
    label(s,f"{g.lives} LIVES",166,34,19)
    for i in range(3):
        pg.draw.rect(s,"#ff616f" if i<g.hp else "#374561",(38+i*68,62,63,10),border_radius=3)
    pg.draw.rect(s,INK,(816,20,186,69),border_radius=9)
    label(s,f"{g.score:07}   PTS",909,31,27,GOLD,True)
    label(s,f"PAD   {g.furthest+1}  /  {len(g.pads)}",909,61,18,MUTED,True)
    for i in (-1,1):
        for axis in (0,1):
            dx,dy = i*axis,i*(1-axis)
            pg.draw.line(s,INK,(512+dx*4,288+dy*4),(512+dx*12,288+dy*12),4)
            pg.draw.line(s,GOLD if g.hit>0 else WHITE,(512+dx*5,288+dy*5),(512+dx*11,288+dy*11),2)
    for i in range(2):
        pg.draw.rect(s,INK,(470+i*44,528,40,12),border_radius=4)
        if i<g.player.jumps:
            pg.draw.rect(s,MINT,(473+i*44,531,34,6),border_radius=2)
    label(s,"JUMPS",512,545,16,WHITE,True)
    # Pulse pistol
    kick = max(0,int(g.cooldown*65))
    pg.draw.polygon(s,INK,[(695,576),(710,453+kick),(774,442+kick),(899,576)])
    pg.draw.polygon(s,"#45617e",[(710,453+kick),(774,442+kick),(857,521),(763,536)])
    pg.draw.polygon(s,MINT,[(736,459+kick),(751,456+kick),(804,510),(786,513)])
    if kick>9:
        pg.draw.circle(s,GOLD,(719,433),18)
    hint = g.note if g.duration>0 else ""
    p = g.player
    if g.at_exit():
        hint = "CLICK TO ENTER THE NEXT STAGE"
    elif p.ground and p.ground.kind=="fragile":
        hint = "UNSTABLE   /   JUMP NOW"
    elif p.ground is g.pads[0] and g.level==1 and not hint:
        hint = "RUN TO THE EDGE   /   JUMP AGAIN NEAR THE APEX"
    if hint:
        pg.draw.rect(s,INK,(289,104,446,38),border_radius=7)
        label(s,hint,512,115,21,GOLD,True)
