"""The sounds of LED Sub Chase, all made from arithmetic.

North is high or rising, south is low or falling, everywhere in the game.
"""
import numpy as np

from waves import (RATE, bell, fall_off, join, mix, noise, pulse, silence,
                   slide, soft)

ROW_NOTES = (196, 220, 247, 262, 294, 330, 349, 392)     # the ship's rows


# ---- the ship ------------------------------------------------------------
def step(row: int) -> np.ndarray:
    """The engine chugs one square on."""
    return mix(noise(0.09, 0.25, 0.02, 25),
               pulse(ROW_NOTES[row], 0.08, 0.4, 0.5))


def edge() -> np.ndarray:
    return soft(80, 0.12, 0.8)


# ---- sonar ---------------------------------------------------------------
def ping() -> np.ndarray:
    """Your active sonar goes out."""
    return bell(1500, 0.45, 0.6)


def echo(north: int) -> np.ndarray:
    """It comes back. 1 is north and rises, -1 south and falls, 0 level."""
    if north:
        ends = (520, 1040) if north > 0 else (520, 260)
        return slide(*ends, 0.2, 0.7, 0.02)
    return soft(520, 0.2, 0.7, 0.02)


def below() -> np.ndarray:
    """The echo comes from right under the ship: a quick trill."""
    return join(*[soft(520, 0.035, 0.7), soft(780, 0.035, 0.7)] * 3)


def pips(count: int) -> np.ndarray:
    """How far away the echo came from. Fewer is nearer."""
    return join(*([bell(990, 0.09, 0.7), silence(0.07)] * count))


def passive(band: int) -> np.ndarray:
    """A faint knock. 0 is nearest: higher, and it comes more often."""
    return bell((1320, 1050, 830, 660, 520)[band], 0.07, 0.5)


def not_charged() -> np.ndarray:
    return join(soft(140, 0.04, 0.5), silence(0.03), soft(140, 0.04, 0.5))


def target(north: int) -> np.ndarray:
    """Only in practice: where the target is, as it moves."""
    note = 440 * 2 ** (north / 7)
    return join(pulse(note, 0.05, 0.4, 0.2), silence(0.03),
                pulse(note, 0.05, 0.4, 0.2))


# ---- markers -------------------------------------------------------------
def aim(north: int) -> np.ndarray:
    """You move the marker's place. North is higher."""
    return pulse(500 * 2 ** (north / 4), 0.04, 0.4, 0.25)


def drop() -> np.ndarray:
    """A splash."""
    return fall_off(noise(0.2, 0.6, 0.005, 4))


def sink(deep: int) -> np.ndarray:
    """Lower and lower, four notes."""
    return soft(400 * 2 ** (-deep / 3), 0.08, 0.5)


def miss(close: bool = False) -> np.ndarray:
    """Nothing there: a dull thump. A close miss rattles after it."""
    thump = mix(fall_off(noise(0.25, 0.5, 0.01, 60)), soft(65, 0.25, 0.6))
    if not close:
        return thump
    return join(thump, *([bell(700, 0.05, 0.5), silence(0.02)] * 3))


def tag(direct: bool = False) -> np.ndarray:
    """Found it."""
    notes = (523, 659, 784) + ((1047,) if direct else ())
    return join(*(part for note in notes
                  for part in (bell(note, 0.16, 0.8),)))


def new_target() -> np.ndarray:
    return join(slide(200, 500, 0.25, 0.4), slide(500, 200, 0.25, 0.4))


# ---- danger --------------------------------------------------------------
def alarm(north: int) -> np.ndarray:
    """A pulse was just noticed."""
    return join(pulse(1600, 0.05, 0.5, 0.3), incoming(north))


def incoming(north: int) -> np.ndarray:
    """A pulse one square nearer. north is how many rows above you."""
    note = 600 * 2 ** (north / 4)
    t = np.arange(int(RATE * 0.12)) / RATE
    return pulse(note, 0.12, 0.6, 0.5) * (0.55 + 0.45 * np.sign(
        np.sin(2 * np.pi * 50 * t)))


def passed() -> np.ndarray:
    """The pulse is gone."""
    return slide(900, 300, 0.2, 0.3)


def hit() -> np.ndarray:
    """The hull is hit."""
    return mix(fall_off(noise(0.5, 0.8, 0.003, 15)),
               slide(200, 50, 0.5, 0.7))


# ---- the clock and the round ---------------------------------------------
def time_left() -> np.ndarray:
    return pulse(2100, 0.025, 0.5, 0.1)


def start() -> np.ndarray:
    """All aboard: two short horns."""
    part = mix(pulse(147, 0.18, 0.5, 0.4, 0.02),
               pulse(185, 0.18, 0.4, 0.4, 0.02))
    return join(part, silence(0.08), part)


def over() -> np.ndarray:
    """The round ends: one long horn."""
    return mix(pulse(147, 0.9, 0.5, 0.4, 0.05),
               pulse(185, 0.9, 0.4, 0.4, 0.05))


# ---- the original game ---------------------------------------------------
THREE_ROWS = (247, 392, 622)             # from the bottom to the top


def ship_step(row: int) -> np.ndarray:
    return mix(soft(THREE_ROWS[row], 0.09, 0.6), noise(0.07, 0.2, 0.01, 10))


def torpedo_runs(row: int, yours: bool) -> np.ndarray:
    """A hiss with the note of the row. In your row it beeps high."""
    part = mix(noise(0.09, 0.35, 0.01, 3), pulse(THREE_ROWS[row], 0.09, 0.4,
                                                 0.2))
    if yours:
        high = pulse(1500, 0.03, 0.6, 0.2)
        part = mix(part, join(high, silence(0.02), high))
    return part


def ship_hit() -> np.ndarray:
    return mix(fall_off(noise(0.6, 0.8, 0.002, 12)), slide(300, 50, 0.5, 0.6))


def no_way() -> np.ndarray:
    return join(soft(75, 0.05, 0.8), silence(0.02), soft(75, 0.05, 0.8))


# These stand for the sounds of 1978. The manual tells what they were like.
def sonar_beep() -> np.ndarray:
    return pulse(1000, 0.07, 0.42, 0.5)


def sinking() -> np.ndarray:
    """A fast, steady beep."""
    return join(*(part for _ in range(12) for part in (
        pulse(1600, 0.04, 0.42, 0.5), silence(0.03))))


def miss_tune() -> np.ndarray:
    return join(*(pulse(note, 0.09, 0.4, 0.5) for note in (784, 659, 523)))


def end_tune() -> np.ndarray:
    return join(*(pulse(note, 0.15, 0.4, 0.5)
                  for note in (1047, 784, 659, 784, 523, 392)))


# ---- the opening announcement --------------------------------------------
def intro_start() -> np.ndarray:
    """Waves, and a ping whose echo is far away."""
    sea = noise(3.6, 0.22, 0.8, 50)
    t = np.arange(len(sea)) / RATE
    sea *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * t)
    return mix(sea, join(silence(0.4), ping(), silence(0.7), echo(1) * 0.3,
                         silence(0.5), ping(), silence(0.3), echo(0) * 0.5))


def intro_end() -> np.ndarray:
    """The echoes close in, a marker sinks, and finds its target."""
    return join(silence(0.2), passive(3), silence(0.4), passive(2),
                silence(0.3), passive(1), silence(0.18), passive(0),
                silence(0.1), passive(0), silence(0.1), drop(),
                *(part for deep in (1, 2, 3, 4)
                  for part in (sink(deep), silence(0.14))),
                tag(True), silence(0.3))
