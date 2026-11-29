<a id="cls-Microphone"></a>
# `Microphone`

Part of the [API reference](../API.md).

```py
Microphone(device_name: 'str | None', frame_source=None, silent: 'bool' = False)
```

A microphone that your sketch can listen to.

You get one from sound.microphone(). Call start() to begin listening and stop() to end. While it listens,
level(), spectrum(), pitch(), is_onset(), chroma(), chord(), tonic() and swara_histogram() work as they
do on a Sound. They tell you about the last fraction of a second. When it is not listening they give 0,
a list of zeros, None or False.

capture(seconds) gives you a Sound made of the last few seconds it heard (up to 10), so you can play
it, save it, draw it or look at its whole-sound features such as tempo().

The microphone is never played back, so there is no squeal from the speakers. Nothing is recorded to a
file unless you call save() on a capture. With FUNGROUND_HEADLESS=1 it is silent and hears nothing.

```py
import funground as f
from funground import sound

f.size(400, 300)
mic = sound.microphone()
mic.start()

def draw():
    f.background("white")
    f.circle(200, 150, 40 + 200 * mic.level())    # bigger when it is louder

f.run()
```

<a id="cls-Microphone-beats"></a>
## `Microphone.beats`

```py
Microphone.beats()
```

Not for a microphone, because it looks at a whole sound.

Use mic.capture(seconds).beats() to look at what was heard.

**Raises.**

- `ValueError`: always, with a message that points to capture().

