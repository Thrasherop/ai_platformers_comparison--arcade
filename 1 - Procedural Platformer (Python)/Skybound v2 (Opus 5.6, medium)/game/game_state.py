"""The run in progress: rules, scoring, lives and the fixed-step simulation.

Nothing here touches the window or OpenGL, so the tests can play it headless.
"""
import json
import math
import random
from enum import Enum, auto
from pathlib import Path

from pygame import Vector3

from game.effects import Effects
from game.level_generator import generate
from game.player import ATTACK_COOLDOWN, MAX_HEARTS, Player

STEP = 1 / 120
START_LIVES = 3
EXTRA_LIFE_EVERY = 5000
SAVE_FILE = Path(__file__).resolve().parent.parent / "save.json"


class Mode(Enum):
    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    DEAD = auto()
    LEVEL_COMPLETE = auto()
    GAME_OVER = auto()


class SaveData:
    """High score, furthest level and settings, kept between sessions."""
    DEFAULTS = {"high_score": 0, "best_level": 1, "sensitivity": 1.0, "volume": 0.6, "fov": 90,
                "invert_y": False, "fullscreen": False}

    def __init__(self, path=SAVE_FILE):
        self.path = path
        self.values = dict(self.DEFAULTS)
        try:
            stored = json.loads(path.read_text(encoding="utf-8"))
            for key, default in self.DEFAULTS.items():
                value = stored.get(key, default)
                if isinstance(value, bool) == isinstance(default, bool) and isinstance(value, (int, float)):
                    self.values[key] = value
        except (OSError, ValueError, AttributeError, TypeError):
            pass        # first start, or an unreadable file: use the defaults

    def __getitem__(self, key):
        return self.values[key]

    def __setitem__(self, key, value):
        self.values[key] = value

    def store(self):
        try:
            self.path.write_text(json.dumps(self.values, indent=2), encoding="utf-8")
        except OSError:
            pass


