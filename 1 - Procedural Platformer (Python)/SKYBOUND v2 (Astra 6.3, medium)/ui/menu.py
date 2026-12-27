import pygame as pg
from functools import lru_cache

INK = "#0a1729"
MINT = "#68ffdb"
WHITE = "#effaff"
MUTED = "#a0c2d7"
GOLD = "#ffda61"


@lru_cache(None)
def font(size):
    return pg.font.Font(None,size)


def label(s,text,x,y,size=24,color=WHITE,center=False):
    img = font(size).render(text,True,color)
    s.blit(img,(x-img.get_width()//2 if center else x,y))


def menu(s,g):
    s.fill((5,14,34,105))
    title,action = {
        "title":("SKYBOUND","ENTER    /    START RUN"),
        "pause":("PAUSED","ESC    /    RESUME"),
        "dead":("SIGNAL LOST","R    /    RETRY FROM CHECKPOINT" if g.checkpoint else "R    /    RETRY STAGE"),
        "over":("RUN OVER","R    /    NEW RUN")
    }[g.mode]
    pg.draw.rect(s,INK,(64,72,456,432),border_radius=14)
    pg.draw.rect(s,MINT,(98,109,30,5))
    label(s,"01    /    FREE RUN" if g.mode=="title" else f"STAGE {g.level:02}    /    {g.score} PTS    /    {g.lives} LIVES",142,104,21,MINT)
    label(s,title,96,144,65)
    for i,(key,desc) in enumerate([("WASD","Move   /   Mouse to look"),("SPACE","Jump twice to cross gaps"),("CLICK","Shoot bots   /   Activate exit"),("ESC","Pause   /   Q in menu to quit")]):
        label(s,key,99,229+i*34,22,GOLD)
        label(s,desc,197,229+i*34,22)
    pg.draw.rect(s,MINT,(98,394,386,56),border_radius=7)
    label(s,action,291,414,23,INK,True)
    label(s,"CHOOSE A ROUTE   /   CLIMB TO THE GOLD GATE",291,468,17,MUTED,True)
