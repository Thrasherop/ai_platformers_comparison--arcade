import math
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
    sections = 2 + min(2, level//4)
    difficulty = min(1, (level-1)/12)
    previous = [0]
    height = 0
    for section in range(sections):
        # Staggered rings fan out, wrap around the tower, then return to its core.
        angle = rng.uniform(-math.pi, math.pi)
        direction = rng.choice((-1,1))
        base = len(pads)
        for count, radius, offset in ((3,7.25,0),(6,12.75,30),(6,12.75,0),
                                      (3,7.25,30),(1,0,0)):
            height += rng.uniform(2.15,2.38) + .38*difficulty
            current = []
            for i in range(count):
                if count == 1:
                    kind = "exit" if section == sections-1 else "checkpoint"
                    pad = Pad(0,height,0,6,6,kind,gem=False)
                else:
                    a = angle + direction*math.radians(offset+360*i/count+rng.uniform(-1.6,1.6))
                    r = radius+rng.uniform(-.32,.32)
                    size = rng.uniform(4.1,4.65)-.68*difficulty
                    pad = Pad(r*math.sin(a),height+rng.uniform(-.09,.09),-r*math.cos(a),size,size)
                current.append(len(pads))
                pads.append(pad)
            for source in previous:
                p = pads[source]
                # Even at the largest rise (2.94 m), a timed double jump covers
                # 7.5 m. Moving 1 m off center at each end leaves extra margin.
                p.routes = [j for j in current if math.hypot(p.x-pads[j].x,p.z-pads[j].z)<=8.8]
                assert p.routes
            previous = current

        # Keep a continuous clear climb. Turrets also need horizontal clearance
        # from it on nearby tiers so they cannot camp the protected landings.
        safe = [base-1]
        while safe[-1] != len(pads)-1:
            safe.append(rng.choice(pads[safe[-1]].routes))
        candidates = [i for i in range(base,len(pads)-1) if i not in safe]
        rng.shuffle(candidates)
        # The protected path spans at most 90 degrees. Its opposite outer
        # sector is outside the turret's ten-metre firing radius.
        outer = [j for j in candidates if base+3 <= j < base+15]
        def clearance(j):
            return min(math.hypot(pads[j].x-pads[k].x,pads[j].z-pads[k].z)
                       for k in safe[1:-1])
        turret = max(outer,key=clearance)
        candidates.remove(turret)
        candidates.append(turret)
        hazards = ["turret","spikes","fragile","hunter","patrol"]
        hazards += rng.choices(["spikes","fragile","hunter","patrol"],k=int(5*difficulty))
        for kind in hazards:
            index = candidates.pop()
            p = pads[index]
            p.gem = False
            if kind in ("spikes","fragile"):
                p.kind = kind
                p.gem = kind=="fragile"
            else:
                bots.append(Bot(p,kind))
    return pads, bots