class GameState:
    def __init__(self, save=None):
        self.save = save
        self.mode = Mode.MENU
        self.sounds = []            # names queued for the audio system
        self.seed = 0
        self._accumulator = 0.0
        self._jump_queued = False
        self.new_run(1, seed=random.randrange(1_000_000))
        self.mode = Mode.MENU

    # -- run and level flow -------------------------------------------------------
    def new_run(self, level=1, seed=None):
        self.seed = random.randrange(1_000_000) if seed is None else seed
        self.lives = START_LIVES
        self.score = self.level_start_score = 0
        self.next_extra_life = EXTRA_LIFE_EVERY
        self.new_best = False
        self.load_level(level)

    def load_level(self, number):
        self.level = generate(number, self.seed)
        self.level_number = number
        self.player = Player(self.level.spawn)
        self.fx = Effects()
        self.respawn_at = Vector3(self.level.spawn)
        self.respawn_yaw = self.level.spawn_yaw
        self.turn_camera = self.level.spawn_yaw      # the main loop applies and clears this
        self.best_height = 0.0      # highest point stood on, above the start
        self.level_start_score = self.score
        self.coins = self.kills = self.falls = 0
        self.total_coins = sum(type(i).__name__ == "Coin" for i in self.level.items)
        self.time = 0.0
        self.damage_flash = 0.0
        self.shake = 0.0
        self.mode_time = 0.0
        self.message, self.message_time = "", 0.0
        self.bonuses = []
        self.hits_taken = 0
        self.mode = Mode.PLAYING
        self._accumulator = 0.0
        self._jump_queued = False

    def restart_level(self):
        """Same level again from its start, with the score it was entered with."""
        self.score = self.level_start_score
        self.load_level(self.level_number)

    def abandon_attempt(self):
        """Restart from the pause menu. Costs a life, like dying does."""
        self.lose_life()
        if self.mode is Mode.DEAD:
            self.restart_level()

    def back_to_checkpoint(self):
        """From the pause menu: skip the climb after landing far below. Costs a heart, like a fall."""
        self.mode = Mode.PLAYING
        self.fall()

    def next_level(self):
        self.load_level(self.level_number + 1)

    def lose_life(self):
        self.lives -= 1
        self.mode = Mode.DEAD if self.lives > 0 else Mode.GAME_OVER
        self.mode_time = 0.0
        self.sfx("death")
        if self.mode is Mode.GAME_OVER:
            self.record()

    def complete_level(self):
        if self.mode is not Mode.PLAYING:
            return
        self.mode = Mode.LEVEL_COMPLETE
        self.mode_time = 0.0
        self.sfx("win")
        self.bonuses = [("Level clear", 500),
                        ("Time bonus", max(0, int(self.level.par_time - self.time)) * 10),
                        ("All coins", 300 if self.total_coins and self.coins == self.total_coins else 0),
                        ("Untouched", 500 if self.hits_taken == 0 else 0)]
        self.add_score(sum(points for _, points in self.bonuses))
        self.record(self.level_number + 1)

    def record(self, level=None):
        if self.save is None:
            return
        if self.score > self.save["high_score"]:
            self.save["high_score"] = self.score
            self.new_best = True
        self.save["best_level"] = max(self.save["best_level"], level or self.level_number)
        self.save.store()

    # -- called by things in the level ----------------------------------------------
    def sfx(self, name):
        if name not in self.sounds:
            self.sounds.append(name)

    def toast(self, text, seconds=2.0):
        self.message, self.message_time = text, seconds

    def add_score(self, points):
        self.score += points
        while self.score >= self.next_extra_life:
            self.next_extra_life += EXTRA_LIFE_EVERY
            self.lives += 1
            self.sfx("extra_life")
            self.toast("Extra life!")

    def hurt_player(self, amount, source=None):
        p = self.player
        if p.god or p.invulnerable > 0 or self.mode is not Mode.PLAYING:
            return
        p.hearts -= amount
        p.invulnerable = 1.3
        self.hits_taken += 1
        self.damage_flash = self.shake = 1.0
        self.sfx("hurt")
        if p.hearts <= 0:
            self.lose_life()
        elif source is not None:
            p.knock(source)

    def reach_checkpoint(self, platform):
        if platform.top > self.respawn_at.y:       # never move the respawn point down
            self.respawn_at = platform.local(0, 0)
            # Face a way up after a respawn.
            d = self.level.next_hop[platform].rest - platform.pos
            self.respawn_yaw = math.atan2(d.x, -d.z)
        self.player.hearts = min(MAX_HEARTS, self.player.hearts + 1)
        self.sfx("checkpoint")
        self.toast("Checkpoint")

    # -- simulation -----------------------------------------------------------------
    def update(self, dt, move=(0, 0), yaw=0.0, jump=False):
        """Advance by a frame of any length, in fixed steps."""
        self.mode_time += dt
        self.message_time = max(0.0, self.message_time - dt)
        self.damage_flash = max(0.0, self.damage_flash - dt * 2)
        self.shake = max(0.0, self.shake - dt * 3)
        if self.mode in (Mode.DEAD, Mode.GAME_OVER, Mode.LEVEL_COMPLETE):
            self.fx.update(dt)
        if self.mode is not Mode.PLAYING:
            return
        self._jump_queued |= jump
        self._accumulator += min(dt, 0.1)
        while self._accumulator >= STEP and self.mode is Mode.PLAYING:
            self._accumulator -= STEP
            self.step(move, yaw, self._jump_queued)
            self._jump_queued = False

    def step(self, move, yaw, jump):
        self.time += STEP
        level, player = self.level, self.player
        level.update(STEP, self)
        player.step(STEP, move, yaw, jump, self)
        level.update_actors(STEP, self)
        self.fx.update(STEP)
        if player.ground is not None:
            self.best_height = max(self.best_height, player.pos.y - level.platforms[0].top)
        if self.mode is Mode.PLAYING and player.vel.y < -10 and level.nothing_below(player.pos):
            self.fall()

    def fall(self):
        """Falling costs a heart and returns the player to the last checkpoint."""
        p = self.player
        self.falls += 1
        p.invulnerable = 0
        p.place(self.respawn_at)
        self.turn_camera = self.respawn_yaw
        god, p.god = p.god, False
        self.hurt_player(1)
        p.god = god
        p.invulnerable = 1.5

    @property
    def alpha(self):
        """How far the current frame lies between the last two steps."""
        return min(1.0, self._accumulator / STEP)

    # -- clicking ---------------------------------------------------------------------
    def target(self, look):
        """What a click would affect: "enemy", "use" or None. Drives the crosshair."""
        p = self.player
        if any(p.in_reach(o_pos, .5, look) for _, o_pos in self.level.interactables()):
            return "use"
        if any(p.in_reach(e.pos, e.radius, look) for e in self.level.enemies):
            return "enemy"
        return None

    def attack(self, look):
        p = self.player
        if self.mode is not Mode.PLAYING or p.attack_timer > 0:
            return
        p.attack_timer = ATTACK_COOLDOWN
        self.sfx("swing")
        for shot in self.level.projectiles:
            if not shot.friendly and p.in_reach(shot.pos, 1.0, look):
                shot.deflect(look, self)
        for e in self.level.enemies:
            if p.in_reach(e.pos, e.radius, look):
                e.damage(1, self, push=look)
        self.level.enemies = [e for e in self.level.enemies if e.alive]
        for thing, pos in list(self.level.interactables()):
            if p.in_reach(pos, .5, look):
                thing.interact(self)
