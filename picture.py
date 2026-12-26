"""Draws the water, the sonar and the numbers."""
import pygame

import classic
from game import (COLUMNS, LEFT, PASSIVE, RIGHT, ROWS, TURNS, UP)
from panel import BLACK, OFF, RED, WHITE, YELLOW, Panel

CYAN, GREEN = (80, 220, 240), (80, 230, 140)
STEP = 66
X0, Y0 = 86, 646                             # the bottom left square
COMPASS, REACH = (925, 315), 95
FACING = {UP: "up", LEFT: "left", RIGHT: "right"}


def spot(place: tuple) -> tuple[int, int]:
    return X0 + place[0] * STEP, Y0 - place[1] * STEP


class Water(Panel):
    CASE = (18, 58, 74)
    TRIM = (120, 200, 210)

    def draw(self, surface, game) -> None:
        """Only what the player may know: never the hidden target."""
        self.numbers(surface, game)
        for x in range(COLUMNS):
            for y in range(ROWS):
                self.light(surface, spot((x, y)), "off")
        if game.contact:                     # where the last echo was heard
            self.light(surface, spot(game.contact.place), "ring",
                       (120, 120, 90), 10)
        for marker in game.sinking:
            part = marker.left / game.level.sink
            self.light(surface, spot(marker.place), "ring", YELLOW,
                       10 + round(18 * part))
        for place in game.noticed_pulses:
            self.light(surface, spot(place), "cross", (255, 140, 40), 18)
        if game.seen_target:
            self.light(surface, spot(game.seen_target), "diamond", GREEN, 18)
        self.light(surface, spot(game.ship), FACING.get(game.facing, "down"),
                   RED, 20)
        if game.aim is not None:
            x, y = spot((game.ship[0] + game.aim[0],
                         game.ship[1] + game.aim[1]))
            pygame.draw.rect(surface, YELLOW, (
                x - STEP * 1.5, y - STEP * 1.5, STEP * 3, STEP * 3), 3)
            pygame.draw.circle(surface, YELLOW, (x, y), 7)
        self.sonar(surface, game)

    def numbers(self, surface, game) -> None:
        if game.rules.endless:
            self.text(surface, "PRACTICE", (600, 72), 46)
            return
        left = int(game.clock + 0.99)
        self.window(surface, (250, 24), "SCORE", f"{game.score:4d}", 28)
        self.window(surface, (520, 24), "TIME",
                    f"{left // 60}:{left % 60:02d}", 28)
        self.window(surface, (770, 24), "BEACONS" if game.rules.rescue
                    else "MARKERS", f"{game.markers:2d}", 28)
        if not game.rules.rescue:
            self.window(surface, (970, 24), "HULL", str(game.hull), 28)

    def sonar(self, surface, game) -> None:
        """The last echo: a direction, and one light for each pip."""
        contact, (cx, cy) = game.contact, COMPASS
        self.text(surface, "LAST ECHO", (cx, 160), 20)
        for number, (dx, dy) in enumerate(TURNS):
            length = REACH if dx and dy else REACH * 1.25
            place = round(cx + dx * length), round(cy - dy * length)
            lit = contact and contact.bearing == number
            self.light(surface, place, "dot" if lit else "off", CYAN, 18)
        self.text(surface, "N", (cx + 30, cy - 119), 18)
        below = contact and contact.bearing is None
        self.light(surface, COMPASS, "dot" if below else "off", CYAN, 18)
        self.text(surface, "DISTANCE", (cx, 470), 20)
        for i in range(5):
            lit = contact and i < contact.band
            pygame.draw.rect(surface, self.lit(CYAN) if lit else OFF,
                             (cx - 100 + i * 42, 490, 32, 32))
        if contact:
            age = int(contact.age)
            self.text(surface, f"{age} second{'s' * (age != 1)} ago",
                      (cx, 556), 22)
        charged = game.recharge <= 0 and game.rules.ping
        self.text(surface, "P: PING READY" if charged else "RECHARGING"
                  if game.rules.ping else "NO PING HERE", (cx, 610), 22,
                  YELLOW if charged else WHITE)
        level = (0 if game.passive_band is None or not game.passive_on
                 else len(PASSIVE) - game.passive_band)
        self.bar(surface, (1085, 200, 44, 400), level, len(PASSIVE), (),
                 "NEAR")
        self.text(surface, "FAR", (1107, 620), 18)
        if not game.passive_on:
            self.text(surface, "OFF", (1107, 650), 22, YELLOW)

    # ---- the original game -----------------------------------------------
    def original(self, surface, game) -> None:
        """A round screen with 7 columns and 3 rows, and two digits."""
        def place(where):
            return 600 + (where[0] - 3) * 78, 530 - where[1] * 100

        self.window(surface, (600, 24), "SCORE", f"{game.score:2d}", 28)
        for size in (70, 145, 220, 292):
            pygame.draw.circle(surface, (70, 90, 120), (600, 430), size, 2)
        for row in range(classic.ROWS):
            for column in range(classic.COLUMNS):
                self.light(surface, place((column, row)), "off")
        for spot in game.dots():
            self.light(surface, place(spot), "diamond", YELLOW, 15)
        self.light(surface, place(game.ship), "dot", RED, 22)
        for y, name, value in ((300, "DEPTH CHARGES", game.charges),
                               (420, "SUNK", game.sunk)):
            self.text(surface, name, (1020, y), 20)
            self.text(surface, str(value), (1020, y + 36), 34)


def draw_icon(big: pygame.Surface) -> None:
    pygame.draw.rect(big, (18, 58, 74), (0, 0, 1024, 1024),
                     border_radius=180)
    pygame.draw.rect(big, BLACK, (90, 90, 844, 844), border_radius=90)
    for radius in (360, 240, 120):
        pygame.draw.circle(big, CYAN, (512, 512), radius, 28)
    pygame.draw.line(big, CYAN, (512, 512), (766, 258), 36)
    pygame.draw.circle(big, RED, (690, 334), 90)
