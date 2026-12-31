# LED Sub Chase

Mattel's Sub Chase of 1978, made again for blind and sighted players. You can
play it entirely by ear. Sighted players get a screen made of lights. Both
play the same game by the same rules.

Nobody can see the submarine. The handheld told its place by beeps, and so
does this game.

Play starts the original. To play the newer games, set Game type in the main
menu to extended.

## Start

On Windows, download the installer from the [latest
release](https://github.com/krperry/led-sub-chase/releases/latest) and run it.
You do not need Python or an administrator password. The installer is not
signed, so Windows may warn about it.

To run from the source code instead, install [uv](https://docs.astral.sh/uv/)
and use:

    uv run main.py

It speaks through JAWS, NVDA or another running screen reader, and uses
Windows speech if there is none.

New to the game? Open Help, then Learn the sounds.
[ACCESSIBILITY.md](ACCESSIBILITY.md) teaches the whole game by ear.

## How to play

The sea has 7 columns and 3 rows. Your ship starts in the middle. Press Space
to start. Each press of an arrow is one step.

Your steps have a note for the row, low at the bottom and high at the top, and
you hear the column from left to right.

Silence means that the submarine is far away. Slow beeps mean that it is in
the column to your left or right. Fast beeps mean that it is in your column:
above you, below you, or right under your ship.

Space drops a depth charge under your ship. You have 30 for the whole game. A
hit on the first try is 5 points, on the second 3, on the third 2, and later
1. Then there is a new submarine.

The submarine moves about every 3 seconds. So when the beeps change, follow
it.

Watch out for torpedoes! They cross the sea from one side to the other and
hiss in the note of their row. If you hear quick high beeps, it is in your
row. Go up or down at once! If it hits you, the game is over.

To ask: S for the points and depth charges, W for your place, T for the
torpedo, B for the beeps, and G for everything.

| Key | What it does |
|---|---|
| Space bar | Start. Then drop a depth charge. |
| Arrows | One step for each press |
| S | Points and depth charges |
| W | Your place |
| B | What the beeps mean now |
| T | The torpedo |
| G | Everything about the game |
| Backspace, or Grave (`) | The last message again |
| F1 | What to do now. Press it again for the full help page. |
| Escape | Stop the game and open the game menu |

## Choose a game

The main menu has these lines, in this order:

1. **Play** starts the chosen game at once.
2. **Game type** is original or extended. Original is the game of the
   handheld. Extended has the newer games.
3. **Extended game** chooses one of the newer games. This line is there only
   when Game type is extended.
4. **Options** has the options of that type.
5. **High scores**, **Settings** and **Help** come last.

The game remembers what you chose, also the next time you start it.

## Options of the original

- **Speed:** regular, half speed, 50 percent faster or super fast
- **Depth charges:** 30, 15 or 50
- **Torpedoes:** on or off
- **The submarine moves:** on or off

Only games with the original's own choices, which are named first, count for
its high scores.

The sounds and speech for blind players are on at first. Turn them off in
Settings, under Sounds for blind players, and only the sounds of the handheld
are left.

[RESEARCH.md](RESEARCH.md) says how the original was studied and what is not
known.

## How to play the extended games

Set Game type to extended, and choose one under Extended game. Their practice
is in Options, under Practice.

1. Press the Space bar to start.
2. Press F. The echo tells you the direction, and then the distance.
3. Steer that way with the arrow keys, and ping again.
4. When you are near, hold the Space bar, aim with the arrow keys, and let go.
   Or just tap it to drop a marker right below you.
5. Think ahead. The target keeps moving while your marker sinks.
6. When you hear an alarm, a pulse is coming. Move out of its way.

## Keys of the extended games

| Key | What it does |
|---|---|
| Arrows | Steer. Up is north and right is east. Hold one to keep moving. |
| F | Active sonar: send a ping |
| Space bar | Tap to drop a marker below you. Hold it and press arrows to aim up to 2 steps away, then let go. |
| T | Passive sonar on or off |
| G | The last echo: direction, distance and how old it is |
| S | Score, targets and time left |
| A | Markers left |
| E | Hull |
| W | Where the ship is |
| D | Incoming pulses that you have noticed |
| Backspace, or Grave (`) | The last message again |
| F1 | What to do now. Press it again for the full help page. |
| Escape | Stop the game and open the game menu |

The question keys never change the game.

## Rules of the extended games

- The water has 10 columns and 8 rows. You start in the south.
- **Active sonar** tells one of eight directions, and a rough distance. It
  needs 2 seconds to charge. The target may hear it and turn, and it may send
  its next pulse sooner.
- **Passive sonar** knocks by itself, quicker when the target is nearer. It
  does not tell the direction.
- **Markers** sink for 1 to 1.8 seconds. A marker finds a target on its own
  square or any square around it: 200 points in the middle, 100 beside it. You
  have 20. Each one is used up, whether it finds anything or not.
- **Pulses** come from the target and go straight to where you were, one
  square each half second, and on past it. You notice them within 4 squares.
  Your hull can take three hits.
- After each target a new one starts at least 5 steps away, if the water has
  room.
- The game ends after 3 minutes, when your markers are gone, or when your hull
  is gone.

| Difficulty | One bell means | Marker sinks for | Target moves every | Pulses every |
|---|---|---|---|---|
| Easy | 2 steps | 1 second | 2.4 seconds | 12 to 18 seconds |
| Standard | 3 steps | 1.4 seconds | 1.7 seconds | 8 to 14 seconds |
| Challenging | 4 steps | 1.8 seconds | 1.1 seconds | 5 to 9 seconds |

## The extended games

- **Standard search** and **Challenge search:** each keeps its own high score.
- **Rescue the drones:** find lost survey drones and drop beacons. Nothing
  attacks you.
- **Custom search:** choose the difficulty, time, markers, and whether pulses
  come.
- **Practice:** a target standing still, directions only, distance only,
  marker timing with a target you can hear and see, dodging, and a moving
  target. There is no clock and nothing harms you.

## Options of the extended games

The Custom search uses these. The other searches have settings of their own.

- **Difficulty:** easy; standard; challenging. At first standard.
- **Seconds to play:** 60, 120, 180 or 300. At first 180.
- **Markers:** 10, 20 or 30. At first 20.
- **Incoming pulses:** on at first
- **Practice:** Target standing still; Directions only; Distance only; Marker
  timing; Dodging; Moving target; Practice guide.

## Game controller

You can play with a game controller, but you never need one. Turn on Game
controllers in Settings, and it works as soon as you connect it. The names are
those of an Xbox controller. On a PlayStation controller, A is Cross, B is
Circle, X is Square and Y is Triangle.

### The original game

| Control | What it does |
| --- | --- |
| Directional pad or left stick | One step for each press. |
| A | Start. Then drop a depth charge. |
| B | Everything about the game. |
| X | Your place. |
| Y | What the beeps mean now. |
| Left bumper | The torpedo. |
| Right bumper | Points and depth charges. |

### The extended games

| Control | What it does |
| --- | --- |
| Directional pad or left stick | Steer. Up is north and right is east. Hold one to keep moving. |
| A | Tap to drop a marker below you. Hold it and press arrows to aim up to 2 steps away, then let go. |
| B | Active sonar: send a ping. |
| X | Passive sonar on or off. |
| Y | The last echo: direction, distance and how old it is. |
| Left bumper | Where the ship is. |
| Right bumper | Score, targets and time left. |
| Left trigger | Hull. |
| Right trigger | Markers left. |
| Right stick, up and down | Choose one of these, and press the stick to do it: Incoming pulses that you have noticed. |

### In every game

| Control | What it does |
| --- | --- |
| Start | Stop the game and open the game menu, or go on. |
| Back | What to do now. Press it again for the full help page. |
| Press the left stick | The last message again. |

### In the menus

| Control | What it does |
| --- | --- |
| Directional pad or left stick | Up and down choose a line. Hold it to go on. Left goes back. |
| A | Choose the line. |
| B | Go back. |
| X | The last message again. |
| Left and right bumper | The first and the last line. |
| Back | Help. |

The controller vibrates with what happens in the game, if it can. Controller
vibration, in Settings, turns that on or off.

## Updates and problem reports

If you installed this game by itself, it can look for a new version. Choose
Check for updates in the main menu. If there is one, you hear its number, and
you decide whether to install it. Your scores and settings stay. The game
looks by itself only if you turn on Look for updates at the start, in
Settings. Then it asks GitHub, where the game is published, and tells it
nothing about you.

If the game stops with an error or does not answer any more, it writes a
report. The next time you open the game, it asks what to do with it. You can
also choose Send a problem report in the Help menu. You can read the report,
save a copy, write an email with it, or delete it. Nothing is ever sent until
you send the email yourself.

The report tells what went wrong in the game, and the versions of the game, of
Windows and of your screen reader. Your name, your files and other personal
information are not in it. Open the log folder shows where the reports are.
Only the last five are kept.

If you play this game in LED Games, the lines for updates and reports are in
the Settings of LED Games instead. Game controllers, Controller vibration,
Sounds for blind players and the Opening announcement follow the Settings of
LED Games there, until you change one of them in this game.

## Settings

The game remembers your choices and high scores in `%APPDATA%\LED Sub Chase`.

- Sounds for blind players: on or off. When off, a game has only the game
  sounds and no speech.
- Game sounds: on or off. These are all the other sounds in a game. When off,
  the sounds for blind players and the opening announcement do not change.
- Announcements: full, short or off
- Speakers: stereo or mono. Mono replaces left and right with ticks that you
  can count.

- Volumes: a master volume and one for each kind of sound. Each can be turned
  off.
- Display: brightness, high contrast, full screen. The window can be any size.
- Opening announcement: on, off, or play it now
- Try the sound device again: if it did not open at the start
- Restore the default settings: asks first

Settings change what you hear and see. They never make the game easier. Your
screen reader sets the volume of the speech.

## Menus

Use Up and Down Arrow or Tab, then Enter or Right Arrow. Left Arrow or Escape
goes back. The mouse also works, but is never needed. Leaving the window stops
the game. When you go on, three ticks count you in.

## Opening announcement

An announcer welcomes you each time the game starts. Any key skips it, and it
can be turned off or played again in Settings. The words are in
`assets/announcement.txt`. This makes `assets/welcome.wav` from them:

    uv run make_announcement.py

That uses Windows speech. To use a better voice, record the words and the last
line as two 16-bit WAV files:

    uv run make_announcement.py --voice words.wav --call shout.wav

The other sounds in it are made by `sounds.py`. There is no music. If the file
is missing, the game's own speech welcomes you.

## Build the Windows installer

    pwsh -File build.ps1

This compiles the game with PyInstaller, runs a self-test on the result and
makes `dist/LEDSubChaseSetup-<version>.exe` with Inno Setup 6. The installer
needs no administrator password, and players do not need Python. If Inno Setup
is not in `C:\tools\Inno Setup 6`, change the path in `build.ps1`.

The game is made for Windows. The rules, sounds and picture should also work
on Linux and macOS, but that has not been tried.

## Make a release

1. Set the new version in `main.py` and `pyproject.toml`.
2. Add a part for it to the top of `CHANGELOG.md`.
3. Commit and push to `main`.
4. Run `pwsh -File release.ps1`.

This runs the tests, builds the installer, and publishes it on GitHub with the
changelog's part as the notes. You need the [GitHub command
line](https://cli.github.com/).

## Files

- `classic.py`: the rules of the original, with no sound, picture or keys
- `handheld.py`: the keys, words and sounds of the original
- `original.py`: starts the original or an extended game
- `game.py`: the rules of the extended games

- `engine.py`: the steady clock under the rules
- `gamemenu.py`: the main menu, with the games and their options
- `gamepad.py` and `gamepad_keys.py`: game controllers, the same in all LED
  games
- `main.py`: this game's keys, words and use of sounds
- `shell.py`: menus, speech, settings and the window
- `sounds.py` and `waves.py`: every sound, made from arithmetic
- `picture.py` and `panel.py`: the drawing
- `make_announcement.py`, `make_icon.py` and `make_help.py`: make the files in
  `assets`
- `tests/`: run with `uv run pytest`

More to read: [ARCHITECTURE.md](ARCHITECTURE.md), [RESEARCH.md](RESEARCH.md),
[TESTING.md](TESTING.md), [CHECKLIST.md](CHECKLIST.md),
[CHANGELOG.md](CHANGELOG.md) and [ANNOUNCEMENT.md](ANNOUNCEMENT.md).

## License and credits

LED Sub Chase is open source under the [MIT License](LICENSE). It is by Ken
Perry and builds on [LED Baseball](https://github.com/krperry/led-baseball)
and [LED Football](https://github.com/krperry/mattal-football).

The installer also contains Python, pygame-ce (LGPL), numpy,
accessible_output2 and other libraries under their own licenses. Their texts
are in the `licenses` folder where the game is installed.

This is a fan-made game. It is not connected with Mattel, and contains no part
of its programs, manuals, recordings or artwork.
