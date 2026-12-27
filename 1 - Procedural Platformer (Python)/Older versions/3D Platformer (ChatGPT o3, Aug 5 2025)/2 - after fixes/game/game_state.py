from game.player import Player
from game.level_generator import LevelGenerator
from game.enemies import EnemyManager

class GameState:
    def __init__(self, camera):
        self.camera = camera
        self.level = LevelGenerator(camera)
        self.player = Player(self)
        self.enemies = EnemyManager(self.level.platforms)
        self.score = 0
        self.lives = 3

    def update(self, dt):
        self.player.update(dt, self.level.platforms)
        self.enemies.update(dt)
        self.level.update(self.player.camera.pos[2])
        self.score = int(self.player.camera.pos[2])

    def reset_level(self):
        self.player.reset()
        self.lives = 3
        self.score = 0
