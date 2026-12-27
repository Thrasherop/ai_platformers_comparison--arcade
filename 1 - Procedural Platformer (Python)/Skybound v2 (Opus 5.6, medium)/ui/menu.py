"""Menus and full-screen messages. Work with the mouse or the keyboard."""
import pygame

from game.game_state import Mode

WHITE = (1, 1, 1)
GOLD = (1, .84, .3)
DIM = (.75, .78, .85)

CONTROLS = [("W A S D", "Move"), ("Mouse", "Look around"), ("Space", "Jump, again in the air to double jump"),
            ("Left click", "Attack, open chests, hit switches"), ("Esc", "Pause"), ("R", "Restart level (when dead)"),
            ("F11", "Fullscreen")]
TIPS = ["Three hearts per life. Falling into the void costs one and returns you to your highest checkpoint.",
        "Jump on enemies, or hit them. Swing at a turret's orb to send it back.",
        "There are always several ways up. Look above you, and ride the updrafts.",
        "Chargers are weak while they catch their breath."]


class Item:
    def __init__(self, label, action=None, adjust=None):
        self._label, self.action, self.adjust = label, action, adjust

    @property
    def label(self):
        return self._label() if callable(self._label) else self._label


class Menu:
    """`app` provides start, resume, checkpoint, restart, to_main, quit and apply_settings."""

    def __init__(self, app):
        self.app = app
        self.page = "main"
        self.index = 0
        self.rows = []       # (x, y, w, h) of each item as last drawn

    def open(self, page):
        self.page, self.index = page, 0

    # -- content ------------------------------------------------------------------
    def items(self):
        app, save = self.app, self.app.save
        if self.page == "main":
            items = [Item("Play", lambda: app.start(1))]
            if save["best_level"] > 1:
                items.append(Item(f"Continue from level {save['best_level']}", lambda: app.start(save["best_level"])))
            return items + [Item("Controls", lambda: self.open("controls")),
                            Item("Settings", lambda: self.open("settings")), Item("Quit", app.quit)]
        if self.page == "pause":
            return [Item("Resume", app.resume), Item("Back to checkpoint (costs a heart)", app.checkpoint),
                    Item("Restart level (costs a life)", app.restart),
                    Item("Controls", lambda: self.open("controls")), Item("Settings", lambda: self.open("settings")),
                    Item("Main menu", app.to_main)]
        back = Item("Back", self.back)
        if self.page == "controls":
            return [back]

        def number(key, step, low, high):
            def change(direction):
                save[key] = round(max(low, min(high, save[key] + step * direction)), 2)
                app.apply_settings()
            return change

        def toggle(key):
            def change(_=1):
                save[key] = not save[key]
                app.apply_settings()
            return change

        def switch(name, key):
            return Item(f"{name}   {'On' if save[key] else 'Off'}", toggle(key), toggle(key))
        return [Item(f"Mouse sensitivity   < {save['sensitivity']:.1f} >", None, number("sensitivity", .1, .1, 5)),
                Item(f"Volume   < {round(save['volume'] * 100)}% >", None, number("volume", .1, 0, 1)),
                Item(f"Field of view   < {save['fov']} >", None, number("fov", 5, 60, 120)),
                switch("Invert mouse Y", "invert_y"), switch("Fullscreen", "fullscreen"), back]

    def back(self):
        self.app.save.store()
        self.open("pause" if self.app.state.mode is Mode.PAUSED else "main")

    # -- input ----------------------------------------------------------------------
    def update(self, inp, mouse):
        """`mouse` is the cursor in UI units."""
        items = self.items()
        self.index = min(self.index, len(items) - 1)
        hover = next((i for i, (x, y, w, h) in enumerate(self.rows[:len(items)])
                      if x <= mouse[0] <= x + w and y <= mouse[1] <= y + h), None)
        if hover is not None and (inp.mouse_moved or inp.clicked):
            self.index = hover
        keys = inp.pressed
        if keys & {pygame.K_UP, pygame.K_w}:
            self.index = (self.index - 1) % len(items)
        if keys & {pygame.K_DOWN, pygame.K_s}:
            self.index = (self.index + 1) % len(items)
        item = items[self.index]
        activate = bool(keys & {pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE})
        step = bool(keys & {pygame.K_RIGHT, pygame.K_d}) - bool(keys & {pygame.K_LEFT, pygame.K_a})
        if inp.clicked and hover is not None:
            activate = True
            if item.adjust and not item.action:       # left half lowers, right half raises
                x, _, w, _ = self.rows[hover]
                step = 1 if mouse[0] > x + w / 2 else -1
        if pygame.K_ESCAPE in keys:
            if self.page in ("controls", "settings"):
                self.back()
            elif self.page == "pause":
                self.app.resume()
        elif step and item.adjust:
            item.adjust(step)
        elif activate and item.action:
            item.action()
        else:
            return
        self.app.audio.play("click")

    # -- drawing ----------------------------------------------------------------------
    def draw(self, r):
        w, h = r.ui_size
        cx = w / 2
        r.rect(0, 0, w, h, (.02, .03, .07, .55))
        if self.page == "main":
            r.text("SKYBOUND", 128, cx, 80, GOLD, "center")
            r.text("a procedural first-person platformer", 30, cx, 172, WHITE, "center")
            r.text(f"High score {self.app.save['high_score']:,}     Furthest level {self.app.save['best_level']}",
                   28, cx, h - 60, DIM, "center")
            y = 262
        elif self.page == "pause":
            r.text("Paused", 88, cx, 110, GOLD, "center")
            y = 220
        elif self.page == "controls":
            r.text("Controls", 72, cx, 60, GOLD, "center")
            for i, (key, what) in enumerate(CONTROLS):
                r.text(key, 32, cx - 40, 145 + i * 38, GOLD, "right")
                r.text(what, 32, cx - 10, 145 + i * 38)
            for i, tip in enumerate(TIPS):
                r.text(tip, 26, cx, 425 + i * 32, DIM, "center")
            y = 590
        else:
            r.text("Settings", 72, cx, 80, GOLD, "center")
            y = 210
        self.rows = []
        for i, item in enumerate(self.items()):
            row = (cx - 230, y, 460, 50)
            chosen = i == self.index
            r.rect(*row, (.95, .75, .2, .9) if chosen else (.1, .12, .2, .75))
            r.text(item.label, 34, cx, y + 13, (.08, .06, .02) if chosen else WHITE, "center", shadow=not chosen)
            self.rows.append(row)
            y += 60


