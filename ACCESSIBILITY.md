# Playing LED Sub Chase by ear

You need no sight, no stereo and no fast speech to play. The sounds and the
picture show the same game at the same moment. Neither tells more than the
other, and playing by ear is not an easier game.

## The original game by ear

1. In Options, turn off Torpedoes and The submarine moves. Choose Play, and
   press the Space bar.
2. Go left or right until you hear beeps. Slow beeps mean that the submarine
   is in the next column, to your left or right.
3. Go one way. If the beeps get fast, you are in its column. If they stop, go
   back the other way.
4. Press the Space bar. If you miss, go up or down and try again.
5. Then turn the two options on again. If you hear quick high beeps, a torpedo
   is in your row. Go up or down at once.

F1 tells you what to do at any time. The rest of this page is about the
extended games. Their practice is in Options, under Practice, when Game type
is extended.

## The first ten minutes with the extended games

1. In the main menu, set Game type to extended. In Help, open Learn the
   sounds. Play the eight echoes. Rising is north, falling is south, level is
   straight east or west.
2. Go back and open Target standing still. Press Space to start, then F.
   Listen for the direction, then count the bells.
3. Steer that way and press F again. With one bell, tap the Space bar.
4. Open Distance only. Steer until the knocks are as quick as they get.
5. Open Dodging. When you hear the alarm, move sideways.

## The echo

First comes the direction, then the distance.

| Direction | Sound | Stereo | Mono |
|---|---|---|---|
| North | rises | middle | no ticks |
| North east | rises | right | high ticks after |
| East | level | right | high ticks after |
| South east | falls | right | high ticks after |
| South | falls | middle | no ticks |
| South west | falls | left | low ticks before |
| West | level | left | low ticks before |
| North west | rises | left | low ticks before |
| Right below | a quick trill | middle | no ticks |

Then count the bells. One bell is the nearest. How many steps a bell means
depends on the difficulty: 2, 3 or 4.

The picture shows the same: one of nine lights for the direction, and one
light for each bell. The target itself is never drawn, except in Marker
timing.

## Every other sound

| What it is | What you hear |
|---|---|
| Passive sonar | A knock. Nearer is higher and more often, in five steps. |
| Your ping goes out | One long high bell |
| The sonar is still charging | Two dull taps |
| The ship moves | A chug. The note is higher farther north, and the side is where the ship is on the water. |
| Edge of the water | A low thud |
| Aiming | A short buzz for each step, higher to the north |
| A marker drops | A splash |
| A marker sinks | Four notes, each lower than the last |
| Nothing there | A thump. If a rattle follows, the target was within 3 squares of the marker. |
| Target tagged | Three rising bells, or four when it was in the middle |
| A pulse is noticed | One high beep, then the buzz |
| A pulse comes nearer | A buzz each half second. The side is its side, and it is higher when it is north of you. |
| The pulse is gone | A falling chirp |
| The ship is hit | A crash |
| Clock | A thin tick at 30 and 10 seconds, and in the last 5 |

Pulses have a channel of their own, louder than the rest, so no other sound
can cut them off.

## Finding the target

- **Bearings cross.** Ping, move a few steps to the side, and ping again. The
  target is where both directions meet.
- **Echoes get old.** The target moves on. Press G to hear how old the last
  echo is, and where you were when you got it.
- **Use the knocks.** Between pings, a quicker knock means you are getting
  warmer.
- **Lead it.** If two echoes show the target going east, aim a step farther
  east.

## Dodging

The pulse goes to where your ship was when it was sent, and straight on. If it
comes from the north or south, go east or west. If it comes from one side, go
north or south. One or two steps are enough.

## Exercises

1. **Name the direction.** Use the sound quiz until you get ten in a row.
2. **Two pings.** In Directions only, find the target with as few pings as you
   can.
3. **No ping.** In Distance only, stop where the knocks are quickest, then
   drop a marker.
4. **Lead.** In Marker timing, tag the target in the middle three times.
5. **Dodge.** Let ten pulses go by without a hit.

## Left and right with one ear or one speaker

Choose mono under Speakers in Settings. Ticks then take the place of left and
right:

- **Low ticks before a sound:** it is to the left.
- **High ticks after a sound:** it is to the right.
- **How many ticks:** one is near, two is farther, three is far.
- **No ticks:** it is straight ahead.

## Speech

The game speaks through JAWS, NVDA or another running screen reader, or else
Windows speech. Nothing you must react to is ever told by speech alone. When
you ask a question during play, the game's sounds get softer for a moment so
you can hear the answer.

Settings, then Announcements, has three choices:

- **Full:** every result.
- **Short:** fewer words.
- **Off:** only what you must act on.

Backspace or Grave, the key above Tab, says the last message again.

## If something is wrong

- **No sounds:** open Settings and choose Try the sound device again. Then
  look at Sounds for blind players, Game sounds and the master volume.
- **No speech:** make sure your screen reader is running, and that Sounds for
  blind players is on.
- **One sound hides another:** turn that kind of sound down under Settings,
  then Volumes.
- **Lost in a game:** press Escape. Everything stops, and stays stopped until
  you go on.

## What has not been tested

The automatic tests check that sounds match the game, and that a scripted
player can play using only the sounds. When this was written, no blind person
had tested version 1.1.0. Nor had it been tried with each screen reader, or by
a person judging whether the sounds are pleasant and easy to tell apart.
Please report what you find at [the project's issues
page](https://github.com/krperry/led-sub-chase/issues).
