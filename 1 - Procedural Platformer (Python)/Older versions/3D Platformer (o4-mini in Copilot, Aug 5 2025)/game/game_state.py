from game.level_generator import LevelGenerator

class GameState:
    def __init__(self, player, camera):
        # ...existing code...
        self.player = player
        self.camera = camera
        self.level = LevelGenerator().generate()
        self.enemies = []
        self.hud = None  # attach later

    def update(self, delta):
        # ...existing code...
        self.player.update(delta, None)
        # update enemies, check collisions, progression
        pass