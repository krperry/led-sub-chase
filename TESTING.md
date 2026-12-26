# Testing

## Automatic tests

    uv run pytest

- `tests/test_classic.py`: the original game, its rules, its keys and a player
  who uses only the sounds
- `tests/test_game.py`: the rules of the new kinds of game
- `tests/test_app.py`: this game's keys, sounds and words, and a player who
  uses only the sounds
- `tests/test_shell.py`: menus, settings, speech, stopping, high scores and
  missing sound devices

They use dummy sound and video devices, and also run on GitHub for every push.
The build script starts the compiled game with `--self-test`, which checks its
files, its sound device and its speech libraries.

## What the tests of this game cover

- The eight directions, distances and range readings
- Echoes that come later, age, and never follow the target
- The sonar's charge, and passive sonar
- Markers: sinking, reach, aiming, close misses and running out
- A target that moves in the same instant as a marker arrives
- Pulses: noticed only when near, dodged, and hitting the ship
- Time, hull and markers running out, at three difficulties
- That the hidden place is never given away by picture, sound or words
- A player who finds unseen targets by listening only, in stereo and mono

## Tests that need a person

None of these had been done when version 1.1.0 was made.

- [ ] JAWS: every menu, a whole game, every question key
- [ ] NVDA: the same
- [ ] Windows speech with no screen reader running: the same
- [ ] Learn the sounds from scratch with ACCESSIBILITY.md, never having played
- [ ] A whole game in stereo with headphones
- [ ] A whole game in mono with one ear
- [ ] A whole game by keyboard with the screen off
- [ ] A blind and a sighted player taking turns or comparing scores
- [ ] Whether any sound is unpleasant, too loud or hides another
- [ ] Wireless headphones
- [ ] Install, play and uninstall on a clean computer
- [ ] High contrast and full screen, by a player with low vision

## Known limits

- The delay from a key press to the sound was not measured. The mixer's buffer
  is about 6 thousandths of a second, and the sound card adds more.
- The installer is not signed.
- Linux and macOS have not been tried.
