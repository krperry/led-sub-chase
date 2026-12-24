"""The rules of LED Sub Chase, with no window, sound or real clock."""
import random

import pytest
from helpers import ROOT                                       # noqa: F401

from engine import TICK
from game import (APART, BEARINGS, COLUMNS, DOWN, ECHO, LEFT, LEVELS, LIVE,
                  NOTICE, OVER, PASSIVE, PULSE_STEP, READY, RECHARGE, RIGHT,
                  ROWS, SHOW, STEP, TURNS, UP, Game, Pulse, Rules, bearing_to,
                  steps, toward)


def sea(target=(8, 6), **rules):
    """A search that has started, with a target that stays put."""
    game = Game(Rules(**{"still": True, "pulses": False, **rules}), 7)
    game._target = target
    game.begin()
    game.take_events()
    return game


def kinds(game):
    return [event[0] for event in game.take_events()]


# ---- directions and distances --------------------------------------------
def test_the_eight_directions():
    for number, (dx, dy) in enumerate(TURNS):
        assert bearing_to((4, 4), (4 + dx * 3, 4 + dy * 3)) == number
    assert bearing_to((4, 4), (4, 4)) is None
    assert BEARINGS[bearing_to((0, 0), (9, 1))] == "east"
    assert BEARINGS[bearing_to((0, 0), (9, 5))] == "north east"
    assert BEARINGS[bearing_to((5, 7), (4, 0))] == "south"


def test_distance_counts_diagonal_steps_as_one():
    assert steps((0, 0), (3, 3)) == 3 and steps((2, 5), (9, 4)) == 7


@pytest.mark.parametrize("level", LEVELS)
def test_a_range_reading_always_holds_the_real_distance(level):
    game = sea(level=level)
    for x in range(COLUMNS):
        for y in range(ROWS):
            game._target = (x, y)
            low, high = game.band_steps(game.band())
            assert low <= steps(game.ship, (x, y)) <= high


def test_harder_levels_have_rougher_sonar():
    assert [LEVELS[n].width for n in ("easy", "standard", "challenging")] \
        == [2, 3, 4]


# ---- the ship ------------------------------------------------------------
def test_the_ship_steps_with_a_cooldown_and_stays_in_the_water():
    game = sea()
    game.hold(UP)
    game.hold(UP)
    assert game.ship == (4, 1)
    game.hold(None)
    game.update(STEP + TICK)             # the second tap was kept
    assert game.ship == (4, 2)
    for way, end in ((LEFT, (0, 2)), (DOWN, (0, 0)), (RIGHT, (9, 0)),
                     (UP, (9, 7))):
        game.hold(way)
        game.update(STEP * 12)
        assert game.ship == end and "edge" in kinds(game)


def test_nothing_moves_before_the_start():
    game = Game(Rules(), 1)
    game.hold(UP)
    game.ping()
    game.take_aim()
    game.update(10)
    assert game.state == READY and game.ship == (4, 0)
    assert game.clock == 180 and game.aim is None and not game.events


# ---- sonar ---------------------------------------------------------------
def test_the_echo_comes_later_and_tells_where_the_target_was():
    game = sea(target=(4, 7))
    game.ping()
    game._target = (9, 0)
    game.update(ECHO - 2 * TICK)
    assert game.contact is None
    game.update(3 * TICK)
    assert BEARINGS[game.contact.bearing] == "north"
    assert game.contact.band == 3 and game.contact.place == (4, 0)


def test_active_sonar_needs_to_charge():
    game = sea()
    game.ping()
    game.update(1)
    game.take_events()
    game.ping()
    assert kinds(game) == ["not charged"]
    game.update(RECHARGE)
    game.take_events()
    game.ping()
    assert kinds(game) == ["ping"]


def test_an_old_contact_ages_and_does_not_follow_the_target():
    game = sea()
    game.ping()
    game.update(1)
    old = game.contact
    game._target = (0, 0)
    game.update(5)
    assert game.contact is old and old.age == pytest.approx(6, abs=0.05)


def test_passive_sonar_is_quicker_when_nearer_and_can_be_off():
    counts = []
    for target in ((4, 7), (4, 4), (4, 1)):
        game = sea(target=target)
        game.update(6)
        counts.append(kinds(game).count("passive"))
        game.switch_passive()
        game.update(6)
        assert "passive" not in kinds(game) and game.passive_band is None
    assert counts[0] < counts[1] < counts[2]
    waits = [wait for _, wait in PASSIVE]
    assert waits == sorted(waits)


def test_practice_can_leave_out_parts_of_the_sonar():
    game = sea(ranges=False)
    game.ping()
    game.update(1)
    assert game.contact.band == 0
    game = sea(ping=False)
    game.ping()
    game.update(1)
    assert game.contact is None


def test_the_hidden_place_is_never_told():
    """No event and no public value may hold the target's place."""
    game = Game(Rules(), 5)
    game.begin()
    dice = random.Random(1)
    for _ in range(4000):
        if dice.random() < 0.01:
            game.ping()
        game.update(TICK)
        assert game.seen_target is None
        for event in game.take_events():
            assert event[0] != "target moves"
            if event[0] == "pulse":
                assert steps(event[1], game.ship) <= NOTICE
        for name, value in vars(game).items():
            if not name.startswith("_") and name not in (
                    "ship", "pulses", "contact"):
                assert value is not game._target, name


def test_equal_readings_look_and_sound_the_same():
    """Two targets with the same reading give exactly the same events."""
    logs = []
    for target in ((4, 5), (5, 6)):
        game = sea(target=target)
        game.passive_on = False
        game.ping()
        game.update(3)
        logs.append(game.take_events())
    assert logs[0] == logs[1]


