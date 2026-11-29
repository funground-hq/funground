<a id="cls-Sound"></a>
# `Sound`

Part of the [API reference](../API.md).

```py
Sound(device_sound, mixer, silent: 'bool', frame_source=None, made=None)
```

A sound that you can play, listen to and change.

You get one from sound.load() (a file), sound.create() (a list of numbers), sound.tone(), sound.note(),
sound.pluck(), sound.melody(), sound.drone() and sangeet.tala() (made for you), sound.sequence() and sound.mix() (made from
other sounds), and mic.capture() (made from what a microphone heard). All of them are the same kind
of object.

A sound keeps its own place and state (playing, paused or stopped), kept by a clock. So is_playing()
and the listening methods behave the same with or without a sound device. With no device, or with
FUNGROUND_HEADLESS=1, a sound plays silently and keeps time.

Methods that change a sound's state (play, loop, stop, pause, set_volume, pan) change this sound.
Methods that make something new (reverb) give you a new sound and leave this one alone.

```py
import funground as f
from funground import sound

f.size(400, 300)
beep = sound.tone(440, 1)
beep.play()

def draw():
    f.background("white")
    f.circle(200, 150, 60 + 200 * beep.level())    # bigger when it is louder

f.run()
```

<a id="cls-Sound-beats"></a>
## `Sound.beats`

```py
Sound.beats() -> 'list[float]'
```

The times of the beats, at the sound's tempo.

They are lined up with the onsets. It looks at the whole sound.

**Returns.** a list of times in seconds from the start, or an empty list when there is no clear pulse.

```py
from funground import sound

song = sound.melody("C4 E4 G4 E4 A3 C4 E4 C4", tempo=100, wave="triangle")
print(song.beats())    # the time of each beat, in seconds
```

