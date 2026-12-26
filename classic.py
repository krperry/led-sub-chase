"""The original Mattel Sub Chase, 1978. No sound, picture or keys here.

A sea of 7 columns and 3 rows. Column 0 is on the left, and row 0 at the
bottom. RESEARCH.md says where each number comes from.
"""
import random
from dataclasses import dataclass

from engine import TICK, Engine, ran_out

COLUMNS, ROWS = 7, 3
READY, LIVE, OVER = "ready", "live", "over"
UP, DOWN, LEFT, RIGHT = (0, 1), (0, -1), (-1, 0), (1, 0)
WAYS = (UP, DOWN, LEFT, RIGHT)
SEA = tuple((x, y) for x in range(COLUMNS) for y in range(ROWS))
CHARGES = 30
POINTS = (5, 3, 2, 1)        # for a hit on the first try, the second...
SUB_WAIT = 3.0               # seconds until the submarine moves a square
SLOW, FAST = 0.6, 0.2        # seconds between two beeps
TORPEDO = 0.15               # seconds for a column
BETWEEN = (7.0, 16.0)        # seconds between two attacks
FAR = 3                      # a torpedo starts at least so many columns away


@dataclass(frozen=True)
class Rules:
    charges: int = CHARGES
    torpedoes: bool = True
    moving: bool = True


def step(place: tuple, way: tuple) -> tuple:
    return place[0] + way[0], place[1] + way[1]


class Original(Engine):
    def __init__(self, rules: Rules = Rules(), seed: int = 0) -> None:
        super().__init__()
        self.rules, self.dice = rules, random.Random(seed)
        self.state, self.ship = READY, (3, 1)
        self.charges, self.score, self.sunk, self.tries = (
            rules.charges, 0, 0, 0)
        self.torpedo: dict | None = None
        self.attack = self.dice.uniform(*BETWEEN)
        self.beep = 0.3
        self.was_hit = False
        self.new_sub()

    def new_sub(self) -> None:
        self.sub = self.dice.choice([place for place in SEA if abs(
            place[0] - self.ship[0]) > 1])
        self.way, self.sub_wait = self.dice.choice(WAYS), SUB_WAIT
        self.tries = 0

    # ---- what the player does --------------------------------------------
    def begin(self) -> None:
        if self.state == READY:
            self.state = LIVE
            self.tell("start")

    def move(self, way: tuple) -> None:
        if self.state != LIVE:
            return
        there = step(self.ship, way)
        if there not in SEA:
            self.tell("edge")
            return
        self.ship = there
        self.tell("step", there)
        self.beep = min(self.beep, 0.15)
        self.look()

    def fire(self) -> None:
        if self.state != LIVE:
            return
        self.charges -= 1
        self.tries += 1
        if self.ship == self.sub:
            points = POINTS[min(self.tries, len(POINTS)) - 1]
            self.score += points
            self.sunk += 1
            self.tell("sunk", points, self.tries)
            self.new_sub()
            self.beep = 1.2              # after the sinking sound
        else:
            self.tell("missed", self.charges)
            self.beep = max(self.beep, 0.5)
        if self.charges == 0:
            self.end()

    # ---- what the ship hears ---------------------------------------------
    @property
    def near(self) -> str:
        """Fast: above, below or under the ship. Slow: at either side."""
        dx, dy = (abs(a - b) for a, b in zip(self.sub, self.ship))
        if dy > 1 or dx > 1:
            return ""
        return "slow" if dx else "fast"

    # ---- time ------------------------------------------------------------
    def tick(self) -> None:
        if self.state != LIVE:
            return
        if self.rules.moving:
            self.sub_wait -= TICK
            if ran_out(self.sub_wait):
                self.sub_wait += SUB_WAIT
                while step(self.sub, self.way) not in SEA:
                    self.way = self.dice.choice(WAYS)
                self.sub = step(self.sub, self.way)
        self.beep -= TICK
        if ran_out(self.beep):
            self.beep = FAST if self.near == "fast" else SLOW
            if self.near:
                self.tell("beep", self.near)
        if self.torpedo:
            self.torpedo["wait"] -= TICK
            if ran_out(self.torpedo["wait"]):
                self.torpedo["wait"] += TORPEDO
                self.run()
        elif self.rules.torpedoes:
            self.attack -= TICK
            if ran_out(self.attack):
                self.launch()

    def launch(self) -> None:
        """A torpedo comes from the side that is far enough away."""
        x, y = self.ship
        ways = [way for way, away in ((1, x), (-1, COLUMNS - 1 - x))
                if away >= FAR]
        way = self.dice.choice(ways)
        self.torpedo = {
            "way": way, "x": 0 if way > 0 else COLUMNS - 1,
            "y": y if self.dice.random() < 0.6 else self.dice.randrange(ROWS),
            "long": self.dice.choice((1, 2)), "wait": TORPEDO}
        self.tell("torpedo", self.torpedo["x"], self.torpedo["y"], True)
        self.look()

    def run(self) -> None:
        torpedo = self.torpedo
        torpedo["x"] += torpedo["way"]
        if not any(0 <= x < COLUMNS for x, _ in self.dots(always=True)):
            self.torpedo = None
            self.attack = self.dice.uniform(*BETWEEN)
            self.tell("torpedo gone")
            return
        if 0 <= torpedo["x"] < COLUMNS:
            self.tell("torpedo", torpedo["x"], torpedo["y"], False)
        self.look()

    def dots(self, always: bool = False) -> list[tuple]:
        """The lights of the torpedo: one, or two in a line."""
        if not self.torpedo:
            return []
        found = [(self.torpedo["x"] - n * self.torpedo["way"],
                  self.torpedo["y"]) for n in range(self.torpedo["long"])]
        return found if always else [spot for spot in found if spot in SEA]

    def look(self) -> None:
        if self.ship in self.dots():
            self.was_hit = True
            self.tell("hit")
            self.end()

    def end(self) -> None:
        self.state = OVER
        self.tell("game over", self.was_hit)
