<a id="the-sound-library"></a>
# The sound library

Part of the [API reference](../API.md).

```py
from funground import sound
```

New in 0.2 as a library; in 0.1 these were on `f`.

Two names lost the word the library already says:

- `f.create_sound` is now `sound.create`.
- `f.load_sound` is now `sound.load`.

<a id="fn-sound-load"></a>
## `sound.load`

```py
sound.load(path: 'str') -> 'Sound'
```

Read a sound file and return a sound.

A relative path is looked for next to your sketch file first, then in the current folder. With no sound device (or FUNGROUND_HEADLESS=1) it plays silently and keeps time.

| Argument | Meaning |
|---|---|
| `path` | a WAV, OGG or MP3 file. |

**Returns.** A Sound: play(), loop(), stop(), pause(), set_volume(v), is_playing(), duration(), current_time(), level(), spectrum(bands), pitch(), pan(p), reverb(amount), samples() and save(path).

**Raises.**

- `FileNotFoundError`: the file is not found in either place.
- `ValueError`: the file is not sound.

```py
from funground import sound

beep = sound.load("beep.wav")    # a file next to your sketch
beep.play()
print(beep.duration())
```

See also: [`create`](#fn-sound-create), [`tone`](#fn-sound-tone), [`note`](#fn-sound-note), [`draw_wave`](#fn-sound-draw_wave).

<a id="fn-sound-create"></a>
## `sound.create`

```py
sound.create(samples: 'Any', rate: 'int' = 44100) -> 'Sound'
```

Make a sound from a list of numbers.

It is an ordinary sound. Its samples() method gives the numbers back.

| Argument | Meaning |
|---|---|
| `samples` | a list of numbers from -1 to 1, one channel. Numbers outside that range are clipped. |
| `rate` | how many numbers make one second. The default is 44100. |

**Returns.** A Sound: play(), loop(), stop(), level(), spectrum(bands), samples() and so on.

**Raises.**

- `ValueError`: the list is empty or has things that are not numbers.

```py
import math
from funground import sound

s = sound.create([math.sin(i / 9) for i in range(44100)])    # one second of numbers
s.play()
print(s.duration())
```

See also: [`tone`](#fn-sound-tone), [`load`](#fn-sound-load), [`mix`](#fn-sound-mix).

<a id="fn-sound-tone"></a>
## `sound.tone`

```py
sound.tone(frequency: 'float', seconds: 'float', wave: 'CONSTANTS.WAVE' = 'sine', volume: 'float' = 0.5, attack: 'float' = 0.01, release: 'float' = 0.15, decay: 'float' = 0.15, sustain: 'float' = 0.7) -> 'Sound'
```

Make a sound that is one steady tone.

The loudness follows an envelope. It rises to full over the attack, falls to the sustain level over the decay, holds, and fades out over the last release seconds. If attack and release do not fit, they are made shorter. Noise repeats after random_seed().

| Argument | Meaning |
|---|---|
| `frequency` | the pitch, in hertz. |
| `seconds` | how long the sound lasts. |
| `wave` | "sine" (the default), "soft", "triangle", "square", "saw" or "noise". |
| `volume` | from 0 to 1. The default 0.5 is half, so sounds can play together without clipping. |
| `attack` | seconds to rise to full. The default is 0.01. |
| `release` | seconds to fade out at the end. The default is 0.15. |
| `decay` | seconds to fall to the sustain level. The default is 0.15. |
| `sustain` | the level held after the decay, 0 to 1. The default is 0.7. |

**The words for `wave`.**

| Word | What it does |
|---|---|
| `"sine"` | A pure, smooth tone with no overtones, like a tuning fork or a whistle. |
| `"square"` | Hollow and buzzy, like an old video game or a clarinet's low notes. |
| `"saw"` | Bright and brassy, the richest in overtones: a classic synthesiser sound. |
| `"triangle"` | Between sine and square: soft but a little reedy, like a flute. |
| `"soft"` | A sine with a few gentle overtones: warm and round, good for melodies. |
| `"noise"` | Random hiss with no pitch, like wind, the sea or a drum's snare. The frequency is ignored. |

**Returns.** A Sound: play(), loop(), stop(), level() and so on.

```py
from funground import sound

tone = sound.tone(440, 1, "square")    # 440 hertz, one second
tone.play()
print(tone.duration())
```

See also: [`note`](#fn-sound-note), [`pluck`](#fn-sound-pluck), [`melody`](#fn-sound-melody), [`create`](#fn-sound-create).

<a id="fn-sound-note"></a>
## `sound.note`

```py
sound.note(name: 'str', seconds: 'float', wave: 'CONSTANTS.WAVE' = 'sine', volume: 'float' = 0.5, attack: 'float' = 0.01, release: 'float' = 0.15, decay: 'float' = 0.15, sustain: 'float' = 0.7) -> 'Sound'
```

Make a sound that is one named note.

It takes the same options as tone().

| Argument | Meaning |
|---|---|
| `name` | a note name such as "A4" (440 hertz), "C#5" or "Bb3". |
| `seconds` | how long the sound lasts. |
| `wave` | "sine" (the default), "soft", "triangle", "square", "saw" or "noise". |
| `volume` | from 0 to 1. The default is 0.5. |
| `attack` | seconds to rise to full. The default is 0.01. |
| `release` | seconds to fade out at the end. The default is 0.15. |
| `decay` | seconds to fall to the sustain level. The default is 0.15. |
| `sustain` | the level held after the decay, 0 to 1. The default is 0.7. |

**The words for `wave`.**

| Word | What it does |
|---|---|
| `"sine"` | A pure, smooth tone with no overtones, like a tuning fork or a whistle. |
| `"square"` | Hollow and buzzy, like an old video game or a clarinet's low notes. |
| `"saw"` | Bright and brassy, the richest in overtones: a classic synthesiser sound. |
| `"triangle"` | Between sine and square: soft but a little reedy, like a flute. |
| `"soft"` | A sine with a few gentle overtones: warm and round, good for melodies. |
| `"noise"` | Random hiss with no pitch, like wind, the sea or a drum's snare. The frequency is ignored. |

**Returns.** A Sound: play(), loop(), stop(), level() and so on.

**Raises.**

- `ValueError`: the note name is not understood.

```py
from funground import sound

middle = sound.note("C4", 2, attack=0.5, sustain=1)
middle.play()
print(middle.duration())
```

See also: [`tone`](#fn-sound-tone), [`melody`](#fn-sound-melody), [`note_to_frequency`](#fn-sound-note_to_frequency).

<a id="fn-sound-pluck"></a>
## `sound.pluck`

```py
sound.pluck(name_or_frequency: 'float | str', seconds: 'float', volume: 'float' = 0.5) -> 'Sound'
```

Make a sound like a plucked string.

It dies away by itself. It repeats after random_seed().

| Argument | Meaning |
|---|---|
| `name_or_frequency` | a note name such as "E3", or a frequency in hertz. |
| `seconds` | how long the sound lasts. |
| `volume` | from 0 to 1. The default is 0.5. |

**Returns.** A Sound: play(), loop(), stop(), reverb() and so on.

```py
from funground import sound

string = sound.pluck("E3", 2)
string.play()
print(string.duration())
```

See also: [`tone`](#fn-sound-tone), [`note`](#fn-sound-note), [`drone`](#fn-sound-drone).

<a id="fn-sound-melody"></a>
## `sound.melody`

```py
sound.melody(text: 'str', tempo: 'float' = 120, wave: 'CONSTANTS.WAVE' = 'soft', sa: 'str | None' = None, tuning: 'CONSTANTS.TUNING' = 'equal', volume: 'float' = 0.5) -> 'Sound'
```

Make a sound from a string of notes.

Separate the tokens with spaces. A token is a note name, "-" for a rest, or "[C4 E4 G4]" for a chord. Add ":2" after a token for how many beats it lasts (1 if left off). Notes are smooth: each one fades out over 0.15 seconds while the next begins, so the sound lasts that much longer than its beats when it ends on a note. With sa given, the notes are sargam: S r R g G m M P d D n N, with ' for the octave above and a comma for the octave below. In sargam, "S~G" glides from S to G over the token's beats, and "(R)G" touches R for about 60 milliseconds and then plays G.

| Argument | Meaning |
|---|---|
| `text` | the notes, such as "C4 E4 G4:2 - [C4 E4 G4]:4". |
| `tempo` | beats a minute. The default is 120. |
| `wave` | the tone, as for tone(). The default is "soft". |
| `sa` | a note name such as "C4" that makes the notes sargam, with that note as Sa. The default None reads note names. |
| `tuning` | "equal" (the default) or "just". "just" uses just-intonation ratios from Sa, and needs sa. |
| `volume` | from 0 to 1. The default is 0.5. |

**The words for `wave`.**

| Word | What it does |
|---|---|
| `"sine"` | A pure, smooth tone with no overtones, like a tuning fork or a whistle. |
| `"square"` | Hollow and buzzy, like an old video game or a clarinet's low notes. |
| `"saw"` | Bright and brassy, the richest in overtones: a classic synthesiser sound. |
| `"triangle"` | Between sine and square: soft but a little reedy, like a flute. |
| `"soft"` | A sine with a few gentle overtones: warm and round, good for melodies. |
| `"noise"` | Random hiss with no pitch, like wind, the sea or a drum's snare. The frequency is ignored. |

**Returns.** A Sound: play(), loop(), stop() and so on.

**Raises.**

- `ValueError`: a token cannot be read. The message names it.

```py
from funground import sound

tune = sound.melody("C4 E4 G4:2 -", tempo=100)    # ":2" holds a note, "-" is a rest
tune.play()
print(tune.duration())
```

See also: [`note`](#fn-sound-note), [`sequence`](#fn-sound-sequence), [`mix`](#fn-sound-mix), [`sangeet.raga`](the_sangeet_library.md#fn-sangeet-raga).

<a id="fn-sound-sequence"></a>
## `sound.sequence`

```py
sound.sequence(*sounds: 'Sound') -> 'Sound'
```

Make a new sound that plays the given sounds one after another.

| Argument | Meaning |
|---|---|
| `sounds` | the sounds to join, in order. |

**Returns.** A Sound that lasts as long as all of them together.

```py
from funground import sound

both = sound.sequence(sound.note("C4", 1), sound.note("E4", 1))    # one after the other
both.play()
print(both.duration())
```

See also: [`mix`](#fn-sound-mix), [`melody`](#fn-sound-melody).

<a id="fn-sound-mix"></a>
## `sound.mix`

```py
sound.mix(*sounds: 'Sound') -> 'Sound'
```

Make a new sound that plays the given sounds together.

A soft limiter keeps the loudest moments at or below 0.9, so the sum never clips. Quiet sums are not changed.

| Argument | Meaning |
|---|---|
| `sounds` | the sounds to play together. |

**Returns.** A Sound as long as the longest of them.

```py
from funground import sound

chord = sound.mix(sound.note("C4", 2), sound.note("E4", 2), sound.note("G4", 2))    # all at once
chord.play()
print(chord.duration())
```

See also: [`sequence`](#fn-sound-sequence), [`chord_notes`](#fn-sound-chord_notes).

<a id="fn-sound-drone"></a>
## `sound.drone`

```py
sound.drone(sa: 'float | str', seconds: 'float', pattern: 'str' = "P S' S' S", volume: 'float' = 0.5) -> 'Sound'
```

Make a tanpura-like drone.

It is plucked strings that ring on, played in turn over and over. It loops smoothly with the sound's loop() method. It repeats after random_seed().

| Argument | Meaning |
|---|---|
| `sa` | the base note: a note name such as "D3", or a frequency in hertz. |
| `seconds` | how long the sound lasts. |
| `pattern` | the strings to pluck, as swaras. The default is "P S' S' S". It may start with m or N instead of P. |
| `volume` | its loudest point, 0 to 1. The default is 0.5. |

**Returns.** A Sound: loop(), play(), reverb() and so on.

```py
from funground import sound

drone = sound.drone("D3", 8)
drone.loop()    # plays again and again
print(drone.duration())
```

See also: [`pluck`](#fn-sound-pluck), [`sangeet.tala`](the_sangeet_library.md#fn-sangeet-tala), [`sangeet.raga`](the_sangeet_library.md#fn-sangeet-raga).

<a id="fn-sound-note_to_frequency"></a>
## `sound.note_to_frequency`

```py
sound.note_to_frequency(name: 'str', sa: 'str | None' = None) -> 'float'
```

Return the frequency of a note, in hertz.

| Argument | Meaning |
|---|---|
| `name` | a note name such as "A4". With sa given, a swara such as "G" or "N,". |
| `sa` | a note name such as "C4" that the swara is counted from. The default None reads an ordinary note name. |

**Returns.** The frequency in hertz. note_to_frequency("A4") is 440.

**Raises.**

- `ValueError`: the name is not understood.

```py
from funground import sound

print(sound.note_to_frequency("A4"))    # 440.0
```

See also: [`frequency_to_note`](#fn-sound-frequency_to_note), [`note`](#fn-sound-note), [`tone`](#fn-sound-tone).

<a id="fn-sound-frequency_to_note"></a>
## `sound.frequency_to_note`

```py
sound.frequency_to_note(hz: 'float', sa: 'str | None' = None) -> 'str'
```

Return the name of the note nearest to a frequency.

Sharps are used, such as "C#5".

| Argument | Meaning |
|---|---|
| `hz` | the frequency, in hertz. |
| `sa` | a note name such as "C4". With it, the answer is the nearest swara, such as "G'". The default None gives an ordinary note name. |

**Returns.** A note name, such as "A4".

```py
from funground import sound

print(sound.frequency_to_note(440))    # A4
```

See also: [`note_to_frequency`](#fn-sound-note_to_frequency).

<a id="fn-sound-chord_notes"></a>
## `sound.chord_notes`

```py
sound.chord_notes(name: 'str') -> 'list[str]'
```

Return the note names in a chord.

| Argument | Meaning |
|---|---|
| `name` | a note (with # or b), followed by nothing, m, dim, aug, 7, maj7 or m7. For example "C", "Am" or "Bdim". |

**Returns.** A list of note names, with sharps. chord_notes("C") is ["C", "E", "G"], and chord_notes("Am") is ["A", "C", "E"].

**Raises.**

- `ValueError`: the chord name is not understood.

```py
from funground import sound

print(sound.chord_notes("Am"))
```

See also: [`mix`](#fn-sound-mix), [`note`](#fn-sound-note).

<a id="fn-sound-microphone"></a>
## `sound.microphone`

```py
sound.microphone(name: 'str | None' = None) -> 'Microphone'
```

Make a microphone object for the computer's default input.

Call mic.start() to listen. While it listens, mic.level(), mic.spectrum(bands) and mic.pitch() work as they do on a sound. mic.capture(seconds) returns the last few seconds as a sound. It is never played back. With FUNGROUND_HEADLESS=1 it is silent and hears nothing. On a Mac, allow microphone access in System Settings.

| Argument | Meaning |
|---|---|
| `name` | part of the name of the input to use. The default None uses the default input. See microphones(). |

**Returns.** A Microphone: start(), stop(), is_listening(), level(), spectrum(bands), pitch(), capture(seconds), is_onset(), chroma() and chord().

**Raises.**

- `RuntimeError`: there is no microphone, or access is refused.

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

See also: [`microphones`](#fn-sound-microphones), [`draw_wave`](#fn-sound-draw_wave), [`draw_spectrum`](#fn-sound-draw_spectrum), [`draw_pitch_line`](#fn-sound-draw_pitch_line).

<a id="fn-sound-microphones"></a>
## `sound.microphones`

```py
sound.microphones() -> 'list[str]'
```

Return the names of the computer's microphones (inputs).

**Returns.** A list of names. Give part of one to microphone().

```py
from funground import sound

print(sound.microphones())    # the names of the microphones
```

See also: [`microphone`](#fn-sound-microphone).

<a id="fn-sound-draw_wave"></a>
## `sound.draw_wave`

```py
sound.draw_wave(source: 'Any', x: 'float', y: 'float', w: 'float', h: 'float') -> 'None'
```

Draw the wave of a sound, a microphone or a list of numbers.

It is drawn inside a box, with the current fill, stroke and transform. For a sound it shows the whole sound, with a line at the place it is playing. For a microphone it shows the last half second. A sound's shape is worked out once for each width, so it is quick.

| Argument | Meaning |
|---|---|
| `source` | a Sound, a Microphone or a list of numbers. |
| `x`, `y` | the top-left corner of the box. |
| `w`, `h` | the width and height of the box, in pixels. |

```py
import funground as f
from funground import sound

f.size(400, 300)
f.background("white")
song = sound.melody("C4 E4 G4 C5", tempo=120)
song.play()
sound.draw_wave(song, 20, 100, 360, 100)
```

See also: [`draw_spectrum`](#fn-sound-draw_spectrum), [`spectrogram`](#fn-sound-spectrogram), [`draw_pitch_line`](#fn-sound-draw_pitch_line).

<a id="fn-sound-draw_spectrum"></a>
## `sound.draw_spectrum`

```py
sound.draw_spectrum(source: 'Any', x: 'float', y: 'float', w: 'float', h: 'float', bands: 'int' = 32) -> 'None'
```

Draw bars for a spectrum, as it is now.

The bars stand on the bottom of a box, in the current style.

| Argument | Meaning |
|---|---|
| `source` | a Sound or a Microphone. |
| `x`, `y` | the top-left corner of the box. |
| `w`, `h` | the width and height of the box, in pixels. |
| `bands` | how many bars. The default is 32. |

```py
import funground as f
from funground import sound

f.size(400, 300)
mic = sound.microphone()
mic.start()

def draw():
    f.background("white")
    sound.draw_spectrum(mic, 20, 100, 360, 100)

f.run()
```

See also: [`draw_wave`](#fn-sound-draw_wave), [`spectrogram`](#fn-sound-spectrogram).

<a id="fn-sound-spectrogram"></a>
## `sound.spectrogram`

```py
sound.spectrogram(sound: 'Sound', width: 'int', height: 'int') -> 'Picture'
```

Make a picture of a whole sound.

Time goes across. Pitch goes up (about 40 hertz to 16 kilohertz, spaced like notes). Louder is brighter. The brightest colour is the current fill. It takes a moment (about a second for 10 seconds of sound at 400 by 200), so make it once, in setup().

| Argument | Meaning |
|---|---|
| `sound` | the Sound to look at. |
| `width`, `height` | the size of the picture, in pixels. |

**Returns.** A Picture. Draw it with image(), or save it.

```py
import funground as f
from funground import sound

f.size(400, 300)
f.background("white")
song = sound.melody("C4 E4 G4 C5", tempo=120)
pic = sound.spectrogram(song, 360, 200)
f.image(pic, 20, 20)
```

See also: [`draw_wave`](#fn-sound-draw_wave), [`draw_spectrum`](#fn-sound-draw_spectrum), [`image`](images_and_svg.md#fn-image).

<a id="fn-sound-draw_pitch_line"></a>
## `sound.draw_pitch_line`

```py
sound.draw_pitch_line(source: 'Any', x: 'float', y: 'float', w: 'float', h: 'float', seconds: 'float' = 5, low: 'str' = 'C3', high: 'str' = 'C6', sa: 'str | None' = None) -> 'None'
```

Draw the pitch of a sound or microphone as a scrolling line.

Call it once in every frame, because it reads source.pitch() each time. The line scrolls left. Faint guide lines are labelled with note names, or with swaras when sa is given. The line has a gap where pitch() is None.

| Argument | Meaning |
|---|---|
| `source` | a Sound or a Microphone. |
| `x`, `y` | the top-left corner of the box. |
| `w`, `h` | the width and height of the box, in pixels. |
| `seconds` | how much time the box shows. The default is 5. |
| `low` | the note at the bottom. The default is "C3". |
| `high` | the note at the top. The default is "C6". |
| `sa` | a note name such as "C4". With it the guide lines are swaras. The default None uses note names. |

```py
import funground as f
from funground import sound

f.size(400, 300)
mic = sound.microphone()
mic.start()

def draw():
    f.background("white")
    sound.draw_pitch_line(mic, 20, 20, 360, 150)

f.run()
```

See also: [`draw_wave`](#fn-sound-draw_wave), [`microphone`](#fn-sound-microphone), [`frequency_to_note`](#fn-sound-frequency_to_note).
