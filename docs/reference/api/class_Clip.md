<a id="cls-Clip"></a>
# `Clip`

Part of the [API reference](../API.md).

<p class="fg-since">Since 0.2.</p>

```py
Clip(width: int, height: int, fps: int, total: int, canvas) -> None
```

A few seconds of camera frames, kept in memory.

You get one from cam.record(). It fills while the sketch draws. When clip.done is True it is full. len(clip)
is how many frames it holds, clip.frame(i) is one of them as a picture, and clip.save("me.gif") writes it as
an animated GIF (or an MP4 on a computer with the video extra). Nothing is written to a file until you save.

```py
import funground as f
from funground import camera

f.size(400, 300)
clip = camera.load_clip("take.gif")    # a file next to your sketch

def draw():
    f.background("white")
    f.image(clip.frame(f.frame_count % len(clip)), 0, 0)
    if clip.done:
        clip.save("copy.gif")

f.run()
```

<a id="cls-Clip-done"></a>
## `Clip.done`

<p class="fg-since">Since 0.2.</p>

```py
Clip.done  # property
```

Whether the recording is over, so nothing more will be added.

It is True when the clip is full, or when clip.stop() or cam.stop() ended the recording early. Check
len(clip) to see how many frames it holds.

```py
import funground as f
from funground import camera

f.size(400, 300)
f.background("white")
clip = camera.load_clip("take.gif")
f.circle(200, 150, 160)
if clip.done:
    clip.save("copy.gif")
```

See also: [`save`](#cls-Clip-save).

<a id="cls-Clip-fps"></a>
## `Clip.fps`

<p class="fg-since">Since 0.2.</p>

```py
Clip.fps  # property
```

The clip's frame rate: the sketch's frame rate when it was recorded.

A slow computer or phone may have drawn fewer frames than that. save() still writes the clip at the speed it
was filmed.

```py
from funground import camera

clip = camera.load_clip("take.gif")
print(clip.fps)    # frames a second
```

See also: [`done`](#cls-Clip-done).

<a id="cls-Clip-frame"></a>
## `Clip.frame`

<p class="fg-since">Since 0.2.</p>

```py
Clip.frame(i: int) -> Picture
```

Make a picture from one frame of the clip.

| Argument | Meaning |
|---|---|
| `i` | the frame number. 0 is the first. A negative number counts from the end, so -1 is the last. |

**Returns.** a new Picture.

**Raises.**

- `IndexError`: if there is no frame i.

```py
import funground as f
from funground import camera

f.size(400, 300)
clip = camera.load_clip("take.gif")
first = clip.frame(0)
last = clip.frame(-1)    # -1 is the last one
f.image(first, 0, 0, 200, 150)
f.image(last, 200, 150, 200, 150)
```

See also: [`save`](#cls-Clip-save), [`done`](#cls-Clip-done).

<a id="cls-Clip-is_paused"></a>
## `Clip.is_paused`

<p class="fg-since">Since 0.2.</p>

```py
Clip.is_paused() -> bool
```

Whether the recording is paused.

**Returns.** True after pause() until resume(), otherwise False.

```py
from funground import camera

clip = camera.load_clip("take.gif")
label = "Resume" if clip.is_paused() else "Pause"
print(label)
```

See also: [`pause`](#cls-Clip-pause), [`resume`](#cls-Clip-resume), [`done`](#cls-Clip-done).

<a id="cls-Clip-pause"></a>
## `Clip.pause`

<p class="fg-since">Since 0.2.</p>

```py
Clip.pause() -> None
```

Hold the recording: no frames are kept until resume().

The time a clip can hold only counts the frames it keeps, so a paused clip waits as long as you like. Pausing a
clip that is done does nothing.

```py
from funground import camera

clip = camera.load_clip("take.gif")
clip.pause()
print(clip.is_paused())    # True
```

See also: [`resume`](#cls-Clip-resume), [`is_paused`](#cls-Clip-is_paused), [`stop`](#cls-Clip-stop).

<a id="cls-Clip-resume"></a>
## `Clip.resume`

<p class="fg-since">Since 0.2.</p>

```py
Clip.resume() -> None
```

Go on recording after pause().

```py
from funground import camera

clip = camera.load_clip("take.gif")
clip.pause()
clip.resume()
print(clip.is_paused())    # False
```

See also: [`pause`](#cls-Clip-pause), [`is_paused`](#cls-Clip-is_paused).

<a id="cls-Clip-save"></a>
## `Clip.save`

<p class="fg-since">Since 0.2.</p>

```py
Clip.save(path: str) -> None
```

Write the frames kept so far to a file.

The file type comes from the name. A .gif is an endless animation and works everywhere. An .mp4 is a movie:
it works on a computer with the video extra (pip install funground[video]), not in the browser. It writes a
new file. The clip plays at the speed it was filmed, also when the computer or phone was slow and kept fewer
frames.

| Argument | Meaning |
|---|---|
| `path` | the file name, such as "me.gif". |

**Raises.**

- `ValueError`: if the name does not end in a type that works, or the clip has no frames yet.
- `RuntimeError`: if the computer has nothing to write that type with.

```py
from funground import camera

clip = camera.load_clip("take.gif")
clip.save("copy.gif")    # writes a new file
print(len(clip))
```

See also: [`frame`](#cls-Clip-frame), [`done`](#cls-Clip-done).

<a id="cls-Clip-stop"></a>
## `Clip.stop`

<p class="fg-since">Since 0.2.</p>

```py
Clip.stop() -> None
```

End the recording now, before its time is up.

The frames kept so far stay, and clip.done becomes True. The camera stays on. Use it for a record button that
you press again to stop: record the longest clip you allow, and stop it when the button is pressed.

```py
from funground import camera

clip = camera.load_clip("take.gif")
clip.stop()    # no more frames are added
clip.save("take_copy.gif")
print(len(clip))
```

See also: [`done`](#cls-Clip-done), [`save`](#cls-Clip-save), `record`.
