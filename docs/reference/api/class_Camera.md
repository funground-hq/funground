<a id="cls-Camera"></a>
# `Camera`

Part of the [API reference](../API.md).

<p class="fg-since">Since 0.2.</p>

```py
Camera(device_name: 'str | None', canvas=None, silent: 'bool' = False) -> 'None'
```

A camera that your sketch can look through.

You get one from camera.open(). Nothing opens until you call start(). Then the computer (or the browser) asks
permission the first time, and frames begin to arrive.

Use it like a picture: f.image(cam, 0, 0) draws its latest frame. cam.picture() gives you a still copy, to read
pixels with get() or to change. cam.save("me.png") writes a photo. cam.record(3) keeps the next three seconds as
a clip you can save as a GIF.

The frame is taken once before each draw(), so everything you do in one frame sees the same picture. Before the
first frame arrives, f.image(cam) draws nothing and cam.picture() is black, so use is_ready() to know when to
start. Every frame keeps its shape: if the camera's picture has another shape than the size you asked for, it is
cut evenly from the sides that are too long, then scaled to that size. By default it is flipped left to right
like a mirror.
Frames stay on your computer: funground never sends them anywhere. With FUNGROUND_HEADLESS=1 a camera opens
nothing and is never ready.

```py
import funground as f
from funground import camera

f.size(400, 300)
cam = camera.open()
cam.start()

def draw():
    f.background("black")
    if cam.is_ready():
        f.image(cam, 0, 0)
    else:
        f.fill("white")
        f.text("Waiting for the camera", 20, 40)

f.run()
```

<a id="cls-Camera-height"></a>
## `Camera.height`

<p class="fg-since">Since 0.2.</p>

```py
Camera.height  # property
```

The height of every frame, in pixels: the size asked in start(), or 480 before that.

```py
from funground import camera

cam = camera.open()
cam.start()
print(cam.width, cam.height)
```

