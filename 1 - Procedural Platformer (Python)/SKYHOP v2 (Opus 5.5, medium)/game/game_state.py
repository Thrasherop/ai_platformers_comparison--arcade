"""Game state management: app states, the running session (score, lives,
current level) and the per-tick world simulation."""
import json
import math
import os
import random
from enum import Enum, auto

from game.enemies import Projectile
from game.level_generator import generate_level
from game.platforms import aabb_overlap, point_in_aabb
from game.player import Player


class State(Enum):
    MENU = auto()
    CONTROLS = auto()
    PLAYING = auto()
    PAUSED = auto()
    DEAD = auto()
    LEVEL_COMPLETE = auto()
    GAME_OVER = auto()


class Intent:
    """What the player wants to do this tick (built from input by main.py)."""

    def __init__(self, wish=(0.0, 0.0), jump=False, fire=False, aim=(0.0, 0.0, 1.0)):
        self.wish = wish
        self.jump = jump
        self.fire = fire
        self.aim = aim


STARTING_LIVES = 3
HIGHSCORE_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "highscore.json")


def load_highscore():
    try:
        with open(HIGHSCORE_FILE) as f:
            return int(json.load(f).get("highscore", 0))
    except (OSError, ValueError):
        return 0


def save_highscore(score):
    try:
        with open(HIGHSCORE_FILE, "w") as f:
            json.dump({"highscore": int(score)}, f)
    except OSError:
        pass


