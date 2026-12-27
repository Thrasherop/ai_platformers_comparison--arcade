"""Visual themes, and which challenges each one favours."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Biome:
    name: str
    sky_top: tuple
    horizon: tuple
    sea_a: tuple
    sea_b: tuple
    sun_dir: tuple
    sun_color: tuple
    ambient: tuple
    fog: float
    top: str                 # texture on top of platforms
    side: str                # texture on their sides
    tint: tuple
    accent: tuple            # enemies' and portals' highlight colour
    decor: str
    stars: float = 0.0
    slippery: float = 0.0    # chance that a plain platform is icy
    beats: dict = field(default_factory=dict)     # extra weight for level pieces
    hazards: dict = field(default_factory=dict)   # extra weight for hazards


BIOMES = [
    Biome("Verdant Ruins", (.25, .52, .92), (.72, .86, .96), (.10, .38, .58), (.28, .62, .76),
          (.45, .75, -.4), (.85, .80, .65), (.52, .56, .62), .0085,
          "grass", "dirt", (1, 1, 1), (.95, .35, .25), "trees",
          beats={"arena": 2, "bounce": 1}, hazards={"spikes": 2}),
    Biome("Crystal Caverns", (.05, .03, .13), (.24, .14, .40), (.07, .04, .19), (.22, .10, .42),
          (.2, .9, .3), (.55, .45, .80), (.50, .44, .66), .0110,
          "crystal_rock", "crystal_rock", (1.1, 1.05, 1.1), (.75, .45, 1.0), "crystals", stars=.35,
          beats={"blink": 2, "gate": 1}, hazards={"laser": 2, "spikes": 1}),
    Biome("Ember Foundry", (.13, .04, .04), (.55, .20, .09), (.75, .16, .02), (1.0, .62, .12),
          (-.4, .6, -.5), (.95, .60, .38), (.52, .40, .38), .0100,
          "basalt", "stone", (1.05, .95, .92), (1.0, .55, .1), "pillars",
          beats={"crumble": 2, "corridor": 2}, hazards={"flame": 3, "crusher": 2}),
    Biome("Frozen Peaks", (.36, .58, .82), (.86, .93, .98), (.50, .68, .82), (.80, .90, .97),
          (.5, .6, .4), (.75, .75, .75), (.52, .58, .68), .0110,
          "snow", "ice", (.97, .98, 1), (.25, .55, .95), "pines", slippery=.45,
          beats={"stones": 2, "moving": 1}, hazards={"saw": 2, "spikes": 1}),
    Biome("Neon Void", (.01, .01, .05), (.12, .03, .22), (.02, .01, .07), (.32, .04, .42),
          (0, 1, .2), (.50, .48, .65), (.62, .58, .78), .0090,
          "neon", "neon", (1.1, 1.05, 1.15), (.2, 1.0, .9), "cubes", stars=1.0,
          beats={"blink": 2, "moving": 2}, hazards={"laser": 3, "crusher": 1}),
]

LEVELS_PER_BIOME = 2


def biome_for(level):
    return BIOMES[((level - 1) // LEVELS_PER_BIOME) % len(BIOMES)]
