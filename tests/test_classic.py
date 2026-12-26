"""The original Sub Chase, checked against its manual."""
import random

import pygame
import pytest
from helpers import heard, make_app, run_for

import handheld
import main
import shell
from classic import (BETWEEN, CHARGES, COLUMNS, DOWN, FAR, FAST, LEFT, LIVE,
                     OVER, READY, RIGHT, ROWS, SEA, SLOW, TORPEDO, UP, WAYS,
                     Original, Rules)
from gamemenu import TYPE
from original import SPEED


def hunting(sub=(0, 0), ship=(3, 1), **more):
    game = Original(Rules(**{"torpedoes": False, "moving": False, **more}))
    game.sub, game.ship = sub, ship
    game.begin()
    game.take_events()
    return game


def kinds(game):
    return [event[0] for event in game.take_events()]


@pytest.mark.parametrize("place", SEA)
def test_the_beeps_are_those_of_the_picture_in_the_manual(place):
    game = hunting(place, (3, 1))
    near = {3: "fast", 2: "slow", 4: "slow"}.get(place[0], "")
    assert game.near == near
    game.update(4)
    count = kinds(game).count("beep")
    assert count == pytest.approx(
        {"fast": 4 / FAST, "slow": 4 / SLOW, "": 0}[near], abs=1)


def test_two_rows_away_is_too_far_to_hear():
    assert hunting((3, 2), (3, 0)).near == ""


def test_points_go_down_with_each_try():
    for misses, points in ((0, 5), (1, 3), (2, 2), (3, 1), (7, 1)):
        game = hunting((0, 0))
        for _ in range(misses):
            game.fire()
        game.ship = game.sub
        game.fire()
        assert game.score == points and game.tries == 0
        assert abs(game.sub[0] - game.ship[0]) > 1      # a new one, far off


def test_the_game_ends_with_the_last_depth_charge():
    game = hunting()
    for _ in range(CHARGES - 1):
        game.fire()
    assert game.state == LIVE and game.charges == 1
    game.ship = game.sub
    game.fire()
    assert game.state == OVER and game.score == 1 and not game.was_hit


def test_the_submarine_moves_and_stays_in_the_sea():
    game, places = hunting(moving=True), set()
    for _ in range(300):
        game.update(1)
        places.add(game.sub)
    assert places <= set(SEA) and len(places) > 8


def test_a_torpedo_hits_a_ship_that_stays_in_its_row():
    game = hunting(torpedoes=True)
    game.dice.random = lambda: 0.0
    game.update(BETWEEN[1] + 2)
    assert game.state == OVER and game.was_hit


@pytest.mark.parametrize("way", (UP, DOWN))
def test_there_is_time_to_get_out_of_its_way(way):
    for column in range(COLUMNS):
        game = hunting(ship=(column, 1), torpedoes=True)
        game.dice.random = lambda: 0.0
        while not game.torpedo:
            game.update(0.01)
        assert abs(game.torpedo["x"] - column) >= FAR
        game.update(FAR * TORPEDO - 0.05)            # 0.4 s to react
        assert game.state == LIVE
        game.move(way)
        while game.torpedo:
            game.update(0.01)
        assert game.state == LIVE


def test_you_can_also_run_into_a_torpedo():
    game = hunting(ship=(3, 1))
    game.torpedo = {"way": 1, "x": 3, "y": 2, "long": 1, "wait": 9}
    game.move(UP)
    assert game.state == OVER


def test_the_same_presses_give_the_same_game():
    ends = []
    for size in (0.01, 0.1):
        game, dice = Original(seed=5), random.Random(5)
        game.begin()
        for turn in range(200):
            game.move(dice.choice(WAYS))
            if turn % 8 == 0:
                game.fire()
            for _ in range(round(0.3 / size)):
                game.update(size)
        ends.append((game.score, game.ship, game.sub, game.ticks))
    assert ends[0] == ends[1]


