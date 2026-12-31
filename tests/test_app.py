"""Keys, sounds and words of LED Sub Chase."""
import random

import numpy as np
import pygame
import pytest
from helpers import heard, make_app, run_for

import main
import sounds
import waves
from game import LIVE, OVER, READY, SHOW, TURNS, Pulse, Rules, steps


@pytest.fixture
def app(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.start(Rules(still=True, pulses=False), seed=1)
    return app


def press(app, *keys):
    for key in keys:
        app.key(key)
        app.key_up(key)


def test_a_search_by_keyboard(app):
    assert "Press Space to start" in app.spoken[-1]
    press(app, pygame.K_UP)
    assert app.game.state == READY and heard(app, "not_now")
    press(app, pygame.K_SPACE)
    assert app.game.state == LIVE and not app.game.sinking
    press(app, pygame.K_UP)
    assert app.game.ship == (4, 1) and heard(app, "step")
    app.game._target = (6, 1)
    press(app, pygame.K_f)
    run_for(app, 1.1)
    assert heard(app, "echo") == [("sonar", "echo", 0)]
    assert heard(app, "pips") == [("sonar", "pips", 1)]
    app.key(pygame.K_SPACE)
    press(app, pygame.K_RIGHT, pygame.K_RIGHT)
    assert app.game.aim == (2, 0) and app.game.ship == (4, 1)
    app.key_up(pygame.K_SPACE)
    run_for(app, 1.5)
    assert len(heard(app, "sink")) == 4 and heard(app, "tag")
    run_for(app, 1)
    assert "Target tagged, right in the middle! 200 points." \
        == app.spoken[-1]
    run_for(app, 2)
    assert app.game.state == LIVE and heard(app, "new_target")


def test_stopping_keeps_the_marker_and_lets_go_of_keys(app):
    press(app, pygame.K_SPACE)
    app.key(pygame.K_LEFT)
    app.key(pygame.K_SPACE)
    app.handle(pygame.event.Event(pygame.WINDOWFOCUSLOST))
    assert app.game.aim is None and app.game.held is None
    app.key(pygame.K_ESCAPE)
    run_for(app, 1.5)
    app.key_up(pygame.K_SPACE)
    assert app.game.markers == 20 and not app.game.sinking


def test_asking_never_changes_the_game(app):
    g = app.game
    press(app, pygame.K_SPACE)
    g.score, g.found, g.clock, g.hull, g.markers = 300, 2, 61, 2, 7
    g.pulses = [Pulse((5, 2), (4, 0), (-1, -1), 9, True)]
    assert app.contact_text() == "No echo yet."
    g._target = (9, 7)
    press(app, pygame.K_f)
    run_for(app, 0.6)
    g.clock = 61
    for key, words in (
            (pygame.K_s, "300 points, 2 targets tagged. 1 minute 1 second"),
            (pygame.K_a, "7 markers left."), (pygame.K_e, "Hull 2 of 3."),
            (pygame.K_h, "Hull 2 of 3."),
            (pygame.K_w, "Column 5 of 10 from the west, row 1 of 8"),
            (pygame.K_l, "Column 5 of 10 from the west, row 1 of 8"),
            (pygame.K_g, "North east, 7 to 9 steps, 0 seconds ago."),
            (pygame.K_d, "Pulse: 2 north, 1 east."),
            (pygame.K_i, "Pulse: 2 north, 1 east.")):
        before = (g.state, g.ship, g.clock, g.ticks, g.markers)
        app.key(key)
        assert app.spoken[-1].startswith(words)
        assert (g.state, g.ship, g.clock, g.ticks, g.markers) == before
    g.ship = (0, 0)
    app.key(pygame.K_g)
    assert "from column 5, row 1" in app.spoken[-1]


def test_passive_sonar_can_be_switched(app):
    press(app, pygame.K_SPACE)
    run_for(app, 3)
    assert heard(app, "passive")
    press(app, pygame.K_t)
    assert app.spoken[-1] == "Passive sonar off."
    app.played.clear()
    run_for(app, 3)
    assert not heard(app, "passive")


# ---- sound tells what the picture tells ----------------------------------
def test_eight_echoes_differ_in_mono(app):
    app.chosen["Speakers"] = "mono"
    made = {pygame.sndarray.array(app.sound(
        "echo", north, side=east, reach=1)).tobytes()
        for east, north in TURNS}
    assert len(made) == 8


def test_echo_sides_in_stereo(app):
    west, east = (pygame.sndarray.array(app.sound(
        "echo", 0, side=side, reach=1)).astype(int) for side in (-1, 1))
    assert np.abs(west[:, 0]).sum() > 3 * np.abs(west[:, 1]).sum()
    assert np.abs(east[:, 1]).sum() > 3 * np.abs(east[:, 0]).sum()


def test_the_bells_and_the_lights_show_the_same_range(app):
    press(app, pygame.K_SPACE)
    for target, band in (((4, 2), 1), ((4, 5), 2), ((4, 7), 3)):
        app.game._target, app.game.recharge = target, 0
        app.played.clear()
        press(app, pygame.K_f)
        run_for(app, 1.1)
        assert heard(app, "pips")[0][2] == app.game.contact.band == band


def test_the_target_is_never_drawn_or_heard_in_a_search(app, monkeypatch):
    """Moving the target alone changes nothing that a player can notice."""
    press(app, pygame.K_SPACE)
    app.game.passive_on = False
    pictures, words = set(), set()
    for target in ((9, 7), (0, 7), (2, 5)):
        app.game._target = target
        app.drawn = None
        app.draw()
        pictures.add(pygame.image.tobytes(app.screen, "RGB"))
        words.add((app.contact_text(), app.what_to_do(), app.score_line(),
                   app.board_view()))
    assert len(pictures) == len(words) == 1


def test_a_pulse_is_the_most_urgent_sound(app):
    press(app, pygame.K_SPACE)
    app.game.pulses = [Pulse((4, 4), (4, 0), (0, -1), 0.02)]
    run_for(app, 0.03)
    assert heard(app, "alarm") == [("danger", "alarm", 3)]
    press(app, pygame.K_f, pygame.K_LEFT)
    assert app.channels["danger"].get_busy()
    run_for(app, 0.5)
    assert heard(app, "incoming") == [("danger", "incoming", 2)]


def search_by_ear(app, seconds):
    """Play using only what is heard: no positions and no speech."""
    notes = []
    really_play = app.play

    def listen(group, name, *details, **how):
        notes.append((name, details, how.get("side", 0)))
        really_play(group, name, *details, **how)
    app.play = listen
    ways = {(1, 0): pygame.K_RIGHT, (-1, 0): pygame.K_LEFT,
            (0, 1): pygame.K_UP, (0, -1): pygame.K_DOWN}
    heading, moves, wait, dodge = (0, 0), [], 0, 0
    press(app, pygame.K_SPACE)
    for _ in range(round(seconds * 100)):
        app.update(0.01)
        wait -= 1
        dodge -= 1
        new, notes[:] = list(notes), []
        for name, details, side in new:
            if name == "echo":
                heading = (side, details[0])
            elif name == "below":
                heading = (0, 0)
            elif name == "pips" and details[0] == 1:
                app.key(pygame.K_SPACE)
                for way in ((heading[0], 0), (0, heading[1])):
                    if way != (0, 0):
                        press(app, ways[way])
                app.key_up(pygame.K_SPACE)
            elif name == "pips":
                moves = [way for way in ((heading[0], 0), (0, heading[1]))
                         if way != (0, 0)] * 2
            elif name in ("alarm", "incoming") and dodge < 0:
                moves = [(0, 1), (0, 1)] if side else [(1, 0), (1, 0)]
                dodge = 100
        if moves and wait < 0:
            press(app, ways[moves.pop(0)])
            wait = 32
        elif not moves and wait < -20 and app.game.recharge <= 0:
            press(app, pygame.K_f)
            wait = 120
    return app.game


@pytest.mark.parametrize("speakers", ["stereo", "mono"])
def test_unseen_targets_can_be_found_by_ear_alone(tmp_path, speakers):
    found = 0
    for seed in range(4):
        app = make_app(tmp_path)
        app.chosen["Speakers"] = speakers
        app.welcoming = False
        app.draw = lambda: pytest.fail("no looking")
        app.start(Rules("easy"), seed=seed)
        found += search_by_ear(app, 60).found
    assert found >= 6


def test_sounds_and_speech_never_change_the_game(tmp_path):
    logs = []
    for choices in ({}, {"Speakers": "mono", "Announcements": "short"},
                    {"Sounds for blind players": "off"}):
        app = make_app(tmp_path)
        app.chosen.update(choices)
        app.welcoming, log, dice = False, [], random.Random(5)
        app.start(Rules(), seed=9)
        press(app, pygame.K_SPACE)
        for _ in range(800):
            press(app, dice.choice((pygame.K_UP, pygame.K_LEFT, pygame.K_p,
                                    pygame.K_RIGHT, pygame.K_DOWN,
                                    pygame.K_g)))
            run_for(app, 0.1)
            g = app.game
            if g.state == OVER:
                break
            log.append((g.state, g.ship, g._target, g.hull, g.clock))
        logs.append(log)
    assert logs[0] == logs[1] == logs[2] and len(logs[0]) > 100


# ---- words and pages -----------------------------------------------------
def test_the_end_of_a_game_and_the_high_score(app):
    app.start(Rules(), "", "standard", seed=4)
    press(app, pygame.K_SPACE)
    app.game.score, app.game.found, app.game.clock = 500, 3, 0.02
    run_for(app, 2)
    assert app.game.state == OVER
    assert ("Time is up. 3 targets tagged. 500 points. A new high score!"
            in app.spoken[-1])
    assert app.records == {"standard": 500}
    app.draw()
    press(app, pygame.K_RETURN)
    assert app.page == "Main menu"


def test_a_rescue_has_its_own_words(app):
    app.actions()["Rescue the drones"]()
    press(app, pygame.K_SPACE)
    app.game._target = app.game.ship
    press(app, pygame.K_SPACE)
    run_for(app, 2)
    assert "Drone found" in app.spoken[-1]
    press(app, pygame.K_a)
    assert app.spoken[-1] == "19 beacons left."
    assert app.game.state in (SHOW, LIVE)


ALL_GAMES = [*(name for names in main.App.GAMES.values()
               for name in names), *main.App.PAGES[main.DRILLS]]


def test_every_kind_of_game_starts_and_draws(app):
    for line in ALL_GAMES:
        if line in app.actions():
            app.leave_game()
            app.actions()[line]()
            assert app.page == "game", line
            press(app, pygame.K_SPACE)
            press(app, pygame.K_f)
            run_for(app, 3)
            app.draw()


def test_marker_timing_shows_and_sounds_the_target(app):
    app.actions()["Marker timing"]()
    press(app, pygame.K_SPACE)
    run_for(app, 8)
    assert heard(app, "target") and app.game.seen_target


def test_dodging_sends_pulses_from_many_places(app):
    app.actions()["Dodging"]()
    press(app, pygame.K_SPACE)
    run_for(app, 40)
    assert len(heard(app, "alarm")) >= 3 and app.game.state != OVER
    assert steps(app.game.ship, (4, 0)) == 0


def test_north_is_always_higher():
    def pitch(wave):
        part = np.abs(np.fft.rfft(wave))
        return np.argmax(part) / len(wave) * waves.RATE
    for maker in (sounds.incoming, sounds.aim, sounds.target):
        assert pitch(maker(2)) > pitch(maker(0)) > pitch(maker(-2))
    assert list(sounds.ROW_NOTES) == sorted(sounds.ROW_NOTES)
