"""Keys, words and sounds of the original Sub Chase. See classic.py."""
import pygame

from classic import (COLUMNS, DOWN, LEFT, LIVE, OVER, READY, RIGHT, ROWS, UP,
                     Original, Rules)
from original import Base
from shell import INDICATORS, ON_OFF, plural

ARROWS = {pygame.K_UP: UP, pygame.K_DOWN: DOWN, pygame.K_LEFT: LEFT,
          pygame.K_RIGHT: RIGHT}
CHARGES, TORPEDOES = "Depth charges", "Torpedoes"
MOVES = "The submarine moves"
OPTIONS = {CHARGES: (("30", "15", "50"), "30"), TORPEDOES: (ON_OFF, "on"),
           MOVES: (ON_OFF, "on")}
RECORDS = {"original": "The original: {} points"}
HELP = [
    "This plays like Mattel's Sub Chase of 1978. Hunt for a submarine that "
    "nobody can see. The handheld already told its place by sound, so you "
    "hear just what its players heard.",
    "The sea has 7 columns and 3 rows. Your ship starts in the middle. Press "
    "Space to start. Each press of an arrow is one step.",
    "Your steps have a note for the row, low at the bottom and high at the "
    "top, and you hear the column from left to right.",
    "Silence means that the submarine is far away. Slow beeps mean that it "
    "is in the column to your left or right. Fast beeps mean that it is in "
    "your column: above you, below you, or right under your ship.",
    "Space drops a depth charge under your ship. You have 30 for the whole "
    "game. A hit on the first try is 5 points, on the second 3, on the third "
    "2, and later 1. Then there is a new submarine.",
    "The submarine moves about every 3 seconds. So when the beeps change, "
    "follow it.",
    "Watch out for torpedoes! They cross the sea from one side to the other "
    "and hiss in the note of their row. If you hear quick high beeps, it is "
    "in your row. Go up or down at once! If it hits you, the game is over.",
    "To ask: S for the points and depth charges, W for your place, T for the "
    "torpedo, B for the beeps, and G for everything.",
    "Options changes the speed, the depth charges, the torpedoes and the "
    "submarine. Game type has the newer searches, with sonar. "
    f"{INDICATORS}, in Settings, turns the added sounds and speech off.",
]


class Handheld(Base):
    """The part of the app that plays the original game."""
    HINT = ("Arrows: move   Space: depth charge   S: score   W: place   "
            "T: torpedo   F1: help")
    BUSY, PLAIN = (LIVE,), Rules()

    def __init__(self, app, seed: int) -> None:
        super().__init__(app, Original(Rules(
            int(app.chosen[CHARGES]), app.is_on(TORPEDOES),
            app.is_on(MOVES)), seed))

    # ---- keys ------------------------------------------------------------
    def questions(self) -> dict:
        return {pygame.K_s: self.score_text, pygame.K_w: self.place_text,
                pygame.K_l: self.place_text,
                pygame.K_t: self.torpedo_text, pygame.K_b: self.beep_text,
                pygame.K_g: lambda: " ".join((
                    self.score_text(), self.place_text(), self.beep_text(),
                    self.torpedo_text()))}

    def press(self, key: int) -> None:
        g = self.game
        if g.state == READY:
            if key in (pygame.K_SPACE, pygame.K_RETURN):
                self.app.be_quiet()
                g.begin()
        elif key in ARROWS:
            g.move(ARROWS[key])
        elif key == pygame.K_SPACE:
            g.fire()

    # ---- what happened ---------------------------------------------------
    def on_start(self):
        self.app.message = ""

    def on_step(self, place):
        self.app.play("ship", "ship_step", place[1], side=place[0] - 3,
                      reach=3)

    def on_edge(self):
        self.app.play("ship", "no_way")

    def on_beep(self, near):
        self.app.play("arcade", "sonar_beep")

    def on_missed(self, left):
        self.app.play("arcade", "miss_tune")
        self.app.message = f"Missed. {plural(left, 'depth charge')} left."
        if left == 5:
            self.app.announce(0.6, "5 depth charges left.")

    def on_sunk(self, points, tries):
        self.app.play("arcade", "sinking")
        self.app.announce(0.7, f"Sunk! {plural(points, 'point')}.")

    def on_torpedo(self, x, y, new):
        ship = self.game.ship
        self.app.play("danger", "torpedo_runs", y, y == ship[1],
                      side=x - ship[0], reach=COLUMNS - 1)

    def on_hit(self):
        self.app.play("danger", "ship_hit")

    def on_game_over(self, was_hit):
        g, app = self.game, self.app
        app.play("arcade", "end_tune")
        text = ("A torpedo hit your ship. " if was_hit else
                "No depth charges are left. ")
        text += (f"{plural(g.score, 'point')}, "
                 f"{plural(g.sunk, 'submarine')} sunk.")
        text += self.keep("original", g.score)
        app.announce(1.4, f"{text} Press Enter for the menu.", needed=True)

    # ---- words -----------------------------------------------------------
    def ready_text(self) -> str:
        if self.game.state == LIVE:
            return f"{self.score_text()} {self.place_text()}"
        return (f"{plural(self.game.charges, 'depth charge')}. Your ship is "
                "in the middle of the sea. Press Space to start.")

    def score_text(self) -> str:
        g = self.game
        return (f"{plural(g.score, 'point')}, "
                f"{plural(g.charges, 'depth charge')} left.")

    def place_text(self) -> str:
        x, y = self.game.ship
        return f"Column {x + 1} of {COLUMNS}, row {y + 1} of {ROWS}."

    def beep_text(self) -> str:
        return {"fast": "Fast beeps: it is in your column.",
                "slow": "Slow beeps: it is one column to the left or right.",
                "": "No beeps: it is far away."}[self.game.near]

    def torpedo_text(self) -> str:
        g = self.game
        if not g.torpedo:
            return "No torpedo."
        y = g.torpedo["y"]
        where = "your row" if y == g.ship[1] else f"row {y + 1}"
        way = "right" if g.torpedo["way"] > 0 else "left"
        return f"A torpedo in {where}, going {way}."

    def prompt(self) -> str:
        return {READY: "Space: start", OVER: "Enter: menu"}.get(
            self.game.state, "")

    def what_to_do(self) -> str:
        if self.game.state != LIVE:
            return self.go_on_text()
        return ("Move until you hear beeps. When they are fast, the "
                "submarine is in your column. Drop a depth charge with "
                "Space. If a torpedo comes in your row, go up or down.")

    # ---- lessons and picture ---------------------------------------------
    @staticmethod
    def learn_items() -> list[tuple]:
        items = [(f"Your ship goes to row {row + 1}", "ship", "ship_step",
                  (row,), 0) for row in range(ROWS)]
        items += [(f"A torpedo in row {row + 1}, from the left", "danger",
                   "torpedo_runs", (row, False), (-3, 6))
                  for row in range(ROWS)]
        return items + [
            ("A torpedo in your own row, from the right", "danger",
             "torpedo_runs", (1, True), (3, 6)),
            ("One beep of the submarine", "arcade", "sonar_beep", (), 0),
            ("A depth charge misses", "arcade", "miss_tune", (), 0),
            ("The submarine sinks", "arcade", "sinking", (), 0),
            ("The edge of the sea", "ship", "no_way", (), 0),
            ("A torpedo hits your ship", "danger", "ship_hit", (), 0),
            ("The end of the game", "arcade", "end_tune", (), 0)]

    def board_view(self) -> tuple:
        g = self.game
        return (g.state, g.ship, g.score, g.charges, tuple(g.dots()))

    def try_out(self) -> None:
        self.game.begin()
