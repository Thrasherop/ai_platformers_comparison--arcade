class GameState:
    """Keeps track of the global game state."""
    def __init__(self):
        self.lives = 3
        self.score = 0
        self.level = 0
        self.paused = False
        self.game_over = False

    def reset_level(self):
        self.game_over = False

    def add_score(self, value: int):
        self.score += value
