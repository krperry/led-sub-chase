# Architecture

The design follows LED Baseball: a few flat files, with the rules apart from
everything else.

| File | Job | Knows about |
|---|---|---|
| `engine.py` | equal steps of time, and the list of events | nothing else |
| `classic.py` | rules of the original | `engine.py` |
| `original.py` | starts the original or an extended game, and what all originals share | `shell.py` |
| `handheld.py` | keys, words and sounds of the original | `classic.py`, `original.py` |
| `game.py` | rules of the extended games | `engine.py` |
| `waves.py` | tools for making sounds | nothing else |
| `sounds.py` | this game's sounds | `waves.py` |
| `panel.py` | lights, digits, menus and captions | nothing else |
| `picture.py` | the pictures of all kinds | `classic.py`, `game.py`, `panel.py` |
| `gamemenu.py` | the main menu: games and options by type | nothing else |
| `shell.py` | menus, speech, settings, sound channels, main loop | `sounds.py`, `panel.py` |
| `together.py` | what the game shares with the pack: settings, reports, updates |
| `crashlog.py`, `speech.py`, `dialog.py`, `updates.py` | the log, safe speech, questions with buttons, new versions |
| `main.py` | this game's keys, words, menus and use of sounds | all of them |

`engine.py`, `waves.py`, `panel.py` and `shell.py` are the same in LED
Basketball, LED Sub Chase, LED Tank Battle, LED Bowling and LED Auto Race.
Each game has its own copy, so each stands alone.

## The original and the extended games

Play starts the game chosen in the main menu, which is the original at first.
`gamemenu.py` makes that menu, and it is the same in all games that have it.
While the original is played, `App.original` is a `Handheld`. Methods of `App`
marked `or_original` pass their work to it. Menus, settings, speech and sound
are shared. `original.py` is the same in all games that have it.

The channels in `App.ALWAYS` are the sounds of the handheld. The
option Game sounds turns them off. All other channels are for blind players
and have their own option.

The rest of this page is about the extended games.

## The game's state

    ready -> live -> show -> live
               |       |
               +-------+---> over

- `ready` waits for the player.
- `live` is the search.
- `show` is a pause of 2.4 seconds after a target is tagged or the ship is
  hit. Nothing moves, so there is time to hear the result.

`Rules` holds everything a kind of game may change, and `Level` holds a
difficulty. All times and distances are at the top of `game.py`.

## One step of time

The order settles anything that happens at once:

1. The ship steps.
2. The target steps.
3. Pulses move, and hit the ship if they reach it.
4. Markers sink, and find the target if it is there now.
5. Echoes arrive and passive sonar knocks.
6. The clock runs.

So a target that steps away as the marker arrives is safe. One that steps into
its reach is tagged.

## Keeping the secret

The target's place is `_target`. Only the rules use it. Nothing in an event or
a reading holds it. `seen_target` gives it out in Marker timing only.

Pulses start at the target, so one that could be seen at once would give the
place away. They are therefore noticed only within 4 squares of the ship. The
picture and the sounds use the same list, `noticed_pulses`.

Three tests guard this. One looks for the place in every event. One moves the
target and checks that the picture and the words stay the same. One checks
that two places with the same reading give the same events.

## Readings

- The direction is the angle to the target, rounded to an eighth of a turn.
- The distance is the larger of the steps across and the steps up, divided by
  the width for the difficulty and rounded up. That is the number of bells.
- An echo tells where the target was when the ping was sent. It arrives half a
  second later.
- Passive sonar measures at each knock.

## The target

It picks a random square, goes there one step at a time, diagonally if it can,
and picks another. Half of all pings make it pick again at once. Everything
random comes from one seed.

## The sounds of an echo

`TURNS` gives each direction as east and north. North chooses a rising,
falling or level sound, and east chooses the side. The bells come half a
second later on the same channel.

## Time

`update(seconds)` cuts time into steps of a hundredth of a second and calls
`tick()` for each. The rules never look at a clock, a key or a sound device.
So the same presses at the same steps with the same seed always give the same
game. A test plays one game at several frame rates and compares them.

The main loop uses `time.perf_counter`, runs several hundred times a second,
and never catches up by more than a tenth of a second. The picture is drawn at
most 60 times a second, and only when something has changed.

## Events

The rules add to `events` when something happens. `main.py` reads them after
each step. Events make sounds and words, and never change the rules. A test
plays the same game with sounds on, in mono and off, and checks that nothing
differs.

## Sound

Each kind of sound has its own channel. A new sound takes the place of the old
one in its channel, and nothing is ever queued, so no sound comes late. The
mixer's buffer is 256 samples, about 6 thousandths of a second. The delay of a
real sound card has not been measured.

`play(..., side=)` places a sound. In stereo that is a place between the ears.
In mono, `with_ticks()` adds ticks that can be counted.

If the sound device does not open, the game says so, goes on in silence and
offers to try again.

## Speech

`make_speaker()` is LED Football's, using accessible_output2. `announce()`
waits until a result's sounds are over. Questions are answered at once, and
`duck` makes the game softer while they are.

## Stopping

Losing the window, Escape and F1 open the game menu. No time passes there, and
held keys are let go. Going on counts in for just over a second.

## Settings and high scores

`PAGES` lists the menu pages and `OPTIONS` lists every choice with its values
and default. Settings and high scores are two JSON files. They are written to
a new file which then replaces the old one. Values that make no sense are
ignored when they are read.

## The picture and the help page

The picture is made of lights, seven-segment digits and simple shapes. Each
kind of thing has its own shape as well as its own colour. `assets/help.html`
is made from README.md and ACCESSIBILITY.md by `make_help.py`.
