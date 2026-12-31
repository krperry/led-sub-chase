"""LED Sub Chase, for blind and sighted players. Run: uv run main.py"""
import pygame

import handheld
import shell
from game import (BEARINGS, COLUMNS, DOWN, LEFT, LEVELS, LIVE, NOTICE,
                  OVER, READY, RIGHT, ROWS, SHOW, TURNS, UP, Game, Rules)
from gamemenu import (DRILLS, EXTENDED, HOW_EXTENDED, ORIGINAL,
                      THE_ORIGINAL, choices)
from original import (SPEED_OPTION, OriginalFirst, lessons, newer,
                      or_original)
from picture import Water
from shell import LEARN, ON_OFF, QUIZ, VOLUMES, Shell, plural

ARROWS = {pygame.K_UP: UP, pygame.K_DOWN: DOWN, pygame.K_LEFT: LEFT,
          pygame.K_RIGHT: RIGHT}
PING = pygame.K_f, pygame.K_p          # the left hand is free for the first one
MIDDLE = (COLUMNS - 1) / 2               # for left and right of the water
EVEN_TIMES = ("60", "120", "180", "300")

HELP = [
    "You steer a ship over 10 by 8 squares of water. A target hides below. "
    "Nobody can see it. Find it with sonar, and drop a marker on it to tag "
    "it. Then a new target comes. This is make-believe sonar, made for fun.",
    "Press the Space bar to start. Steer with the arrow keys. Up is north, "
    "right is east. Each step chugs. The note is higher farther north, and "
    "you hear the ship on the left or right where it is on the water.",
    "Passive sonar knocks by itself. The nearer the target, the higher and "
    "quicker the knocks. It does not tell the direction. T turns it off and "
    "on.",
    "Press F, for find, for active sonar. The echo tells the direction. A "
    "rising sound means north and a falling one south. Left is west, right is "
    "east. A level sound is straight west or east.",
    "After the echo, count the bells. One bell means near. On standard, each "
    "bell is 3 steps. The sonar needs 2 seconds to charge again. The target "
    "may hear your ping and change its mind about where to go.",
    "Tap the Space bar to drop a marker right below you. Or hold it, press "
    "arrow keys to aim up to 2 steps away, and let go. The marker needs time "
    "to sink, and it reaches one square around it. So think about where the "
    "target will be.",
    "A thump means the marker found nothing. A rattle after it means the "
    "target was within 3 squares of it. You have 20 markers and 3 minutes.",
    "The target sends pulses at your ship. You notice them within 4 squares: "
    "an alarm, then a buzz each half second. It is higher when the pulse is "
    "north of you, and on the side it comes from. A pulse goes straight "
    "through where you were. Move out of its way. Three hits end the game.",
    "To ask: G for the last echo, S for score and time, A for markers left, E "
    "for the hull, W for where you are, D for incoming pulses. Backspace or "
    "Grave, the key above Tab, says the last message again.",
    "In a rescue you look for lost survey drones and drop beacons. Nothing "
    "attacks you. Escape stops the game and opens the game menu. F1 tells "
    "you what to do now. Press it again for the full help.",
]
GUIDE = [
    "Start with Learn the sounds. Learn the eight echoes first.",
    "In Target standing still, press F, listen, and go that way. When you "
    "hear one bell, ping again until the direction changes behind you. Then "
    "drop a marker.",
    "In Directions only, the echo has no bells. Take a ping, move to the "
    "side, and take another. The place where both point is the target.",
    "In Distance only there is no ping. Move, and listen to whether the "
    "knocks get quicker or slower.",
    "In Marker timing you can hear and see the target move. Hold Space, aim "
    "where it is going, and let go.",
    "In Dodging, only pulses come. Move out of their way. Hits do no harm.",
    "Moving target puts it all together, with no clock and no pulses.",
]