See also: [`capture`](#cls-Microphone-capture).

<a id="cls-Microphone-capture"></a>
## `Microphone.capture`

```py
Microphone.capture(seconds: 'float')
```

Make a new sound from the last few seconds the microphone heard.

If it has heard less than that, the start is silence, so the sound is always as long as you asked.
It is an ordinary Sound: play it, save it, or draw its wave with samples().

| Argument | Meaning |
|---|---|
| `seconds` | how much to keep, more than 0 and at most 10. |

**Returns.** a new Sound that is `seconds` long.

**Raises.**

- `ValueError`: if seconds is not more than 0 and at most 10.

```py
from funground import sound

mic = sound.microphone()
mic.start()
recording = mic.capture(1)    # the last second heard
recording.save("heard.wav")    # writes a new file
print(recording.duration())
```

See also: [`start`](#cls-Microphone-start), [`stop`](#cls-Microphone-stop).

<a id="cls-Microphone-chord"></a>
## `Microphone.chord`

```py
Microphone.chord() -> 'str | None'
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

See also: [`chroma`](#cls-Microphone-chroma), [`key`](#cls-Microphone-key), [`sound.chord_notes`](the_sound_library.md#fn-sound-chord_notes).

<a id="cls-Microphone-chroma"></a>
## `Microphone.chroma`

```py
Microphone.chroma() -> 'list[float]'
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

See also: [`chord`](#cls-Microphone-chord), [`pitch`](#cls-Microphone-pitch), [`key`](#cls-Microphone-key).

<a id="cls-Microphone-close"></a>
## `Microphone.close`

```py
Microphone.close() -> 'None'
```

Stop listening and let go of the microphone.

funground calls it when a sketch ends, so you do not need to.

```py
from funground import sound

mic = sound.microphone()
mic.start()
mic.close()    # let go of the microphone for good
print(mic.is_listening())
```

See also: [`stop`](#cls-Microphone-stop).

<a id="cls-Microphone-is_listening"></a>
## `Microphone.is_listening`

```py
Microphone.is_listening() -> 'bool'
```

Whether the microphone is listening.

**Returns.** True between start() and stop(), otherwise False.

```py
from funground import sound

mic = sound.microphone()
if not mic.is_listening():
    mic.start()
print(mic.is_listening())
```

See also: [`start`](#cls-Microphone-start), [`stop`](#cls-Microphone-stop).

<a id="cls-Microphone-is_onset"></a>
## `Microphone.is_onset`

```py
Microphone.is_onset() -> 'bool'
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

See also: [`onsets`](#cls-Microphone-onsets), [`level`](#cls-Microphone-level).

<a id="cls-Microphone-key"></a>
## `Microphone.key`

```py
Microphone.key()
```

Not for a microphone, because it looks at a whole sound.

Use mic.capture(seconds).key() to look at what was heard.

**Raises.**

- `ValueError`: always, with a message that points to capture().

See also: [`capture`](#cls-Microphone-capture), [`chroma`](#cls-Microphone-chroma).

<a id="cls-Microphone-level"></a>
## `Microphone.level`

```py
Microphone.level() -> 'float'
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

See also: [`spectrum`](#cls-Microphone-spectrum), [`pitch`](#cls-Microphone-pitch), [`is_onset`](#cls-Microphone-is_onset).

<a id="cls-Microphone-onsets"></a>
## `Microphone.onsets`

```py
Microphone.onsets()
```

Not for a microphone, because it looks at a whole sound.

Use mic.capture(seconds).onsets() to look at what was heard.

**Raises.**

- `ValueError`: always, with a message that points to capture().

See also: [`capture`](#cls-Microphone-capture), [`is_onset`](#cls-Microphone-is_onset).

<a id="cls-Microphone-pitch"></a>
## `Microphone.pitch`

```py
Microphone.pitch() -> 'float | None'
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

See also: [`chroma`](#cls-Microphone-chroma), [`chord`](#cls-Microphone-chord), [`level`](#cls-Microphone-level).

<a id="cls-Microphone-spectrum"></a>
## `Microphone.spectrum`

```py
Microphone.spectrum(bands: 'int' = 32) -> 'list[float]'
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

See also: [`level`](#cls-Microphone-level), [`pitch`](#cls-Microphone-pitch), [`chroma`](#cls-Microphone-chroma).

<a id="cls-Microphone-start"></a>
## `Microphone.start`

```py
Microphone.start() -> 'None'
```

Start listening.

It forgets what it heard before. Calling it when it is already listening does nothing.

**Raises.**

- `RuntimeError`: if there is no microphone, or the computer will not let funground use it.

```py
from funground import sound

mic = sound.microphone()
mic.start()    # it begins to listen
print(mic.is_listening())
```

See also: [`stop`](#cls-Microphone-stop), [`is_listening`](#cls-Microphone-is_listening), [`capture`](#cls-Microphone-capture).

<a id="cls-Microphone-stop"></a>
## `Microphone.stop`

```py
Microphone.stop() -> 'None'
```

Stop listening, but keep what was heard, so that capture() still works.

```py
from funground import sound

mic = sound.microphone()
mic.start()
recording = mic.capture(2)
mic.stop()    # it stops listening, and can start again
print(mic.is_listening())
```

See also: [`start`](#cls-Microphone-start), [`capture`](#cls-Microphone-capture).

<a id="cls-Microphone-swara_histogram"></a>
## `Microphone.swara_histogram`

```py
Microphone.swara_histogram(sa) -> 'list[float]'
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

See also: [`tonic`](#cls-Microphone-tonic), [`sangeet.match_ragas`](the_sangeet_library.md#fn-sangeet-match_ragas).

<a id="cls-Microphone-tempo"></a>
## `Microphone.tempo`

```py
Microphone.tempo()
```

Not for a microphone, because it looks at a whole sound.

Use mic.capture(seconds).tempo() to look at what was heard.

**Raises.**

- `ValueError`: always, with a message that points to capture().

See also: [`capture`](#cls-Microphone-capture).

<a id="cls-Microphone-tonic"></a>
## `Microphone.tonic`

```py
Microphone.tonic() -> 'float | None'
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

See also: [`swara_histogram`](#cls-Microphone-swara_histogram), [`pitch`](#cls-Microphone-pitch), [`sangeet.match_ragas`](the_sangeet_library.md#fn-sangeet-match_ragas).
