"""Sound effects synthesised at start-up, so the game ships no audio files."""
import numpy as np
import pygame

RATE = 44100


def _tone(f0, f1, dur, shape="square", vol=0.3, noise=0.0):
    t = np.linspace(0, 1, int(RATE * dur), False)
    phase = np.cumsum(f0 + (f1 - f0) * t) / RATE
    if shape == "square":
        wave = np.sign(np.sin(phase * 2 * np.pi)) * 0.6
    elif shape == "tri":
        wave = 2 * np.abs(2 * (phase % 1) - 1) - 1
    else:
        wave = np.sin(phase * 2 * np.pi)
    if noise:
        wave = wave * (1 - noise) + np.random.default_rng(1).uniform(-1, 1, len(t)) * noise
    return wave * np.minimum(1, t * 60) * (1 - t) ** 1.6 * vol


def _seq(*parts):
    return np.concatenate(parts)


RECIPES = {
    "jump": lambda: _tone(260, 520, .14, "tri", .35),
    "double_jump": lambda: _tone(420, 880, .16, "tri", .35),
    "land": lambda: _tone(120, 60, .09, "sine", .35, .3),
    "coin": lambda: _seq(_tone(988, 988, .05, "square", .16), _tone(1319, 1319, .16, "square", .16)),
    "swing": lambda: _tone(500, 160, .13, "sine", .25, .75),
    "hit": lambda: _tone(300, 90, .14, "square", .28, .4),
    "kill": lambda: _tone(520, 60, .28, "square", .26, .35),
    "hurt": lambda: _tone(240, 70, .3, "square", .35, .25),
    "death": lambda: _seq(*(_tone(f, f * .9, .16, "tri", .4) for f in (440, 370, 311, 220))),
    "shoot": lambda: _tone(880, 220, .18, "square", .16),
    "deflect": lambda: _tone(700, 1500, .16, "tri", .4),
    "bounce": lambda: _tone(180, 900, .25, "sine", .45),
    "crumble": lambda: _tone(90, 50, .35, "square", .2, .7),
    "checkpoint": lambda: _seq(*(_tone(f, f, .09, "tri", .35) for f in (523, 659, 784))),
    "switch": lambda: _seq(_tone(330, 330, .07, "square", .2), _tone(660, 660, .2, "tri", .35)),
    "chest": lambda: _seq(*(_tone(f, f, .07, "square", .17) for f in (523, 659, 784, 1047))),
    "extra_life": lambda: _seq(*(_tone(f, f, .08, "square", .17) for f in (659, 784, 1319, 1047, 1175, 1568))),
    "win": lambda: _seq(*(_tone(f, f, .13, "tri", .4) for f in (523, 659, 784, 1047, 784, 1047))),
    "slam": lambda: _tone(110, 35, .25, "square", .3, .5),
    "click": lambda: _tone(600, 600, .04, "tri", .25),
}


class Audio:
    def __init__(self):
        self.sounds = {}
        self.volume = 0.6
        try:
            pygame.mixer.init(RATE, -16, 2, 512)
        except pygame.error:
            return      # no sound device: play silently
        for name, make in RECIPES.items():
            mono = (np.clip(make(), -1, 1) * 32767).astype("i2")
            self.sounds[name] = pygame.sndarray.make_sound(np.column_stack((mono, mono)).copy(order="C"))
        self.set_volume(self.volume)

    def set_volume(self, v):
        self.volume = v
        for s in self.sounds.values():
            s.set_volume(v)

    def play(self, name):
        if name in self.sounds and self.volume > 0:
            self.sounds[name].play()
