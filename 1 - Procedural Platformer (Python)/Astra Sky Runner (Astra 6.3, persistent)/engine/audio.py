"""Short synthesized sound effects. Audio is optional on machines without a mixer."""

from array import array
from math import exp, pi, sin
from random import Random

import pygame

# duration, start/end frequency, noise amount, gain, decay
EFFECTS = {
    "jump": (0.17, 185, 590, 0.06, 0.32, 2.3),
    "double": (0.22, 315, 1040, 0.05, 0.32, 2.2),
    "land": (0.12, 118, 43, 0.31, 0.43, 4.6),
    "shard": (0.27, 1100, 1630, 0.0, 0.29, 3.3),
    "fire": (0.13, 783, 54, 0.15, 0.40, 3.8),
    "hit": (0.095, 1300, 345, 0.46, 0.34, 4.0),
    "destroy": (0.34, 212, 27, 0.52, 0.62, 4.8),
    "damage": (0.25, 226, 62, 0.32, 0.48, 2.8),
    "bolt": (0.22, 460, 140, 0.12, 0.30, 2.5),
    "choice": (0.11, 580, 790, 0.02, 0.20, 3.6),
    "clear": (0.58, 373, 1313, 0.04, 0.34, 2.1),
    "dead": (0.59, 315, 36, 0.11, 0.47, 2.8),
}


class SoundEffects:
    def __init__(self):
        self.sounds = {}
        try:
            rate = 22050
            pygame.mixer.init(rate, -16, 1, 512, allowedchanges=0)
            pygame.mixer.set_num_channels(16)
            rng = Random(30)
            for name, (duration, f0, f1, noise, gain, fall) in EFFECTS.items():
                count = int(rate * duration)
                data = array("h")
                phase = 0.0
                for i in range(count):
                    t = i / count
                    phase += 2 * pi * (f0 + (f1 - f0) * t) / rate
                    v = (sin(phase) * 0.75 + sin(2.03 * phase) * 0.24) * (1 - noise)
                    v += rng.uniform(-noise, noise)
                    v *= min(1.0, t * 48, (1 - t) * 12) * exp(-fall * t)
                    data.append(int(32767 * gain * v))
                self.sounds[name] = pygame.mixer.Sound(buffer=data)
        except pygame.error:
            self.sounds.clear()

    def volume(self, value):
        for sound in self.sounds.values():
            sound.set_volume(value / 100)

    def play(self, event):
        if event in self.sounds:
            self.sounds[event].play()