def draw_message(r, state):
    """The screens shown after dying, finishing a level or losing the last life."""
    w, h = r.ui_size
    cx = w / 2
    fade = min(1, state.mode_time * 2)
    if state.mode is Mode.DEAD:
        r.rect(0, 0, w, h, (.25, .0, .02, .55 * fade))
        r.text("You died", 100, cx, 210, (1, .4, .35), "center")
        r.text(f"{state.lives} {'life' if state.lives == 1 else 'lives'} left", 40, cx, 310, WHITE, "center")
        r.text("Press R to restart the level", 36, cx, 400, GOLD, "center")
    elif state.mode is Mode.GAME_OVER:
        r.rect(0, 0, w, h, (.08, .0, .02, .75 * fade))
        r.text("Game over", 110, cx, 170, (1, .4, .35), "center")
        r.text(f"Score {state.score:,}", 56, cx, 285, GOLD, "center")
        r.text(f"You reached level {state.level_number}", 36, cx, 340, WHITE, "center")
        if state.new_best:
            r.text("New high score!", 44, cx, 390, (.5, 1, .6), "center")
        r.text("R  new game        Esc  main menu", 34, cx, 480, WHITE, "center")
    elif state.mode is Mode.LEVEL_COMPLETE:
        r.rect(0, 0, w, h, (.02, .08, .10, .6 * fade))
        r.text(f"Level {state.level_number} complete!", 90, cx, 110, GOLD, "center")
        y = 230
        for i, (name, points) in enumerate(state.bonuses):
            if state.mode_time > .3 + i * .25:
                color = WHITE if points else (.5, .5, .55)
                r.text(name, 36, cx - 200, y + i * 42, color)
                r.text(f"+{points}", 36, cx + 200, y + i * 42, color, "right")
        r.text(f"Coins {state.coins}/{state.total_coins}    Enemies {state.kills}    Falls {state.falls}",
               28, cx, y + 185, DIM, "center")
        r.text(f"Score {state.score:,}", 52, cx, y + 225, GOLD, "center")
        r.text("Click or press Space for the next level", 34, cx, y + 310, WHITE, "center")