See also: [`width`](#cls-Camera-width), [`start`](#cls-Camera-start).

<a id="cls-Camera-is_ready"></a>
## `Camera.is_ready`

<p class="fg-since">Since 0.2.</p>

```py
Camera.is_ready() -> 'bool'
```

Whether a frame has arrived.

**Returns.** True once the camera is started and its first frame has come, otherwise False. It stays False if you refuse permission, and always with FUNGROUND_HEADLESS=1.

```py
import funground as f
from funground import camera

f.size(400, 300)
cam = camera.open()
cam.start()

def draw():
    f.background("white")
    f.fill("black")
    if not cam.is_ready():
        f.text("Waiting for the camera", 20, 40)

f.run()
```

See also: [`start`](#cls-Camera-start), [`picture`](#cls-Camera-picture).

<a id="cls-Camera-picture"></a>
## `Camera.picture`

<p class="fg-since">Since 0.2.</p>

```py
Camera.picture() -> "'Picture'"
```

Make a still picture from the latest frame.

It is a new, ordinary picture that is yours to keep: later frames do not change it. Read its pixels with
get(x, y), change them, filter it, or draw on it. Before the first frame it is black, at the size you asked.

**Returns.** a new Picture, as wide and high as the camera's frames.

```py
import funground as f
from funground import camera

f.size(400, 300)
f.background("white")
cam = camera.open()
cam.start()
if cam.is_ready():
    shot = cam.picture()    # a still copy
    f.fill(shot.get(100, 100))    # the colour of one pixel
f.circle(200, 150, 160)
```

See also: [`save`](#cls-Camera-save), [`is_ready`](#cls-Camera-is_ready), [`image`](images_and_svg.md#fn-image).

<a id="cls-Camera-record"></a>
## `Camera.record`

<p class="fg-since">Since 0.2.</p>

```py
Camera.record(seconds: 'float') -> "'Clip'"
```

Start keeping the frames of the next few seconds.

It returns a clip at once, and the clip fills as the sketch draws. One frame is kept for each frame the
sketch draws while the camera is ready, so a full clip holds seconds times the frame rate. The clip is held
in memory, so it is limited to 10 seconds. Nothing is written until you call clip.save().

| Argument | Meaning |
|---|---|
| `seconds` | how long to record, more than 0 and at most 10. |

**Returns.** a Clip that is empty now and full after the time has passed. Check clip.done.

**Raises.**

- `ValueError`: if seconds is not more than 0 and at most 10. The message says how much memory a longer clip needs.
- `RuntimeError`: if the camera is not started.

```py
import funground as f
from funground import camera

f.size(400, 300)
cam = camera.open()
cam.start()
clip = cam.record(3)    # keep three seconds

def draw():
    f.background("white")
    f.fill("black")
    if clip.done:
        clip.save("me.gif")
        f.text("Saved me.gif", 20, 40)
    else:
        f.text("Recording...", 20, 40)

f.run()
```

See also: `Clip`, [`stop`](#cls-Camera-stop), [`save`](#cls-Camera-save).

<a id="cls-Camera-save"></a>
## `Camera.save`

<p class="fg-since">Since 0.2.</p>

```py
Camera.save(path: 'str') -> 'None'
```

Save the latest frame as a photo.

The file type comes from the name: .png, or .jpg (a .jpg needs Pillow: pip install funground[extras]). It
writes a new file. Before the first frame the photo is black.

| Argument | Meaning |
|---|---|
| `path` | the file name, such as "me.png". |

**Raises.**

- `ValueError`: if the name does not end in .png, .jpg or .jpeg.
- `RuntimeError`: for a .jpg, if Pillow is not installed.

```py
import funground as f
from funground import camera

f.size(400, 300)
f.background("white")
cam = camera.open()
cam.start()
f.circle(200, 150, 160)
if cam.is_ready():
    cam.save("me.png")    # writes a photo
```

See also: [`picture`](#cls-Camera-picture), [`record`](#cls-Camera-record).

<a id="cls-Camera-start"></a>
## `Camera.start`

<p class="fg-since">Since 0.2.</p>

```py
Camera.start(width: 'int' = 640, height: 'int' = 480, mirror: 'bool' = True) -> 'None'
```

Open the camera.

The computer or the browser may ask your permission first. Frames keep their shape: a picture of another
shape is cut evenly from its long sides, then scaled to width and height. So your layout never depends on the
camera. Call it again with other numbers to change the size. The camera closes when you call stop() and when
the sketch ends.

| Argument | Meaning |
|---|---|
| `width`, `height` | the size of every frame in pixels, whole numbers above 0. |
| `mirror` | True (the default) flips each frame left to right, like a mirror. False shows what the camera sees. |

**Raises.**

- `ValueError`: if width or height is not a whole number above 0.
- `RuntimeError`: if the camera is busy, or the computer will not let funground use it.

```py
from funground import camera

cam = camera.open()
cam.start(320, 240)    # ask for a size
print(cam.is_ready())
```

See also: [`stop`](#cls-Camera-stop), [`is_ready`](#cls-Camera-is_ready), [`picture`](#cls-Camera-picture).

<a id="cls-Camera-stop"></a>
## `Camera.stop`

<p class="fg-since">Since 0.2.</p>

```py
Camera.stop() -> 'None'
```

Let go of the camera, so its light goes off.

A recording that is still going ends early, and what it kept stays. After stop(), is_ready() is False and
f.image(cam) draws nothing, until you call start() again. funground calls it when a sketch ends.

```py
from funground import camera

cam = camera.open()
cam.start()
cam.stop()    # the light goes off
print(cam.is_ready())
```

See also: [`start`](#cls-Camera-start), [`record`](#cls-Camera-record).

<a id="cls-Camera-width"></a>
## `Camera.width`

<p class="fg-since">Since 0.2.</p>

```py
Camera.width  # property
```

The width of every frame, in pixels: the size asked in start(), or 640 before that.

```py
from funground import camera

cam = camera.open()
cam.start()
print(cam.width, cam.height)
```

See also: [`height`](#cls-Camera-height), [`start`](#cls-Camera-start).