class GameSession:
    def __init__(self, seed=None, start_level=1):
        self.base_seed = seed if seed is not None else random.randrange(1, 10 ** 6)
        self.level_num = start_level
        self.score = 0
        self.lives = STARTING_LIVES
        self.highscore = load_highscore()
        self.last_bonus = {}
        self.start_level()

    # ------------------------------------------------------------- lifecycle
    def level_seed(self):
        return self.base_seed * 1000 + self.level_num

    def start_level(self):
        self.level = generate_level(self.level_num, self.level_seed())
        self.player = Player(self.level.spawn)
        self.score_at_level_start = self.score
        self.checkpoint = None          # last checkpoint platform reached
        self.max_altitude = 0.0
        self.time = 0.0
        self.projectiles = []
        self.kills = 0
        self.coins_collected = 0
        self.dead = False
        self.complete = False
        self.damage_flash = 0.0
        self.death_cause = ""
        self.static_dirty = True   # renderer must rebuild the static mesh

    def respawn_point(self):
        """(feet position, yaw) for the latest checkpoint, or the level start."""
        cp = self.checkpoint
        if cp is None:
            return self.level.spawn, self.level.spawn_yaw
        return (cp.base[0], cp.top, cp.base[2]), cp.respawn_yaw

    def respawn(self):
        """After a death: back to the last checkpoint. Collected coins and
        defeated enemies stay that way."""
        pos, _ = self.respawn_point()
        self.player = Player(pos)
        self.projectiles = []
        self.dead = False
        self.damage_flash = 0.0
        for plat in self.level.platforms:
            if plat.kind == "crumble":
                plat.reset()

    def restart_level(self):
        self.score = self.score_at_level_start
        self.start_level()

    def next_level(self):
        self.level_num += 1
        self.start_level()

    def update_highscore(self):
        if self.score > self.highscore:
            self.highscore = self.score
            save_highscore(self.score)
            return True
        return False

    # ------------------------------------------------------------ simulation
    def spawn_projectile(self, proj):
        self.projectiles.append(proj)

    def solids(self):
        return [(p.aabb(), p) for p in self.level.platforms if p.solid]

    def altitude(self):
        return self.player.position[1]

    def progress(self):
        """Fraction of the climb to the exit (by highest altitude reached)."""
        return max(0.0, min(1.0, self.max_altitude / max(1.0, self.level.goal_height)))

    def goal_vector(self):
        """(horizontal distance, height difference, world heading) to the exit."""
        ex, ey, ez = self.level.exit_center
        px, py, pz = self.player.position
        return math.hypot(ex - px, ez - pz), ey - py, math.atan2(ex - px, ez - pz)

    def _die(self, cause, events):
        if self.dead:
            return
        self.dead = True
        self.player.alive = False
        self.death_cause = cause
        self.lives -= 1
        events.append("died")

    def step(self, dt, intent):
        """Advance the world by dt seconds. Returns a list of event names."""
        events = []
        if self.dead or self.complete:
            return events
        lv = self.level
        p = self.player
        self.time += dt
        t = self.time
        self.damage_flash = max(0.0, self.damage_flash - dt)

        for plat in lv.platforms:
            plat.update(dt, t)

        events += p.update(dt, intent.wish, intent.jump, self.solids(), lv.biome.friction)
        if p.on_ground:
            self.max_altitude = max(self.max_altitude, p.position[1])
            g = p.ground
            if g is not None and g.checkpoint and g is not self.checkpoint:
                self.checkpoint = g
                g.reached = True
                events.append("checkpoint")

        # shooting
        if intent.fire and p.fire_cooldown <= 0.0:
            p.fire_cooldown = p.FIRE_COOLDOWN
            ex, ey, ez = p.eye()
            ax, ay, az = intent.aim
            start = (ex + ax * 0.5, ey - 0.15 + ay * 0.5, ez + az * 0.5)
            self.projectiles.append(Projectile(start, (ax * 40, ay * 40, az * 40), "player", 1,
                                               life=1.2, radius=0.12))
            events.append("shoot")

        box = p.aabb()

        # hazards
        for hz in lv.hazards:
            if hz.active(t) and aabb_overlap(box, hz.aabb(t)):
                vx, vz = p.velocity[0], p.velocity[2]
                sp = math.hypot(vx, vz)
                knock = (-vx / sp * 4, 8.0, -vz / sp * 4) if sp > 0.1 else (0.0, 8.0, -3.0)
                if p.take_damage(hz.damage, knock):
                    self.damage_flash = 0.4
                    events.append("hurt")

        # enemies
        for e in lv.enemies:
            if not e.alive:
                continue
            e.update(dt, t, p, self)
            ea = e.aabb()
            if aabb_overlap(box, ea):
                stomp = e.stompable and p.velocity[1] < -1.0 and p.position[1] > ea[4] - 0.45
                if stomp:
                    e.hit(99)
                    p.velocity[1] = 10.0
                    p.air_jumps = 1
                    self._enemy_killed(e, events)
                    events.append("stomp")
                else:
                    ex, ez = p.position[0] - e.pos[0], p.position[2] - e.pos[2]
                    dl = math.hypot(ex, ez) or 1.0
                    if p.take_damage(e.contact_damage, (ex / dl * 8, 6.0, ez / dl * 8)):
                        self.damage_flash = 0.4
                        events.append("hurt")

        # projectiles
        solid_boxes = [a for a, _ in self.solids()]
        for pr in self.projectiles:
            pr.update(dt)
            if not pr.alive:
                continue
            if any(point_in_aabb(pr.pos, a) for a in solid_boxes):
                pr.alive = False
                continue
            if pr.owner == "player":
                for e in lv.enemies:
                    if e.alive and aabb_overlap(pr.aabb(), e.aabb(), eps=0.0):
                        pr.alive = False
                        if e.hit(pr.damage):
                            self._enemy_killed(e, events)
                        else:
                            events.append("enemy_hit")
                        break
            elif aabb_overlap(pr.aabb(), box, eps=0.0):
                pr.alive = False
                if p.take_damage(pr.damage, (pr.vel[0] * 0.4, 4.0, pr.vel[2] * 0.4)):
                    self.damage_flash = 0.4
                    events.append("hurt")
        self.projectiles = [pr for pr in self.projectiles if pr.alive]

        # coins
        c = p.center()
        for coin in lv.coins:
            if not coin.collected:
                dx, dy, dz = coin.pos[0] - c[0], coin.pos[1] - c[1], coin.pos[2] - c[2]
                if dx * dx + dy * dy + dz * dz < 1.3 ** 2:
                    coin.collected = True
                    self.coins_collected += 1
                    self.score += coin.value
                    events.append("coin")

        # death / exit
        if not p.alive:
            self._die("You ran out of health", events)
        elif p.position[1] < lv.death_y:
            self._die("You fell into %s" % lv.biome.floor_name, events)
        elif aabb_overlap(box, lv.exit_trigger):
            self._complete(events)
        return events

    def _enemy_killed(self, e, events):
        self.kills += 1
        self.score += e.score_value
        events.append("kill")

    def _complete(self, events):
        self.complete = True
        lv = self.level
        time_bonus = max(0, int((lv.par_time - self.time) * 10))
        level_bonus = 250 + 100 * lv.number
        health_bonus = self.player.health * 2
        all_coins = self.coins_collected == len(lv.coins) and lv.coins
        coin_bonus = 200 if all_coins else 0
        self.last_bonus = {"Level bonus": level_bonus, "Time bonus": time_bonus,
                           "Health bonus": health_bonus, "All coins bonus": coin_bonus}
        self.score += level_bonus + time_bonus + health_bonus + coin_bonus
        events.append("complete")
