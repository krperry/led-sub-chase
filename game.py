"""Rules of LED Sub Chase. No sound, picture or keys here.

A ship searches 10 by 8 squares of water for something it cannot see. All it
gets are sonar readings. The hidden place is never put in an event or a
reading, so neither the picture nor the sounds can give it away.

This is an arcade game about listening. It does not model real sonar.
"""
import math
import random
from dataclasses import dataclass

from engine import TICK, Engine, ran_out

COLUMNS, ROWS = 10, 8
START = (4, 0)
UP, DOWN, LEFT, RIGHT = (0, 1), (0, -1), (-1, 0), (1, 0)
# Clockwise from the top of the screen. A bearing is a place in this list.
BEARINGS = ("north", "north east", "east", "south east", "south",
            "south west", "west", "north west")
TURNS = ((0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0),
         (-1, 1))

READY, LIVE, SHOW, OVER = "ready", "live", "show", "over"

# ---- times and distances -------------------------------------------------
STEP = 0.3                     # seconds between the ship's steps
RECHARGE = 2.0                 # before the next ping
ECHO = 0.5                     # from the ping to its echo
THROW = 2                      # how far from the ship a marker can go
RADIUS = 1                     # a marker reaches the squares around it
CLOSE = 3                      # a miss this near is called close
PULSE_STEP = 0.5               # an incoming pulse moves one square
NOTICE = 4                     # pulses farther away are not noticed
APART = 5                      # a new target starts at least this far away
PAUSE = 2.4                    # after a tag or a hit on the hull
# Passive sonar: up to this many steps away, and seconds between its pings.
PASSIVE = ((1, 0.22), (3, 0.4), (5, 0.7), (7, 1.1), (99, 1.7))
DIRECT, NEAR = 200, 100        # points for a tag


@dataclass(frozen=True)
class Level:
    """A difficulty. It never changes what you can hear or see."""
    patrol: float              # seconds between the target's steps
    width: int                 # how many steps one range reading covers
    sink: float                # seconds for a marker to reach its depth
    pulses: tuple[float, float]          # seconds between incoming pulses


LEVELS = {"easy": Level(2.4, 2, 1.0, (12, 18)),
          "standard": Level(1.7, 3, 1.4, (8, 14)),
          "challenging": Level(1.1, 4, 1.8, (5, 9))}


@dataclass(frozen=True)
class Rules:
    level: str = "standard"
    seconds: float = 180.0
    markers: int = 20
    hull: int = 3
    rescue: bool = False       # find lost drones with beacons; no pulses
    pulses: bool = True
    # practice
    endless: bool = False
    still: bool = False        # the target stays where it is
    shown: bool = False        # the target can be seen and heard
    ping: bool = True          # is there active sonar?
    ranges: bool = True        # does active sonar tell the range?
    target: bool = True


@dataclass
class Contact:
    """What the last echo said, and where the ship was then."""
    bearing: int | None        # None: right below the ship
    band: int                  # the range reading, from 1. 0: not told
    place: tuple[int, int]
    age: float = 0.0


@dataclass
class Marker:
    place: tuple[int, int]
    left: float
    notes: int = 0


@dataclass
class Pulse:
    place: tuple[int, int]
    aim: tuple[int, int]
    way: tuple[int, int]
    wait: float = PULSE_STEP
    noticed: bool = False