# ---- the app ---------------------------------------------------------------
@pytest.fixture
def app(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.start_original(seed=2)
    return app


def test_play_starts_the_original_unless_extended_is_chosen(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.key(pygame.K_RETURN)
    assert app.original and app.game.rules == Rules()
    app.leave_game()
    app.chosen[TYPE] = main.EXTENDED
    app.actions()["Play"]()
    assert app.original is None and app.HINT == main.App.HINT


def test_the_options(app):
    app.chosen.update({handheld.CHARGES: "15", handheld.TORPEDOES: "off",
                       handheld.MOVES: "off", SPEED: "half speed"})
    app.start_original()
    assert app.game.rules == Rules(15, False, False)
    app.key(pygame.K_SPACE)
    sub = app.game.sub
    run_for(app, 40, 0.05)
    assert app.game.sub == sub and not app.game.torpedo
    assert app.game.ticks == pytest.approx(2000, abs=5)


def test_asking_changes_nothing(app):
    app.key(pygame.K_SPACE)
    before = app.board_view()
    for near in ((3, 1), (2, 1), (0, 0)):
        app.game.sub = near
        for key in "sltbg":
            app.key(ord(key))
            assert app.spoken[-1].endswith(".")
    assert app.board_view() == before
    app.key(pygame.K_F1)
    assert "depth charge" in app.tip


def test_without_the_added_sounds_only_those_of_the_handheld_are_left(app):
    app.chosen[shell.INDICATORS] = "off"
    made, really = set(), app.sound
    app.sound = lambda name, *a, **k: made.add(name) or really(name, *a, **k)
    said, dice = len(app.spoken), random.Random(1)
    app.key(pygame.K_SPACE)
    while app.game.state != OVER:
        app.key(dice.choice(list(handheld.ARROWS)))
        if app.game.ship == app.game.sub or dice.random() < 0.05:
            app.key(pygame.K_SPACE)
        run_for(app, 0.4, 0.05)
    assert len(app.spoken) == said
    assert made == {"sonar_beep", "sinking", "miss_tune", "end_tune"}


def test_a_blind_player_can_hunt(tmp_path):
    """Sweep the sea, stop at fast beeps, and jump away from torpedoes."""
    points = []
    for seed in range(4):
        app = make_app(tmp_path)
        app.welcoming = False
        app.draw = lambda: pytest.fail("no looking")
        app.start_original(seed=seed)
        app.key(pygame.K_SPACE)
        row, way, dice = 1, pygame.K_RIGHT, random.Random(seed)
        while app.game.state != OVER:
            app.played.clear()
            for _ in range(8):
                run_for(app, 0.1)
                if any(sound[3] for sound in heard(app, "torpedo_runs")):
                    break
            beeps = len(heard(app, "sonar_beep"))
            if any(sound[3] for sound in heard(app, "torpedo_runs")):
                up = row < ROWS - 1
                row += 1 if up else -1
                app.key(pygame.K_UP if up else pygame.K_DOWN)
            elif beeps >= 3:
                app.key(pygame.K_SPACE)
                new = dice.choice([r for r in (row - 1, row + 1)
                                   if 0 <= r < ROWS])
                if app.game.state != OVER:
                    app.key(pygame.K_UP if new > row else pygame.K_DOWN)
                row = new
            else:
                app.played.clear()
                app.key(way)
                if heard(app, "no_way"):
                    way = (pygame.K_LEFT if way == pygame.K_RIGHT
                           else pygame.K_RIGHT)
        points.append(app.game.score)
    assert sum(points) >= 40


def test_the_end_and_the_high_score(app):
    app.key(pygame.K_SPACE)
    app.game.score, app.game.charges = 44, 1
    app.key(pygame.K_SPACE)
    run_for(app, 3)
    assert "44 points, 0 submarines sunk. A new high score!" in (
        app.spoken[-1])
    app.draw()
    app.key(pygame.K_RETURN)
    assert app.page == "Main menu" and app.records == {"original": 44}


def test_the_menu_stops_the_original(app):
    app.key(pygame.K_SPACE)
    app.key(pygame.K_ESCAPE)
    ticks = app.game.ticks
    run_for(app, 2)
    assert app.page == "Game menu" and app.game.ticks == ticks
    app.actions()[main.App.AGAIN[0]]()
    assert app.original and app.game.state == READY
    app.key(pygame.K_SPACE)
    for key in (pygame.K_LEFT, pygame.K_RIGHT):
        app.key(key)
    assert app.game.ship == (3, 1) and {LEFT, RIGHT} <= set(WAYS)


def test_every_lesson_plays(app):
    app.leave_game()
    app.open_page(shell.LEARN)
    for item in app.learn_items():
        app.play_item(item)