# ---- markers -------------------------------------------------------------
def drop(game, *ways):
    game.take_aim()
    for way in ways:
        game.move_aim(way)
    game.drop()


def test_a_marker_sinks_then_reaches_one_square_around():
    for target, found, points in (((4, 0), 1, 200), ((5, 1), 1, 100),
                                  ((6, 0), 0, 0)):
        game = sea(target=target)
        drop(game)
        assert game.markers == 19 and game.found == 0
        game.update(LEVELS["standard"].sink - 2 * TICK)
        assert game.found == 0
        game.update(4 * TICK)
        assert (game.found, game.score) == (found, points)


def test_aiming_goes_two_steps_and_not_out_of_the_water():
    game = sea()
    game.take_aim()
    for _ in range(4):
        game.move_aim(UP)
    assert game.aim == (0, 2)
    game.move_aim(DOWN)
    game.move_aim(DOWN)
    game.move_aim(DOWN)
    assert game.aim == (0, 0)
    before = game.ship
    game.hold(UP)
    game.update(1)
    assert game.ship == before
    game.move_aim(LEFT)
    game.drop()
    assert game.sinking[0].place == (3, 0)


def test_a_close_miss_is_told_apart():
    for target, close in (((4, 3), True), ((4, 5), False)):
        game = sea(target=target)
        drop(game)
        game.update(2)
        assert ("miss", close) in game.events


def test_the_target_moves_before_a_marker_arrives():
    """Both at the same step: only where the target ends up counts."""
    game = sea(target=(6, 0), still=False)
    game._goal, game._patrol_wait = (0, 0), 0.5
    drop(game)
    game.sinking[0].left = 0.5
    game.update(0.5)
    assert game.found == 1


def test_no_markers_left_ends_the_game_after_the_last_one_lands():
    game = sea(markers=1)
    drop(game)
    game.update(1)
    assert game.state == LIVE
    game.take_aim()
    assert game.aim is None
    game.update(1)
    assert game.state == OVER and game.why == "markers"


def test_a_new_target_starts_far_away():
    for seed in range(40):
        game = Game(Rules(pulses=False, still=True), seed)
        game.begin()
        assert steps(game._target, game.ship) >= APART
        game.ship = (5, 4)
        game._target = (5, 4)
        drop(game)
        game.update(1.5)
        assert game.state == SHOW
        game.update(3)
        assert game.state == LIVE and game.contact is None
        far = max(steps((x, y), (5, 4)) for x in (0, 9) for y in (0, 7))
        assert min(APART, far) <= steps(game._target, game.ship)


# ---- pulses --------------------------------------------------------------
def with_pulse(place, aim):
    game = sea()
    game.pulses = [Pulse(place, aim, toward(place, aim))]
    return game


def test_a_pulse_hits_a_ship_that_stays():
    game = with_pulse((4, 6), (4, 0))
    game.update(PULSE_STEP * 6 + TICK)
    assert game.hull == 2 and game.state == SHOW
    assert game.pulses == []


def test_a_pulse_misses_a_ship_that_moves_aside():
    game = with_pulse((4, 6), (4, 0))
    game.update(1)
    game.hold(LEFT)
    game.hold(None)
    game.update(5)
    assert game.hull == 3 and "pulse gone" in kinds(game)


def test_steering_into_a_pulse_hurts():
    game = with_pulse((4, 1), (4, 1))
    game.hold(UP)
    assert game.hull == 2


def test_pulses_are_noticed_only_when_near():
    game = with_pulse((4, 7), (4, 0))
    game.update(PULSE_STEP * 2 + TICK)
    assert game.noticed_pulses == [] and "pulse" not in kinds(game)
    game.update(PULSE_STEP)
    assert game.noticed_pulses == [(4, 4)]
    assert ("pulse", (4, 4), True) in game.events


def test_three_hits_end_the_game():
    game = sea()
    for hull in (2, 1, 0):
        game.pulses = [Pulse((4, 1), (4, 0), DOWN, TICK)]
        game.update(TICK)
        assert game.hull == hull
        game.update(3)
    assert game.state == OVER and game.why == "hull"


def test_a_rescue_has_no_pulses():
    game = Game(Rules(rescue=True), 3)
    game.begin()
    game.update(100)
    assert game.hull == 3 and not game.pulses


# ---- time ----------------------------------------------------------------
def test_the_clock_ends_the_game_with_warnings():
    game = sea(seconds=12)
    game.update(12.1)
    told = [e[1] for e in game.take_events() if e[0] == "time"]
    assert told == [10, 5, 4, 3, 2, 1]
    assert game.state == OVER and game.why == "time"


def test_harder_targets_move_more():
    moves = []
    for level in ("easy", "standard", "challenging"):
        game = Game(Rules(level, shown=True, pulses=False), 3)
        game.begin()
        game.update(30)
        moves.append(kinds(game).count("target moves"))
    assert moves == sorted(moves) and moves[0] < moves[2]


def test_the_same_presses_give_the_same_game_at_any_frame_rate():
    def play(seed, step):
        game, log, dice = Game(Rules(), seed), [], random.Random(seed)
        game.begin()
        for _ in range(150):
            act = dice.randrange(5)
            if act < 3:
                game.hold(dice.choice((UP, DOWN, LEFT, RIGHT)))
                game.hold(None)
            elif act == 3:
                game.ping()
            else:
                drop(game, dice.choice((UP, LEFT)))
            for _ in range(round(0.4 / step)):
                game.update(step)
            log += game.take_events()
        return log, game.ship, game._target, game.clock
    assert play(4, 0.01) == play(4, 0.05) == play(4, 0.002)
    assert play(4, 0.01) != play(5, 0.01)