def steps(a: tuple, b: tuple) -> int:
    """Squares between two places when diagonal steps are allowed."""
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def bearing_to(a: tuple, b: tuple) -> int | None:
    """The nearest of eight directions from a to b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    if not dx and not dy:
        return None
    return round(math.degrees(math.atan2(dx, dy)) / 45) % 8


def toward(a: tuple, b: tuple) -> tuple[int, int]:
    return ((b[0] > a[0]) - (b[0] < a[0]), (b[1] > a[1]) - (b[1] < a[1]))


def in_water(place: tuple) -> bool:
    return 0 <= place[0] < COLUMNS and 0 <= place[1] < ROWS


class Game(Engine):
    def __init__(self, rules: Rules = Rules(), seed: int = 0) -> None:
        super().__init__()
        self.rules, self.level = rules, LEVELS[rules.level]
        self.dice = random.Random(seed)
        self.ship, self.facing = START, UP
        self.held: tuple | None = None
        self.tapped: tuple | None = None     # a tap that came too soon
        self.step_wait = 0.0
        self.aim: tuple | None = None        # from the ship; None: not aiming
        self.state, self.timer = READY, 0.0
        self.clock = rules.seconds
        self.markers, self.hull = rules.markers, rules.hull
        self.score = self.found = 0
        self.tagged = False                  # a new target is needed
        self.recharge = 0.0
        self.echoes: list[list] = []         # [seconds left, contact]
        self.contact: Contact | None = None
        self.passive_on = True
        self.passive_wait = 0.5
        self.passive_band: int | None = None
        self.sinking: list[Marker] = []
        self.pulses: list[Pulse] = []
        self.pulse_wait = self.next_pulse()
        self.why = ""                        # how the game ended
        self._target = START
        self.new_target()

    # ---- the hidden target -----------------------------------------------
    def new_target(self) -> None:
        far = [(x, y) for x in range(COLUMNS) for y in range(ROWS)
               if steps((x, y), self.ship) >= APART]
        self._target = self.dice.choice(far)
        self._goal = self._target
        self._patrol_wait = self.level.patrol

    @property
    def seen_target(self) -> tuple | None:
        """The target's place, but only in practice that shows it."""
        return self._target if self.rules.shown else None

    def patrol(self) -> None:
        if self.rules.still:
            return
        self._patrol_wait -= TICK
        if not ran_out(self._patrol_wait):
            return
        self._patrol_wait = self.level.patrol
        if self._target == self._goal:
            self._goal = (self.dice.randrange(COLUMNS),
                          self.dice.randrange(ROWS))
        dx, dy = toward(self._target, self._goal)
        self._target = self._target[0] + dx, self._target[1] + dy
        if self.rules.shown:
            self.tell("target moves", self._target)

    # ---- the player ------------------------------------------------------
    def begin(self) -> None:
        if self.state == READY:
            self.state = LIVE
            self.tell("start")

    def hold(self, way: tuple | None) -> None:
        self.held = way
        if way and self.state == LIVE and self.aim is None:
            self.tapped = way
            self.move_ship()

    def move_ship(self) -> None:
        way = self.tapped or self.held
        if not way or self.aim is not None or not ran_out(self.step_wait):
            return
        self.tapped, self.step_wait, self.facing = None, STEP, way
        place = self.ship[0] + way[0], self.ship[1] + way[1]
        if in_water(place):
            self.ship = place
            self.tell("step", place)
            self.check_pulses()
        else:
            self.tell("edge")

    def take_aim(self) -> None:
        """Start choosing where a marker goes. At first, right below."""
        if self.state != LIVE:
            return
        if self.markers:
            self.aim, self.tapped = (0, 0), None
        else:
            self.tell("empty")

    def move_aim(self, way: tuple) -> None:
        if self.aim is None:
            return
        aim = self.aim[0] + way[0], self.aim[1] + way[1]
        place = self.ship[0] + aim[0], self.ship[1] + aim[1]
        if max(map(abs, aim)) <= THROW and in_water(place):
            self.aim = aim
            self.tell("aim", aim)
        else:
            self.tell("edge")

    def drop(self) -> None:
        """Let the marker go. It is used up whether it finds anything."""
        if self.aim is None or self.state != LIVE:
            self.aim = None
            return
        place = self.ship[0] + self.aim[0], self.ship[1] + self.aim[1]
        self.aim = None
        self.markers -= not self.rules.endless
        self.sinking.append(Marker(place, self.level.sink))
        self.tell("drop", place)

    def ping(self) -> None:
        """Active sonar: a bearing and a range, if you wait for the echo."""
        if self.state != LIVE:
            return
        if not self.rules.ping or not ran_out(self.recharge):
            self.tell("not charged")
            return
        self.recharge = RECHARGE
        self.tell("ping")
        if self.rules.target:
            self.echoes.append([ECHO, Contact(
                bearing_to(self.ship, self._target),
                self.band() if self.rules.ranges else 0, self.ship)])
        self.pulse_wait -= 1.5               # it heard you
        if not self.rules.still and self.dice.random() < 0.5:
            self._goal = (self.dice.randrange(COLUMNS),
                          self.dice.randrange(ROWS))

    def band(self) -> int:
        """The range reading: 1 is nearest."""
        return max(1, math.ceil(steps(self.ship, self._target)
                                / self.level.width))

    def band_steps(self, band: int) -> tuple[int, int]:
        """The fewest and most steps that a reading can mean."""
        width = self.level.width
        low = 0 if band == 1 else (band - 1) * width + 1
        return low, min(COLUMNS - 1, band * width)

    def switch_passive(self) -> None:
        self.passive_on = not self.passive_on
        self.passive_band, self.passive_wait = None, 0.3

    # ---- time ------------------------------------------------------------
    def tick(self) -> None:
        """One step. The order settles ties: the ship, the target, pulses,
        markers, sonar, then the clock."""
        if self.state == SHOW:
            self.timer -= TICK
            if ran_out(self.timer):
                self.after_pause()
            return
        if self.state != LIVE:
            return
        self.step_wait = max(0.0, self.step_wait - TICK)
        self.recharge = max(0.0, self.recharge - TICK)
        self.move_ship()
        self.patrol()
        self.move_pulses()
        if self.state == LIVE:
            self.sink_markers()
        if self.state == LIVE:
            self.listen()
            self.run_clock()

    def listen(self) -> None:
        if self.contact:
            self.contact.age += TICK
        for echo in list(self.echoes):
            echo[0] -= TICK
            if ran_out(echo[0]):
                self.echoes.remove(echo)
                self.contact = echo[1]
                self.contact.age = ECHO
                self.tell("echo", self.contact.bearing, self.contact.band)
        if not self.passive_on or not self.rules.target:
            return
        self.passive_wait -= TICK
        if ran_out(self.passive_wait):
            away = steps(self.ship, self._target)
            band = next(i for i, (far, _) in enumerate(PASSIVE)
                        if away <= far)
            self.passive_band = band
            self.passive_wait = PASSIVE[band][1]
            self.tell("passive", band)

    def run_clock(self) -> None:
        if self.rules.endless:
            return
        before = math.ceil(self.clock - 1e-6)
        self.clock = max(0.0, self.clock - TICK)
        after = math.ceil(self.clock - 1e-6)
        if ran_out(self.clock):
            self.end("time")
        elif after < before and after in (30, 10, 5, 4, 3, 2, 1):
            self.tell("time", after)
        elif not self.markers and not self.sinking:
            self.end("markers")

    # ---- markers ---------------------------------------------------------
    def sink_markers(self) -> None:
        for marker in list(self.sinking):
            marker.left -= TICK
            deep = int((1 - marker.left / self.level.sink) * 5 + 1e-6)
            if deep > marker.notes and deep < 5:
                marker.notes = deep
                self.tell("sink", deep)
            if not ran_out(marker.left):
                continue
            self.sinking.remove(marker)
            away = steps(marker.place, self._target)
            if self.rules.target and away <= RADIUS:
                self.tag(away == 0)
                return
            self.tell("miss", self.rules.target and away <= CLOSE)

    def tag(self, direct: bool) -> None:
        points = DIRECT if direct else NEAR
        self.score += points
        self.found += 1
        self.tagged = True
        self.tell("tag", direct, points)
        self.pause()

    # ---- incoming pulses -------------------------------------------------
    def next_pulse(self) -> float:
        low, high = self.level.pulses
        return low + (high - low) * self.dice.random()

    def move_pulses(self) -> None:
        if self.rules.pulses and not self.rules.rescue:
            self.pulse_wait -= TICK
            if ran_out(self.pulse_wait):
                if steps(self._target, self.ship) >= 3:
                    self.pulse_wait = self.next_pulse()
                    self.pulses.append(Pulse(
                        self._target, self.ship,
                        toward(self._target, self.ship)))
                else:
                    self.pulse_wait = 1.0    # too close to send one
        for pulse in list(self.pulses):
            pulse.wait -= TICK
            if not ran_out(pulse.wait):
                continue
            pulse.wait = PULSE_STEP
            if pulse.place != pulse.aim:     # then on in the same direction
                pulse.way = toward(pulse.place, pulse.aim)
            pulse.place = (pulse.place[0] + pulse.way[0],
                           pulse.place[1] + pulse.way[1])
            if not in_water(pulse.place):
                self.pulses.remove(pulse)
                if pulse.noticed:
                    self.tell("pulse gone")
            elif steps(pulse.place, self.ship) <= NOTICE:
                self.tell("pulse", pulse.place, not pulse.noticed)
                pulse.noticed = True
            else:
                pulse.noticed = False
        self.check_pulses()

    @property
    def noticed_pulses(self) -> list[tuple]:
        """The pulses that the player can see and hear."""
        return [pulse.place for pulse in self.pulses if pulse.noticed]

    def check_pulses(self) -> None:
        for pulse in list(self.pulses):
            if pulse.place == self.ship and self.state == LIVE:
                self.pulses.remove(pulse)
                if not self.rules.endless:
                    self.hull -= 1
                self.tell("hit", self.hull)
                self.pause()

    # ---- pauses and the end ----------------------------------------------
    def pause(self) -> None:
        self.state, self.timer = SHOW, PAUSE
        self.held = self.tapped = self.aim = None

    def after_pause(self) -> None:
        if self.hull <= 0:
            self.end("hull")
            return
        self.state = LIVE
        if self.tagged:
            self.tagged = False
            self.contact, self.passive_band = None, None
            self.echoes, self.pulses = [], []
            self.pulse_wait = self.next_pulse()
            self.new_target()
            self.tell("new target")
        self.tell("go on")

    def end(self, why: str) -> None:
        self.state, self.why = OVER, why
        self.held = self.tapped = self.aim = None
        self.tell("game over", why)
