import random
from .platforms import Pad
from .enemies import Bot

# Sky, horizon, rock, surface, trim, sun
BIOMES = [
    ("TIDELIGHT", "152952", "84ddd9", "19334c", "39627a", "60ffda", "fff2bd"),
    ("CINDER", "471b51", "ff9667", "39213c", "774056", "ffbf56", "fff393"),
    ("ORCHID", "251650", "d79dff", "241e46", "544585", "91ceff", "ffd3fa"),
]


def generate(seed, level):
    rng = random.Random(seed + 7919*level)
    pads = [Pad(0,0,0,7,7,"start",gem=False)]
    bots = []
    n = 9 + min(level, 18)
    difficulty = min(1, (level-1)/12)
    for i in range(1, n+1):
        previous = pads[-1]
        kind = "safe"
        if i == n:
            kind = "exit"
        elif i == n//2:
            kind = "checkpoint"
        elif i > 1:
            if i == 3 or i == 7 or rng.random() < .24+.38*difficulty:
                kind = rng.choice(["bot","fragile","spikes","bot"])
            if level == 1:
                kind = {2:"patrol",3:"spikes",4:"fragile",6:"turret",8:"hunter"}.get(i,"safe")
        size = 6 if kind in ("checkpoint","exit") else rng.uniform(4.7,5.6)-difficulty
        gap = rng.uniform(2.2, 3.8) + 2.3*difficulty
        if i == 1 and level == 1:
            gap = 1.8
        x = previous.x + rng.uniform(-2,2)*(1+difficulty*.45)
        y = previous.y + rng.choice([-.65,0,.45,.8])
        z = previous.z - (previous.depth+size)/2-gap
        p = Pad(x,y,z,size,size,kind,gem=kind in ("safe","fragile"))
        if kind in ("bot","hunter","patrol","turret"):
            bots.append(Bot(p, rng.choice(["hunter","patrol","turret"]) if kind=="bot" else kind))
            p.kind = "safe"
        pads.append(p)
    return pads, bots
