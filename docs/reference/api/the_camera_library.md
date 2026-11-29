<a id="the-camera-library"></a>
# The camera library

Part of the [API reference](../API.md).

```py
from funground import camera
```

New in 0.2.

<a id="fn-camera-open"></a>
## `camera.open`

```py
camera.open(name: 'str | None' = None) -> 'Camera'
```

Make a camera object for the computer's default camera.

Nothing opens, and no light comes on, until you call cam.start(). Then use it like a picture: f.image(cam, 0, 0) draws its latest frame. cam.picture() gives a still copy whose pixels you can read with get(), cam.save("me.png") writes a photo, and cam.record(3) keeps three seconds as a clip you can save as a GIF. Frames stay on your computer. In the browser, press Play and allow the camera when it asks. On a Mac, the desktop camera does not work yet: run the sketch on the website. With FUNGROUND_HEADLESS=1 the camera opens nothing and is never ready.

| Argument | Meaning |
|---|---|
| `name` | part of the name of the camera to use. The default None uses the first camera. See names(). In the browser the browser chooses, so leave it out. |

**Returns.** A Camera: start(width, height, mirror), stop(), is_ready(), width, height, picture(), save(path) and record(seconds).

**Raises.**

- `ValueError`: name is not text.
- `RuntimeError`: there is no camera, no camera has that name, or this is a Mac desktop.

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

See also: [`names`](#fn-camera-names), [`load_clip`](#fn-camera-load_clip), [`image`](images_and_svg.md#fn-image), [`load_image`](images_and_svg.md#fn-load_image).

<a id="fn-camera-names"></a>
## `camera.names`

```py
camera.names() -> 'list[str]'
```

Return the names of the computer's cameras.

The list is empty in the browser, where the browser chooses the camera, and on a Mac desktop.

**Returns.** A list of names. Give part of one to open().

```py
from funground import camera

print(camera.names())    # the names of the cameras
```

See also: [`open`](#fn-camera-open).

<a id="fn-camera-load_clip"></a>
## `camera.load_clip`

```py
camera.load_clip(path: 'str') -> 'Clip'
```

Read an animated GIF or WebP file and return it as a clip.

It is the same kind of clip that cam.record() gives, so a take saved from the photo booth can come back in another
sketch: len(clip) counts its frames, clip.frame(i) is one of them as a picture, and clip.fps is how many frames a
second it plays. A relative path is found next to the sketch file first, then in the current folder. A still
picture gives a clip of one frame. The frame rate comes from the file's frame times; when they differ, the middle
one is used.

| Argument | Meaning |
|---|---|
| `path` | the file name, such as "take.gif". |

**Returns.** A Clip that is complete: clip.done is True.

**Raises.**

- `FileNotFoundError`: there is no such file.
- `ValueError`: the file is not a picture funground can read, or it is an SVG file.

```py
import funground as f
from funground import camera

f.size(400, 300)
take = camera.load_clip("take.gif")    # a file next to your sketch

def draw():
    f.image(take.frame(f.frame_count % len(take)), 0, 0)

f.run()
```

See also: [`open`](#fn-camera-open), [`load_image`](images_and_svg.md#fn-load_image).
