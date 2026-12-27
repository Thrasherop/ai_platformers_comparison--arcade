# game_state.py

class GameState:
    RUNNING = 0
    PAUSED  = 1
    DEAD    = 2

    def __init__(self):
        self.state   = GameState.RUNNING
        self.level   = 1
        self.score   = 0
        self.lives   = 3

    def pause(self):
        if self.state == GameState.RUNNING:
            self.state = GameState.PAUSED
        elif self.state == GameState.PAUSED:
            self.state = GameState.RUNNING

    def die(self):
        self.lives -= 1
        if self.lives <= 0:
            self.state = GameState.DEAD