class App(OriginalFirst, Shell):
    NAME = "LED Sub Chase"
    VERSION = "1.6.0"                    # keep the same as pyproject.toml
    CHANNELS = {
        "danger": "Danger volume", "sonar": "Echo volume",
        "passive": "Passive sonar volume", "ship": "Ship volume",
        "marker": "Marker volume", "target": "Echo volume",
        "clock": "Clock volume", "arcade": "Score volume"}
    ALWAYS = ("arcade",)       # what the original sounds like
    VOLUME_LINES = ("Danger volume", "Echo volume", "Passive sonar volume",
                    "Marker volume", "Ship volume", "Clock volume",
                    "Score volume")
    HANDHELD = handheld.Handheld
    GAMES = {
        ORIGINAL: (THE_ORIGINAL,),
        EXTENDED: ("Standard search", "Challenge search",
                   "Rescue the drones", "Custom search")}
    GAME_OPTIONS = {
        ORIGINAL: [*SPEED_OPTION, *handheld.OPTIONS],
        EXTENDED: ["Difficulty", "Seconds to play", "Markers",
                   "Incoming pulses", DRILLS]}
    AGAIN = ("Start this game again",)
    OPTIONS = {
        **choices(GAMES), **SPEED_OPTION,
        **handheld.OPTIONS,
        "Difficulty": (tuple(LEVELS), "standard"),
        "Seconds to play": (EVEN_TIMES, "180"),
        "Markers": (("10", "20", "30"), "20"),
        "Incoming pulses": (ON_OFF, "on"),
        "Danger volume": (VOLUMES, "100"),
        "Echo volume": (VOLUMES, "100"),
        "Passive sonar volume": (VOLUMES, "60"),
        "Marker volume": (VOLUMES, "80"),
        "Ship volume": (VOLUMES, "60"),
        "Clock volume": (VOLUMES, "40"),
        "Score volume": (VOLUMES, "80")}
    PAGES = {
        DRILLS: [
            "Target standing still", "Directions only", "Distance only",
            "Marker timing", "Dodging", "Moving target", "Practice guide"],
        "Help": [
            LEARN, QUIZ, "How to play", HOW_EXTENDED,
            "Full help page", "About"],
        "Game menu": ["Go on with the game", "Start this game again",
                      "Settings", "Help", "Leave the game"]}
    TEXTS = {
        "How to play": handheld.HELP, HOW_EXTENDED: HELP,
        "Practice guide": GUIDE,
        "About": [f"{NAME}, version {VERSION}. It plays like Mattel "
                  "Electronics Sub Chase of 1978, made again from its "
                  "manual and a video, and has newer searches too. It is "
                  "fan-made and is not connected with its makers. The "
                  "source code is at github.com/krperry/led-sub-chase."]}
    RECORDS = {
        **handheld.RECORDS,
        "standard": "Standard search: {} points",
        "challenge": "Challenge search: {} points",
        "rescue": "Rescue: {} points"}
    HINT = ("Arrows: steer   F: ping   Space: drop, hold to aim   G: last "
            "echo   F1: help   Esc: menu")
    game: Game | None

    def __init__(self, **more):
        self.held: list[int] = []        # arrow keys that are down
        self.later: list[list] = []      # [seconds left, what to play]
        self.record = ""
        self.restart = (Rules(), "", "")
        super().__init__(panel=Water, **more)

    # ---- starting --------------------------------------------------------
    def newer_actions(self):
        c = self.chosen

        def practice(words, level="easy", pulses=False, **rules):
            return lambda: self.start(Rules(
                level, endless=True, pulses=pulses, **rules), words)
        return {
            "Standard search": lambda: self.start(
                Rules(), "Standard search. ", "standard"),
            "Challenge search": lambda: self.start(
                Rules("challenging"), "Challenge search. ", "challenge"),
            "Rescue the drones": lambda: self.start(
                Rules("easy", rescue=True), "Find the lost drones. ",
                "rescue"),
            "Custom search": lambda: self.start(Rules(
                c["Difficulty"], float(c["Seconds to play"]),
                int(c["Markers"]), pulses=c["Incoming pulses"] == "on"),
                "Custom search. "),
            "Target standing still": practice(
                "Target standing still. ", still=True),
            "Directions only": practice(
                "Directions only. ", still=True, ranges=False),
            "Distance only": practice(
                "Distance only. ", still=True, ping=False),
            "Marker timing": practice("Marker timing. ", shown=True),
            "Dodging": practice(
                "Dodging. ", "challenging", True, target=False),
            "Moving target": practice("Moving target. "),
            "Start this game again": lambda: self.start(*self.restart)}

    @newer
    def start(self, rules, words="", record="", seed=None):
        self.restart = (rules, words, record)
        self.record, self.later = record, []
        self.game = Game(rules, self.rng.randrange(10 ** 9) if seed is None
                         else seed)
        if not rules.target:                 # dodging: they come quickly
            self.game.pulse_wait = 2.0
        self.begin(f"{words}Press Space to start.")

    def try_newer(self):
        self.start(Rules(), seed=1)
        self.game.begin()

    # ---- keys ------------------------------------------------------------
    @or_original
    def game_key(self, key):
        g = self.game
        ask = {pygame.K_s: self.score_text, pygame.K_a: self.markers_text,
               pygame.K_e: self.hull_text, pygame.K_h: self.hull_text,
               pygame.K_w: self.place_text, pygame.K_l: self.place_text,
               pygame.K_g: self.contact_text, pygame.K_d: self.pulses_text,
               pygame.K_i: self.pulses_text}
        if key in ask:
            self.say(ask[key]())
        elif key == pygame.K_t:
            g.switch_passive()
            self.say("Passive sonar "
                     f"{'on' if g.passive_on else 'off'}.")
        elif g.state == OVER:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self.leave_game()
        elif g.state == READY:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self.be_quiet()
                g.begin()
            elif key in ARROWS or key in PING:
                self.play("ship", "not_now")
        elif key in ARROWS:
            if g.aim is not None:
                g.move_aim(ARROWS[key])
            else:
                if key not in self.held:
                    self.held.append(key)
                g.hold(ARROWS[key])
        elif key == pygame.K_SPACE:
            g.take_aim()
        elif key in PING:
            g.ping()
        self.show_events()

    @or_original
    def game_key_up(self, key):
        if key in self.held:
            self.held.remove(key)
            self.game.hold(ARROWS[self.held[-1]] if self.held else None)
        elif key == pygame.K_SPACE:
            self.game.drop()
        self.show_events()

    @or_original
    def let_go(self):
        """A marker that was being aimed stays on the ship."""
        self.held = []
        if self.game:
            self.game.held = self.game.tapped = self.game.aim = None

    # ---- time ------------------------------------------------------------
    @or_original
    def busy(self):
        return self.game is not None and self.game.state in (LIVE, SHOW)

    @or_original
    def advance(self, seconds):
        for item in list(self.later):
            item[0] -= seconds
            if item[0] <= 0:
                self.later.remove(item)
                self.play(*item[1])
        self.game.update(seconds)
        self.show_events()

    # ---- what happened ---------------------------------------------------
    @or_original
    def show_events(self):
        for kind, *details in self.game.take_events() if self.game else ():
            getattr(self, "on_" + kind.replace(" ", "_"))(*details)

    def on_start(self):
        self.message = "The search is on."
        self.play("arcade", "start")

    def on_step(self, place):
        self.play("ship", "step", place[1], side=place[0] - MIDDLE,
                  reach=MIDDLE)

    def on_edge(self):
        self.play("ship", "edge")

    def on_ping(self):
        self.play("sonar", "ping")

    def on_not_charged(self):
        self.play("ship", "not_charged")

    def on_echo(self, bearing, band):
        """A direction, then one bell for each step of the range."""
        if bearing is None:
            self.play("sonar", "below")
        else:
            east, north = TURNS[bearing]
            self.play("sonar", "echo", north, side=east, reach=1)
        if band:
            self.later.append([0.5, ("sonar", "pips", band)])

    def on_passive(self, band):
        self.play("passive", "passive", band)

    def on_target_moves(self, place):
        ship = self.game.ship
        self.play("target", "target", place[1] - ship[1],
                  side=place[0] - ship[0], reach=COLUMNS - 1)

    def on_aim(self, aim):
        self.play("marker", "aim", aim[1], side=aim[0], reach=3)

    def on_empty(self):
        self.play("ship", "not_now")

    def on_drop(self, place):
        self.play("marker", "drop")

    def on_sink(self, deep):
        self.play("marker", "sink", deep)

    def on_miss(self, close):
        self.play("marker", "miss", close)

    def on_tag(self, direct, points):
        self.later = []
        self.play("marker", "tag", direct)
        what = "Drone found" if self.game.rules.rescue else "Target tagged"
        how = ", right in the middle" if direct else ""
        self.announce(0.7, f"{what}{how}! " + (
            "" if self.game.rules.endless else f"{points} points."))

    def on_pulse(self, place, new):
        ship = self.game.ship
        self.play("danger", "alarm" if new else "incoming",
                  place[1] - ship[1], side=place[0] - ship[0], reach=NOTICE)

    def on_pulse_gone(self):
        self.play("danger", "passed")

    def on_hit(self, hull):
        self.later = []
        self.play("danger", "hit")
        self.announce(0.6, "A pulse hit the ship. " + (
            "" if self.game.rules.endless else self.hull_text()))

    def on_new_target(self):
        self.play("arcade", "new_target")

    def on_go_on(self): ...

    def on_time(self, left):
        self.play("clock", "time_left")

    def on_game_over(self, why):
        self.later = []
        self.play("arcade", "over")
        g = self.game
        reason = {"time": "Time is up.", "hull": "Your hull is gone.",
                  "markers": f"You used all your {self.markers_name}s."}[why]
        extra = (self.keep_record(self.record, g.score) if self.record
                 else "")
        self.announce(1.1, f"Game over. {reason} {self.found_text()} "
                      f"{g.score} points.{extra} Press Enter for the menu.",
                      needed=True)

    # ---- words -----------------------------------------------------------
    @property
    def markers_name(self):
        return "beacon" if self.game.rules.rescue else "marker"

    def found_text(self):
        g = self.game
        if g.rules.rescue:
            return f"{plural(g.found, 'drone')} found."
        return f"{plural(g.found, 'target')} tagged."

    def score_text(self):
        g = self.game
        if g.rules.endless:
            return self.found_text()
        minutes, seconds = divmod(int(g.clock + 0.99), 60)
        left = [plural(minutes, "minute")] if minutes else []
        if seconds or not minutes:
            left.append(plural(seconds, "second"))
        return (f"{g.score} points, {self.found_text()} "
                f"{' '.join(left)} left.")

    def markers_text(self):
        if self.game.rules.endless:
            return "In practice you never run out."
        return f"{plural(self.game.markers, self.markers_name)} left."

    def hull_text(self):
        g = self.game
        if g.rules.endless or g.rules.rescue:
            return "Nothing can harm the ship here."
        return f"Hull {g.hull} of {g.rules.hull}."

    def place_text(self):
        x, y = self.game.ship
        return (f"Column {x + 1} of {COLUMNS} from the west, row {y + 1} of "
                f"{ROWS} from the south.")

    def contact_text(self):
        """Only what the echo said, and how old it is."""
        g, contact = self.game, self.game.contact
        if not contact:
            return "No echo yet."
        if contact.bearing is None:
            text = "Right below"
        else:
            text = BEARINGS[contact.bearing].capitalize()
        if contact.band and contact.bearing is not None:
            low, high = g.band_steps(contact.band)
            text += f", {max(1, low)} to {high} steps"
        text += f", {plural(int(contact.age), 'second')} ago"
        if contact.place != g.ship:
            x, y = contact.place
            text += f", from column {x + 1}, row {y + 1}"
        return text + "."

    def way_text(self, place):
        dx, dy = (place[i] - self.game.ship[i] for i in (0, 1))
        parts = [f"{abs(dy)} {'north' if dy > 0 else 'south'}"] if dy else []
        if dx:
            parts.append(f"{abs(dx)} {'east' if dx > 0 else 'west'}")
        return ", ".join(parts) or "right here"

    def pulses_text(self):
        places = self.game.noticed_pulses
        if not places:
            return "No pulses near."
        return "Pulse: " + ". Pulse: ".join(map(self.way_text, places)) + "."

    @or_original
    def go_on_text(self):
        return ("Press Enter for the menu." if self.game.state == OVER
                else "Press Space to start.")

    @or_original
    def score_line(self):
        g = self.game
        if g.rules.endless:
            return self.found_text()
        line = f"{self.score_text()}   {self.markers_text()}"
        return line if g.rules.rescue else f"{line}   {self.hull_text()}"

    @or_original
    def prompt(self):
        g = self.game
        if g.state == OVER:
            return "Enter: menu"
        if g.state == READY:
            return "Space: start"
        if g.aim is not None:
            return "Arrows: aim   Let go of Space: drop"
        return "Get out of its way!" if g.noticed_pulses else ""

    @or_original
    def what_to_do(self):
        g = self.game
        if g.state == OVER:
            return "The game is over. Press Enter for the menu."
        if g.state == READY:
            return "Press the Space bar to start."
        ping = ("Press F and listen where the echo comes from. "
                if g.rules.ping else "")
        return (f"{ping}Steer with the arrow keys. When you are near, tap "
                "the Space bar to drop a marker, or hold it and aim with "
                "the arrow keys.")

    # ---- the sound lessons -----------------------------------------------
    @lessons
    def learn_items(self):
        """Every sound: its name, channel, maker, details and side."""
        items = [(f"Echo from the {name}", "sonar", "echo", (north,),
                  (east, 1)) for name, (east, north) in zip(BEARINGS, TURNS)]
        items += [("Echo from right below", "sonar", "below", (), 0)]
        items += [(f"Range, {plural(n, 'bell')}"
                   + (": nearest" if n == 1 else ""), "sonar", "pips", (n,),
                   0) for n in (1, 2, 3, 4)]
        items += [(f"Passive sonar, {words}", "passive", "passive", (band,),
                   0) for band, words in enumerate((
                       "0 or 1 steps away", "2 or 3 steps", "4 or 5 steps",
                       "6 or 7 steps", "8 or more steps"))]
        items += [
            ("Your ping goes out", "sonar", "ping", (), 0),
            ("The sonar is still charging", "ship", "not_charged", (), 0),
            ("The ship in the southmost row", "ship", "step", (0,), 0),
            ("The ship in the northmost row", "ship", "step", (ROWS - 1,),
             0),
            ("The ship far in the west", "ship", "step", (3,),
             (-MIDDLE, MIDDLE)),
            ("The ship far in the east", "ship", "step", (3,),
             (MIDDLE, MIDDLE)),
            ("The edge of the water", "ship", "edge", (), 0),
            ("Aiming one step north", "marker", "aim", (1,), 0),
            ("Aiming one step south", "marker", "aim", (-1,), 0),
            ("A marker drops", "marker", "drop", (), 0),
            ("A marker starts to sink", "marker", "sink", (1,), 0),
            ("A marker is nearly there", "marker", "sink", (4,), 0),
            ("Nothing there", "marker", "miss", (False,), 0),
            ("Nothing there, but close", "marker", "miss", (True,), 0),
            ("Target tagged", "marker", "tag", (False,), 0),
            ("Target tagged in the middle", "marker", "tag", (True,), 0),
            ("A pulse is coming, from the north", "danger", "alarm", (3,),
             0),
            ("A pulse is coming, from the south", "danger", "alarm", (-3,),
             0),
            ("A pulse 2 steps to the west", "danger", "incoming", (0,),
             (-2, NOTICE)),
            ("A pulse 2 steps to the east", "danger", "incoming", (0,),
             (2, NOTICE)),
            ("The pulse is gone", "danger", "passed", (), 0),
            ("The ship is hit", "danger", "hit", (), 0),
            ("The target you can hear, in marker timing", "target",
             "target", (2,), 0),
            ("A new target", "arcade", "new_target", (), 0),
            ("The clock: 30 and 10 seconds left, and the last 5", "clock",
             "time_left", (), 0),
            ("The search starts", "arcade", "start", (), 0),
            ("The game is over", "arcade", "over", (), 0)]
        return items

    # ---- picture ---------------------------------------------------------
    @or_original
    def board_view(self):
        g = self.game
        contact = g.contact and (g.contact.bearing, g.contact.band,
                                 g.contact.place, int(g.contact.age))
        return (g.state, g.ship, g.facing, g.aim, g.score, g.markers, g.hull,
                int(g.clock + 0.99), contact, g.recharge > 0, g.passive_on,
                g.passive_band, tuple(g.noticed_pulses), g.seen_target,
                tuple((m.place, int(m.left * 15)) for m in g.sinking))

    @or_original
    def draw_board(self, surface):
        self.panel.draw(surface, self.game)


if __name__ == "__main__":
    shell.main(App)
