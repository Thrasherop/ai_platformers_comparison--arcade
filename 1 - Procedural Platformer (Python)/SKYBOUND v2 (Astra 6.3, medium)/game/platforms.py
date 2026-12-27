from dataclasses import dataclass, field


@dataclass
class Pad:
    x: float
    y: float
    z: float
    width: float
    depth: float
    kind: str = "safe"
    timer: float = -1
    gem: bool = True
    routes: list[int] = field(default_factory=list)

    def contains(self, x, z, margin=0):
        return (abs(x-self.x) <= self.width/2 + margin and
                abs(z-self.z) <= self.depth/2 + margin)

    @property
    def solid(self):
        return self.kind != "fragile" or self.timer < 1.6

    def update(self, dt):
        if self.timer >= 0:
            self.timer += dt
            if self.timer > 4:
                self.timer = -1