See also: [`tempo`](#cls-Sound-tempo), [`onsets`](#cls-Sound-onsets), [`is_onset`](#cls-Sound-is_onset).

<a id="cls-Sound-chord"></a>
## `Sound.chord`

```py
Sound.chord() -> 'str | None'
```

The chord sounding now, as a name.

The name is a note followed by nothing (major), m, dim, aug, 7, maj7 or m7, such as "C", "Am", "G7",
"Fmaj7" or "Bdim". One voice on its own is not a chord. It is meant for clear chords on a piano, a
guitar or a synth, not for a busy band.

**Returns.** the chord name, or None when no chord stands out.

```py
import funground as f
from funground import sound

f.size(400, 300)
song = sound.mix(sound.note("C4", 3), sound.note("E4", 3), sound.note("G4", 3))
song.play()

def draw():
    f.background("white")
    f.fill("black")
    f.text(song.chord() or "-", 150, 100)    # the chord now sounding

f.run()
```

See also: [`chroma`](#cls-Sound-chroma), [`key`](#cls-Sound-key), [`sound.chord_notes`](the_sound_library.md#fn-sound-chord_notes).

<a id="cls-Sound-chroma"></a>
## `Sound.chroma`

```py
Sound.chroma() -> 'list[float]'
```

How strong each of the twelve note names is right now, whatever the octave.

The numbers are for C, C#, D, D#, E, F, F#, G, G#, A, A# and B, in that order. The strongest is 1.
All of them are 0 when nothing is playing or listening, or when it is quiet.

**Returns.** a list of 12 numbers from 0 to 1.

```py
import funground as f
from funground import sound

f.size(400, 300)
song = sound.melody("C4 E4 G4 C5", tempo=120)
song.play()
notes = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

def draw():
    f.background("white")
    f.fill("black")
    for i, strength in enumerate(song.chroma()):
        f.text(notes[i], 20 + i * 30, 250 - 150 * strength)    # higher when stronger

f.run()
```

See also: [`chord`](#cls-Sound-chord), [`pitch`](#cls-Sound-pitch), [`key`](#cls-Sound-key).

<a id="cls-Sound-current_time"></a>
## `Sound.current_time`

```py
Sound.current_time() -> 'float'
```

Where the sound is now.

A sound that is stopped is at 0. A paused sound stays where it stopped.

**Returns.** the time in seconds from the start of the sound.

```py
import funground as f
from funground import sound

f.size(400, 300)
snd = sound.melody("C4 E4 G4")
snd.loop()

def draw():
    f.background("white")
    f.rect(0, 140, 400 * snd.current_time() / snd.duration(), 20)    # a bar that grows

f.run()
```

See also: [`duration`](#cls-Sound-duration), [`pause`](#cls-Sound-pause).

<a id="cls-Sound-duration"></a>
## `Sound.duration`

```py
Sound.duration() -> 'float'
```

The length of the sound.

**Returns.** the length in seconds.

```py
from funground import sound

snd = sound.tone(440, 2)
print(snd.duration())    # 2.0 or a little more
```

See also: [`current_time`](#cls-Sound-current_time).

<a id="cls-Sound-get_volume"></a>
## `Sound.get_volume`

```py
Sound.get_volume() -> 'float'
```

The loudness set by set_volume().

**Returns.** a number from 0 to 1. It is 1 until you change it.

```py
from funground import sound

snd = sound.tone(440, 1)
snd.set_volume(0.5)
print(snd.get_volume())    # 0.5
```

See also: [`set_volume`](#cls-Sound-set_volume).

<a id="cls-Sound-is_onset"></a>
## `Sound.is_onset`

```py
Sound.is_onset() -> 'bool'
```

Whether a new note or hit is heard in this frame.

Use it to flash a light on each beat or note. It looks at the last 0.3 seconds. It is False
when nothing is playing or listening.

**Returns.** True in the frame where a new note or hit begins, otherwise False.

```py
import funground as f
from funground import sound

f.size(400, 300)
song = sound.melody("C4 E4 G4 C5", tempo=120)
song.play()

def draw():
    f.background("black")
    f.fill("white")
    if song.is_onset():    # a new note has just started
        f.background("white")
        f.fill("black")
    f.circle(200, 150, 100)

f.run()
```

See also: [`onsets`](#cls-Sound-onsets), [`level`](#cls-Sound-level).

<a id="cls-Sound-is_playing"></a>
## `Sound.is_playing`

```py
Sound.is_playing() -> 'bool'
```

Whether the sound is playing now.

A paused sound is not playing. A sound that has reached its end is not playing.

**Returns.** True while the sound is playing, otherwise False.

```py
import funground as f
from funground import sound

f.size(400, 300)
song = sound.tone(440, 1)

def draw():
    f.background("white")
    if not song.is_playing():
        song.play()    # start it again when it ends
    f.circle(200, 150, 100)

f.run()
```

See also: [`play`](#cls-Sound-play), [`pause`](#cls-Sound-pause), [`stop`](#cls-Sound-stop).

<a id="cls-Sound-key"></a>
## `Sound.key`

```py
Sound.key() -> 'str | None'
```

The key of the whole sound.

It adds up the chroma over the whole sound and says which key fits best. It is worked out once.

**Returns.** a name like "G major" or "E minor", or None when no key stands out.

```py
from funground import sound

song = sound.melody("C4 E4 G4 C5 G4 E4 C4")
print(song.key())
```

See also: [`chord`](#cls-Sound-chord), [`chroma`](#cls-Sound-chroma).

<a id="cls-Sound-level"></a>
## `Sound.level`

```py
Sound.level() -> 'float'
```

How loud the sound is right now, from 0 (silent) to 1.

It is the root mean square of the last 1/30 of a second, so it follows the music. It is 0 when the
sound is not playing, or the microphone is not listening.

**Returns.** a number from 0 to 1.

```py
import funground as f
from funground import sound

f.size(400, 300)
snd = sound.melody("C4 E4 G4 C5", tempo=120)
snd.loop()

def draw():
    f.background("white")
    f.circle(200, 150, 60 + 200 * snd.level())    # bigger when it is louder

f.run()
```

See also: [`spectrum`](#cls-Sound-spectrum), [`pitch`](#cls-Sound-pitch), [`is_onset`](#cls-Sound-is_onset).

<a id="cls-Sound-loop"></a>
## `Sound.loop`

```py
Sound.loop() -> 'None'
```

Play the sound over and over, until you call stop() or pause().

```py
from funground import sound

drone = sound.drone("D3", 8)
drone.loop()    # plays again and again
print(drone.is_playing())
```

See also: [`play`](#cls-Sound-play), [`stop`](#cls-Sound-stop), [`pause`](#cls-Sound-pause).

<a id="cls-Sound-onsets"></a>
## `Sound.onsets`

```py
Sound.onsets() -> 'list[float]'
```

The times where a note or a hit begins.

It looks at the whole sound. It is worked out once, then remembered. A three-minute song takes a few
seconds the first time. A microphone has no whole sound, so use mic.capture(seconds).onsets().

**Returns.** a list of times in seconds from the start, earliest first.

```py
from funground import sound

song = sound.melody("C4 E4 G4 C5")
print(song.onsets())    # the time each note starts
```

See also: [`is_onset`](#cls-Sound-is_onset), [`tempo`](#cls-Sound-tempo), [`beats`](#cls-Sound-beats).

<a id="cls-Sound-pan"></a>
## `Sound.pan`

```py
Sound.pan(position: 'float') -> 'None'
```

Move the sound between the left and right speakers.

It works on any sound. level() and spectrum() do not change with pan. save() keeps the pan.

| Argument | Meaning |
|---|---|
| `position` | a number from -1 (all left) to 1 (all right). 0 is the middle. |

**Raises.**

- `ValueError`: if position is not a number from -1 to 1.

```py
from funground import sound

snd = sound.tone(440, 1)
snd.pan(-1)    # left speaker only
snd.play()
print(snd.duration())
```

See also: [`set_volume`](#cls-Sound-set_volume), [`play`](#cls-Sound-play).

<a id="cls-Sound-pause"></a>
## `Sound.pause`

```py
Sound.pause() -> 'None'
```

Stop the sound and keep the place, so that play() carries on from there.

Nothing happens if the sound is not playing.

```py
from funground import sound

snd = sound.tone(440, 5)
snd.play()
snd.pause()
print(snd.is_playing())    # False
snd.play()    # carries on from where it paused
print(snd.is_playing())    # True
```

See also: [`play`](#cls-Sound-play), [`stop`](#cls-Sound-stop), [`current_time`](#cls-Sound-current_time).

<a id="cls-Sound-pitch"></a>
## `Sound.pitch`

```py
Sound.pitch() -> 'float | None'
```

The frequency of the one voice or instrument heard right now.

It looks at the last 2 048 samples. It is for one note at a time, not for chords. It looks for
pitches from 50 to 2000 Hz. It gives None when the sound is quiet, when it has no clear pitch (noise
has none), or when nothing is playing or listening.

**Returns.** the frequency in hertz, or None.

```py
import funground as f
from funground import sound

f.size(400, 300)
mic = sound.microphone()
mic.start()

def draw():
    f.background("white")
    f.fill("black")
    hz = mic.pitch()    # the pitch heard now, or None
    f.text(sound.frequency_to_note(hz) if hz else "-", 20, 40)

f.run()
```

See also: [`chroma`](#cls-Sound-chroma), [`chord`](#cls-Sound-chord), [`level`](#cls-Sound-level).

<a id="cls-Sound-play"></a>
## `Sound.play`

```py
Sound.play() -> 'None'
```

Play the sound from the start, or from where pause() left it.

Playing a sound that is already playing starts it again from the start. A sound that is not
looping stops by itself at the end.

```py
from funground import sound

beep = sound.tone(440, 1)
beep.play()
print(beep.is_playing())
```

See also: [`loop`](#cls-Sound-loop), [`pause`](#cls-Sound-pause), [`stop`](#cls-Sound-stop), [`is_playing`](#cls-Sound-is_playing).

<a id="cls-Sound-reverb"></a>
## `Sound.reverb`

```py
Sound.reverb(amount: 'float' = 0.3) -> "'Sound'"
```

Make a new sound that is this sound played in a room.

The room's echoes ring on after the end, so the new sound is longer, by up to 1.5 seconds at 1. The
new sound has one channel. The volume and pan are not carried over. This sound is not changed.

It takes a moment to work out: about a twentieth of a second for each second of sound. Make the new
sound once, at the start, not in draw().

| Argument | Meaning |
|---|---|
| `amount` | the size of the room, from 0 (no room, the sound is unchanged) to 1 (a large hall). It is 0.3 at first. |

**Returns.** a new Sound.

**Raises.**

- `ValueError`: if amount is not a number from 0 to 1.

```py
from funground import sound

dry = sound.pluck("G3", 1.5)
wet = dry.reverb(0.5)    # a copy with an echo
wet.play()
print(dry.duration(), wet.duration())
```

See also: [`sound.mix`](the_sound_library.md#fn-sound-mix), [`sound.sequence`](the_sound_library.md#fn-sound-sequence).

<a id="cls-Sound-samples"></a>
## `Sound.samples`

```py
Sound.samples() -> 'list[float]'
```

The sound as a list of numbers.

A sound is a long list of numbers, one for each tiny slice of time. A mono sound has 44 100 of them
a second. If the sound has more than one channel, they are mixed into one. Draw them to see the wave.
The pan and the volume are not in the numbers.

**Returns.** a list of numbers from -1 to 1.

```py
import funground as f
from funground import sound

f.size(400, 300)
f.background("white")
wave = sound.tone(220, 1).samples()
for x in range(399):
    f.line(x, 150 - 80 * wave[x * 4], x + 1, 150 - 80 * wave[x * 4 + 4])
```

See also: `create_sound`, [`save`](#cls-Sound-save).

<a id="cls-Sound-save"></a>
## `Sound.save`

```py
Sound.save(path: 'str') -> 'None'
```

Write the sound to a 16-bit WAV file.

The pan is kept in the file. The volume is not.

| Argument | Meaning |
|---|---|
| `path` | the file name, such as "tune.wav". |

**Raises.**

- `ValueError`: if path is empty or not text, or the file cannot be written.

```py
from funground import sound

tune = sound.melody("C4 E4 G4")
tune.save("tune.wav")    # writes a new file
print(tune.duration())
```

See also: [`samples`](#cls-Sound-samples), `create_sound`.

<a id="cls-Sound-set_volume"></a>
## `Sound.set_volume`

```py
Sound.set_volume(volume: 'float') -> 'None'
```

Set how loud the sound plays.

It does not change the numbers inside the sound, so level() and samples() are not affected.

| Argument | Meaning |
|---|---|
| `volume` | a number from 0 (silent) to 1 (full). It is 1 at first. |

**Raises.**

- `ValueError`: if volume is not a number from 0 to 1.

```py
from funground import sound

snd = sound.tone(440, 1)
snd.set_volume(0.3)    # 0 is silent, 1 is full
snd.play()
print(snd.get_volume())
```

See also: [`get_volume`](#cls-Sound-get_volume), [`pan`](#cls-Sound-pan).

<a id="cls-Sound-spectrum"></a>
## `Sound.spectrum`

```py
Sound.spectrum(bands: 'int' = 32) -> 'list[float]'
```

How strong the sound is now in each of several ranges of pitch, from low notes to high notes.

The ranges are called bands. They are spaced evenly in pitch, from 40 Hz to 16 kHz, so each one is
about the same number of notes wide. A band is strong when the sound has a lot of that pitch. You get
a list of zeros when the sound is not playing, or the microphone is not listening.

| Argument | Meaning |
|---|---|
| `bands` | how many ranges to split the sound into, a whole number from 1 to 256. It is 32 at first. |

**Returns.** a list of `bands` numbers from 0 to 1, lowest pitch first.

**Raises.**

- `ValueError`: if bands is not a whole number from 1 to 256.

```py
import funground as f
from funground import sound

f.size(400, 300)
snd = sound.tone(220, 2)
snd.play()

def draw():
    f.background("white")
    f.fill("black")
    for i, strength in enumerate(snd.spectrum(16)):
        f.rect(20 + i * 24, 280, 20, -3 - 250 * strength)    # one bar for each band

f.run()
```

See also: [`level`](#cls-Sound-level), [`pitch`](#cls-Sound-pitch), [`chroma`](#cls-Sound-chroma).

<a id="cls-Sound-stop"></a>
## `Sound.stop`

```py
Sound.stop() -> 'None'
```

Stop the sound and go back to its start.

```py
from funground import sound

snd = sound.tone(440, 5)
snd.play()
snd.stop()
print(snd.is_playing())    # False
```

See also: [`pause`](#cls-Sound-pause), [`play`](#cls-Sound-play).

<a id="cls-Sound-swara_histogram"></a>
## `Sound.swara_histogram`

```py
Sound.swara_histogram(sa) -> 'list[float]'
```

How much of the singing was on each swara.

Each number is the share of the time with a clear pitch that was spent within 50 cents (half a
semitone) of that swara, in any octave. The twelve swaras above Sa are S, r, R, g, G, m, M, P, d, D,
n and N. The numbers add up to 1, or are all 0 if nothing had a pitch.

| Argument | Meaning |
|---|---|
| `sa` | the note that Sa is, as a note name like "D4" or as a number of hertz. |

**Returns.** a list of 12 numbers, the first for S and the last for N.

```py
from funground import sangeet, sound

song = sound.melody("D4 E4 F#4 G4 A4 B4 C#5 D5", tempo=120)
hist = song.swara_histogram("D4")    # how much of the song is on each swara
print(sangeet.match_ragas(hist)[0])
```

See also: [`tonic`](#cls-Sound-tonic), [`sangeet.match_ragas`](the_sangeet_library.md#fn-sangeet-match_ragas).

<a id="cls-Sound-tempo"></a>
## `Sound.tempo`

```py
Sound.tempo() -> 'float | None'
```

The speed of the music.

It looks at the whole sound, and is worked out once. A sound with no clear pulse has no tempo.

**Returns.** the speed in beats a minute, from 60 to 200, or None when there is no clear pulse.

```py
from funground import sound

song = sound.melody("C4 E4 G4 E4 A3 C4 E4 C4", tempo=100, wave="triangle")
print(song.tempo())    # beats a minute, near 100
```

See also: [`beats`](#cls-Sound-beats), [`onsets`](#cls-Sound-onsets).

<a id="cls-Sound-tonic"></a>
## `Sound.tonic`

```py
Sound.tonic() -> 'float | None'
```

A guess at Sa, the starting note of a singer, in hertz.

It counts how long each pitch was heard, folded into one octave. It then picks the pitch that best
explains a strong Sa and Pa. It is a rough guide, not an answer. For a microphone it uses the last
10 seconds. For a sound it uses the whole sound.

**Returns.** the frequency of Sa in hertz, or None when too little had a clear pitch.

```py
from funground import sound

song = sound.melody("D4 E4 F#4 G4 A4 B4 C#5 D5", tempo=120)
sa = song.tonic()    # a guess at the starting note, in hertz
if sa:
    print(sound.frequency_to_note(sa))
```

See also: [`swara_histogram`](#cls-Sound-swara_histogram), [`pitch`](#cls-Sound-pitch), [`sangeet.match_ragas`](the_sangeet_library.md#fn-sangeet-match_ragas).
