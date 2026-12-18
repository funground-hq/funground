# funground Examples Gallery

Every picture below is made by running the example beside it — `python tools/make_gallery.py`
regenerates them. Each example is a complete sketch: copy it into a file and run it.

Browse these examples interactively: `python -m funground.gallery`

## Basics

### Your first sketch

![Your first sketch](images/basics-01_first_sketch.png)

A window, a background and one circle: the three lines every sketch starts from.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- import funground as f gives you every drawing command, written with an f. in front, like f.circle().
- setup() runs once. f.size(640, 400) makes a window 640 pixels wide and 400 tall.
- draw() runs again and again. f.background("white") paints the whole window first.
- f.fill("tomato") sets the colour for the shapes after it. A colour name is enough.
- f.circle(320, 200, 120) draws a circle. The first two numbers are its centre (x across, y down, from the top-left corner). The last is its width.
- f.run() at the bottom starts the sketch.

**Make it yours**

- Change "tomato" to another colour name, such as "teal" or "gold".
- Change the 120 in f.circle() to make the circle bigger or smaller.
- Move the circle: change 320 and 200. Bigger x goes right, bigger y goes down.
- Draw a second shape after the circle, such as f.rect(40, 40, 100, 60).
- Follow the mouse: use f.mouse_x and f.mouse_y in place of 320 and 200.

</details>

Source: [`examples/gallery/basics/01_first_sketch.py`](../../examples/gallery/basics/01_first_sketch.py)

### setup() once, draw() every frame

![setup() once, draw() every frame](images/basics-02_setup_and_draw.png)

setup() runs once; draw() runs again and again. A gold dot walks across the window, one step every frame, and the frame number is written in the corner.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- setup() runs once, before anything is drawn. Here it calls f.size() to make the window.
- draw() runs again and again, many times a second. Each run is one frame.
- f.frame_count counts the frames, so it is a clock. The dot's x is (40 + f.frame_count * 8) % f.width, and the % brings it back to the left edge.
- f.background() paints the whole window at the start of every frame. That wipes the last dot, so it looks as if one dot moves.
- f.fill(), f.no_stroke() and f.circle() set the style and draw the dot. A style stays until you change it.
- f.run() at the bottom starts the sketch, and f.stop() ends it after 600 frames.

**Make it yours**

- Change the 8 in the x line: a smaller number is slower, a bigger one is faster.
- Change the colours. Try f.background("tomato") and f.fill("white"), or any other colour name.
- Swap f.circle() for f.rect() or f.ellipse() and see how the dot changes.
- Draw a second dot that walks the other way: use f.width - x for its x.
- Move the dot up and down as well. Use math.sin(f.frame_count * 0.1) in the y value, with import math at the top.

</details>

Source: [`examples/gallery/basics/02_setup_and_draw.py`](../../examples/gallery/basics/02_setup_and_draw.py)

### A script: draw once, no draw() needed

![A script: draw once, no draw() needed](images/basics-03_a_script.png)

Not every picture moves. A script has no functions: f.size() makes the canvas, the lines after it draw on it, f.save() writes a file at once, and f.show() opens a window to look at it.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- There is no setup() and no draw(). The lines run once, from top to bottom.
- f.size() makes the canvas. After that, each line draws on top of the ones before it.
- Order matters. The sea is drawn after the sun, so it covers the bottom of the sun.
- f.fill() and f.stroke() set the style for what follows. f.no_stroke() switches the outline off.
- f.circle(), f.rect(), f.quad(), f.triangle(), f.line() and f.text() draw the sun, sea, boat and words.
- f.save("a_script.pdf") writes the picture to a file. f.show() opens a window with it.

**Make it yours**

- Change the sky: f.background("lightskyblue") takes any colour name.
- Move the sun with the two numbers after 470 in the f.circle() lines. Move both circles together.
- Save as a different kind of file: use "a_script.png" or "a_script.svg" in f.save().
- Add a second boat: copy the hull, mast and sail lines and change the numbers.
- Add stars with f.circle() before the sea is drawn, or change the words in f.text().

</details>

Source: [`examples/gallery/basics/03_a_script.py`](../../examples/gallery/basics/03_a_script.py)

### Writing without f.

![Writing without f.](images/basics-04_without_f.png)

The same kind of sketch as the others, written in the shorter style: from funground import * brings every funground name into the file, so circle() needs no f. in front. A night sky of single-pixel stars, a moon that rises frame by frame, and a soft glow over everything.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- from funground import * at the top replaces import funground as f. Then size(), circle() and the rest are written on their own, and so are width, height and frame_count, which funground keeps up to date for you.
- Four funground names are left out, because they would hide Python's own: set, filter, exit and random. This style uses their other names, which work with f. too: set_pixel(), apply_filter(), stop() and random_number().
- random_seed(5) in setup() makes random_number() give the same sky every time.
- set_pixel() makes one pixel a colour: each star is one pixel.
- apply_filter("blur", 2) softens everything drawn before it, so the moon glows. The stars come after it, so they stay sharp.
- run() at the bottom starts the sketch, as f.run() does.

**Make it yours**

- Change STARS for a busier or emptier sky.
- Change the 2 in apply_filter("blur", 2), or try apply_filter("invert").
- Give every star a random colour: set_pixel(x, y, random_number(255), 200, 255).
- Rewrite another gallery example in this style.

</details>

Source: [`examples/gallery/basics/04_without_f.py`](../../examples/gallery/basics/04_without_f.py)

### Where things are: a map of the canvas

![Where things are: a map of the canvas](images/basics-05_where_things_are.png)

What you see: a map of the drawing area, 640 pixels wide and 400 high. A light grid has a line every 50 pixels. The numbers along the top and left edges count pixels. Marks and labels show the origin, the centre and the bottom-right corner.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.size() sets the width and the height. f.width and f.height give the two numbers back.
- The point (0, 0), called the origin, is the top-left corner. x grows to the right. y grows down, which is the other way round from a graph in maths class.
- The centre is (f.width / 2, f.height / 2). The bottom-right corner is (f.width, f.height).
- f.line() draws the grid with a loop. f.text() writes the numbers and labels.
- f.circle() marks the points. f.triangle() makes the arrow heads.
- f.text_align() says which point of the text the position means. Here it keeps the corner label inside the window.

**Make it yours**

- Change 50 in the two grid loops to 25 or 100 and watch the grid change.
- Change the numbers in f.size(). The centre and the corner labels move with it.
- Mark the top-right corner with a circle. Its position is (f.width, 0).
- Draw a circle at x = 100 and y = 300. Is it where you expected?
- Change the colour of the grid with f.stroke().

</details>

Source: [`examples/gallery/basics/05_where_things_are.py`](../../examples/gallery/basics/05_where_things_are.py)

### Read the mouse position

![Read the mouse position](images/basics-06_mouse_position.png)

Move the mouse over the window. A cross follows it, and a label next to it shows its x and y. Near the right or bottom edge the label moves to the other side, so you can always read it.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.mouse_x and f.mouse_y are the position of the mouse, in the same pixels as the drawing.
- (0, 0) is the top-left corner. x grows to the right and y grows down.
- f.line() draws the two lines of the cross, through the mouse position.
- f.text() writes the label. The text f"x = {x}, y = {y}" puts the two numbers into it.
- f.text_width() measures the label, so the sketch knows when it would run off the window.
- draw() runs again and again, so the cross and the numbers keep up with the mouse.

**Make it yours**

- Change "x = " to something else, or round the numbers with int().
- Change the colours of the cross and the label.
- Draw a circle at the mouse with f.circle() instead of a cross.
- Show the position as a fraction of the window: f.mouse_x / f.width.
- Draw a second cross at the opposite point: f.width - f.mouse_x and f.height - f.mouse_y.

</details>

Source: [`examples/gallery/basics/06_mouse_position.py`](../../examples/gallery/basics/06_mouse_position.py)

## Shapes

### The basic shapes

![The basic shapes](images/shapes-01_basic_shapes.png)

rect is placed by its top-left corner; circle and ellipse by their centre. line joins two points; point is a dot in the stroke colour.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.rect(x, y, width, height) starts at the top-left corner and goes right and down.
- f.circle(x, y, diameter) and f.ellipse(x, y, width, height) are placed by their centre.
- f.fill() sets the inside colour. It stays until you change it, so each shape sets its own.
- f.line(x1, y1, x2, y2) joins two points. It is drawn with the stroke colour and f.stroke_width().
- f.point() draws one dot in the stroke colour. The loop makes a row of them, 60 pixels apart.

**Make it yours**

- Change the numbers on the rect line and see which one moves it and which one resizes it.
- Make the dots bigger or smaller with the f.stroke_width(12) line before the loop.
- Change the step in range(60, 600, 60) to 30 for a closer row of dots.
- Add f.no_fill() before the circle to see only its outline.
- Add a second line with a different f.stroke() colour.

</details>

Source: [`examples/gallery/shapes/01_basic_shapes.py`](../../examples/gallery/shapes/01_basic_shapes.py)

### More shapes

![More shapes](images/shapes-02_more_shapes.png)

square, triangle, quad and polygon for straight-sided shapes; arc for part of an ellipse, with angles in degrees turning clockwise from the right, in three modes: open, chord and pie.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.square(x, y, size) is placed by its top-left corner. f.triangle() takes three corners and f.quad() takes four.
- f.polygon() takes a list of (x, y) points and joins them in order. It can have any number of corners.
- f.arc(x, y, width, height, start, stop) draws part of an ellipse. Angles are in degrees. 0 points right and the angle grows clockwise.
- The last, optional, value of f.arc() is the mode. "open" leaves the ends loose, "chord" joins them with a straight line, and "pie" joins them to the centre.
- The stroke and fill are set once at the top. They stay the same for every shape.

**Make it yours**

- Change 270 in the f.arc() lines to make a bigger or smaller slice. Try 90 or 180.
- Change the start angle from 0 to 45 to turn the slice round.
- Add a corner to the f.polygon() list to make a six-sided shape.
- Move one point of the f.quad() and see how the shape bends.
- Use f.no_stroke() or a new f.stroke() colour above the shapes.

</details>

Source: [`examples/gallery/shapes/02_more_shapes.py`](../../examples/gallery/shapes/02_more_shapes.py)

### Placing shapes by their centre or corners

![Placing shapes by their centre or corners](images/shapes-03_modes.png)

The same four numbers, drawn under each drawing mode. The red dot marks (x, y) in every box. rect_mode and ellipse_mode have four modes each. image_mode has three.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- A shape is given four numbers. A mode decides what they mean. The default for f.rect() is "corner": x, y is the top-left corner, then width and height.
- f.rect_mode() and f.ellipse_mode() take "corner", "corners", "center" or "radius". "corners" reads the last two numbers as a second corner. "radius" reads them as half the width and half the height.
- f.image_mode() has "corner", "corners" and "center". The picture comes from f.create_graphics().
- f.saved_state() puts back the style, the mode and the moved origin at the end of each box. One mode does not leak into the next box.
- f.translate() moves the origin to each box, so every box can use the same X and Y.

**Make it yours**

- Change X, Y, A and B at the top. Every box changes at once.
- Try A = 120 and B = 90. In "corners" mode they now work as the second corner.
- Add another box: copy one of the loop blocks and use a new colour with f.rect_mode("center").
- Call f.rect_mode("center") once, before the loops, and see how the plain f.rect() calls change.
- Change the colours in make_picture() and watch the image boxes.

</details>

Source: [`examples/gallery/shapes/03_modes.py`](../../examples/gallery/shapes/03_modes.py)

### Rounded corners

![Rounded corners](images/shapes-04_rounded.png)

Give rect() or square() one more number and every corner is rounded by that radius. Give it four numbers and each corner gets its own radius. They go clockwise, starting at the top left. A radius that is too big is cut down to fit.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.rect(x, y, width, height, radius) rounds every corner by one radius. f.square() works the same.
- With four radii, as in f.rect(30, 130, 260, 120, 30, 30, 30, 4), each corner has its own. They go clockwise from the top left.
- A radius bigger than the shape allows is cut down to fit. That is why 999 gives a pill shape.
- f.shadow() adds a soft shadow to what you draw next, and f.no_shadow() switches it off again.
- f.path().rect() makes a rounded rectangle as a path, and the | operator joins it to a circle into one shape. f.draw_path() draws it.

**Make it yours**

- Change the 12 on the second button to a bigger or smaller radius.
- Change the four radii on the speech bubble. Try 4, 30, 30, 30 to move the tail.
- Change the shadow: f.shadow(6, 8, blur=10) takes how far right, how far down, and how soft.
- Join the path to the circle with & in place of |, to keep only the part where they overlap.
- Add a button of your own with f.rect(x, y, 160, 60, 20) and f.text() on top.

</details>

Source: [`examples/gallery/shapes/04_rounded.py`](../../examples/gallery/shapes/04_rounded.py)

## Colour

### Four ways to say a colour

![Four ways to say a colour](images/colour-01_colour_forms.png)

A name, an (r, g, b) tuple from 0 to 255, a hex string, or an (r, g, b, a) tuple whose last number is the opacity. Overlapping translucent circles mix.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.fill() takes a colour in several forms. A name like "tomato" is the easiest to read.
- A tuple (red, green, blue) has three numbers from 0 to 255. (0, 180, 100) is mostly green.
- A hex string like "#6A5ACD" is the same three numbers, written in base 16.
- "gray50" is a grey name. The number goes from 0 (black) to 100 (white).
- A fourth number is opacity. 255 is solid and 0 is invisible. Where the three translucent circles overlap, the colours mix.

**Make it yours**

- Change the numbers in (0, 180, 100) and see what each one does. Try (255, 255, 0).
- Try another name in f.fill("tomato"), for example "coral", "navy" or "gold".
- Change 120 in the circles' opacity. A smaller number lets more of the white show through.
- Use f.fill(200) for a grey: one number is enough.
- Add a fourth circle with a new colour in the middle of the other three.

</details>

Source: [`examples/gallery/colour/01_colour_forms.py`](../../examples/gallery/colour/01_colour_forms.py)

### Hue-based colour: hsb, hsl and colour objects

![Hue-based colour: hsb, hsl and colour objects](images/colour-02_hsb_and_hsl.png)

f.hsb(hue, saturation, brightness) and f.hsl(hue, saturation, lightness) make colours by hue: 0 red, 120 green, 240 blue, and around again. By default a tuple means red, green, blue. f.color() makes a colour you can read (.hue, .brightness ...), and lerp_color mixes two colours.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- A hue is a place on the colour wheel, from 0 to 360 degrees. f.hsb(i * 15, 90, 95) steps round the wheel to make the top strip.
- f.hsl() is like f.hsb(), but its third number is lightness. 0 is black, 50 is the pure colour and 100 is white. The second strip keeps one hue and changes only that number.
- f.color() makes a colour object. It has parts you can read: .red, .green, .blue, .alpha, .hue, .saturation, .brightness and .lightness. The two text lines print them.
- f.lerp_color(start, end, amount) mixes two colours. 0 gives the first, 1 gives the second and 0.5 is halfway. The row of circles uses it.
- The last circle uses f.frame_count in the hue, so it slowly cycles. The hue wraps after 360.

**Make it yours**

- Change the 200 in f.hsl(200, 70, i * 10) to another hue, such as 0 or 120.
- Lower the 90 in f.hsb(i * 15, 90, 95) to make a paler wheel.
- Change "tomato" and "royalblue" to other colours and see the blend.
- Make the last circle change faster: change the 4 in f.frame_count * 4.
- Print another reading of tomato, such as tomato.hue, with a new f.text() line.

</details>

Source: [`examples/gallery/colour/02_hsb_and_hsl.py`](../../examples/gallery/colour/02_hsb_and_hsl.py)

### Gradients

![Gradients](images/colour-03_gradients.png)

f.linear_gradient() blends colours along a line; f.radial_gradient() blends them outward from a centre. Either can be used wherever a colour goes - fill, stroke or background - and it follows f.translate() and f.rotate() like any shape. Saved as PDF or SVG, it stays smooth.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.linear_gradient(x1, y1, x2, y2, colours) blends along the line from one point to the other. The sky runs from the top (0, 0) to the bottom (0, 400).
- f.radial_gradient(x, y, radius, colours, stops=...) blends outward from a centre. The sun goes from yellow at the middle to a see-through orange at the edge.
- stops=[0, 0.5, 1] says where along the way each colour sits. Without it, colours are spread evenly.
- A gradient is used like any colour: f.background(sky), f.fill(sun) and f.stroke(...) all take one.
- A gradient is drawn in the shape's own coordinates, so it moves and turns with f.translate() and f.rotate(). That is why the small rectangle at the right keeps its blend as it turns.

**Make it yours**

- Change the colour names in the sky list. Add a fourth colour to make a longer blend.
- Move the stops in the sun: try stops=[0, 0.2, 1] for a smaller bright centre.
- Make the sky run sideways: use f.linear_gradient(0, 0, 640, 0, ...).
- Change the 30 in f.rotate(30) to turn the small rectangle more.
- Give the hills a different gradient, such as ["seagreen", "black"].

</details>

Source: [`examples/gallery/colour/03_gradients.py`](../../examples/gallery/colour/03_gradients.py)

### Colour mode

![Colour mode](images/colour-04_color_mode.png)

f.color_mode() changes how a tuple of numbers is read as a colour. In "hsb" mode the three numbers are hue, saturation and brightness. In "rgb" mode with a range of 1, red, green and blue run from 0 to 1 instead of 0 to 255. Names like "tomato" and hex strings like "#FF6347" are not changed. Each mode remembers its own ranges.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.color_mode("hsb", 360, 100, 100) says that a tuple is hue, saturation and brightness. The three numbers are the top of each range.
- With one number, f.color_mode("hsb", 1), every part runs from 0 to 1 instead.
- f.color_mode("rgb", 1) reads a tuple as red, green and blue from 0 to 1.
- The mode stays until you change it. The last f.color_mode("rgb", 255) puts back the default.
- A name like "tomato" reads the same in every mode. Only tuples and plain numbers are affected.

**Make it yours**

- Change the 85 in the first band's tuple for a paler or stronger colour. Try 40.
- Change 95 to make the first band darker or lighter.
- Add a band of your own after the first color_mode line, such as f.fill((i * 360 / 32, 100, 50)).
- In the "rgb", 1 section, change 0.2 to see how the green part changes the blend.
- Try f.color_mode("hsb", 100) and give each part a number from 0 to 100.

</details>

Source: [`examples/gallery/colour/04_color_mode.py`](../../examples/gallery/colour/04_color_mode.py)

### A print poster in CMYK

![A print poster in CMYK](images/colour-05_cmyk_poster.png)

A two-ink poster for a printer. Every colour comes from f.cmyk(), so the PDF it saves holds exactly the ink amounts written here: no red, green or blue. The picture on the screen is an approximation.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.cmyk(cyan, magenta, yellow, black) makes a colour from four inks, each from 0 to 100 percent. f.cmyk(0, 85, 100, 0) is a warm red: no cyan, a lot of magenta and yellow, no black.
- The poster uses two inks and paper. The red ink is f.cmyk(0, 85, 100, 0). The blue ink is f.cmyk(100, 75, 0, 20). The paper is f.cmyk(0, 0, 6, 0), a little yellow. A lighter amount of an ink is a tint: f.cmyk(0, 28, 34, 0) is the red ink at about a third, and it makes the big circle.
- f.blend_mode("multiply") lets the blue stripes darken the red ink where they cross it, as two layers of ink do on paper.
- The band at the bottom is a gradient between the two inks. A gradient takes cmyk colours as stops, and the PDF keeps it as a CMYK gradient.
- The headline is black ink, f.cmyk(0, 0, 0, 100), the one that text should be in print.
- f.save("cmyk_poster.pdf", bleed=f.mm(3), marks=True) adds a 3 mm bleed and crop marks. The marks are in registration colour, all four inks at 100 percent. The save is inside if f.frame_count == 0, so it happens once.

**Make it yours**

- Change the red ink to f.cmyk(0, 60, 100, 0) for an orange.
- Change the numbers in the tint, f.cmyk(0, 28, 34, 0), to make the circle paler or stronger.
- Take out f.blend_mode("multiply") and see the stripes cover the circle instead.
- Change the words "OPEN DAY" and "Saturday, 12 March".
- Add a third ink, such as f.cmyk(100, 0, 100, 0), for a green leaf shape.

</details>

Source: [`examples/gallery/colour/05_cmyk_poster.py`](../../examples/gallery/colour/05_cmyk_poster.py)

### Colour schemes: random shapes from your own colours

![Colour schemes: random shapes from your own colours](images/colour-06_colour_schemes.png)

The same random shapes are drawn four times, each time with a different colour scheme. A scheme is a paper colour and a short list of ink colours that you choose. Random picks from your own list keep the surprise of randomness, but the picture still looks planned.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- SCHEMES holds four schemes. Each has a name, a paper colour and a list of inks.
- f.random_choice(inks) picks one ink from the list for each shape. A colour that is in the list twice is picked twice as often: "sunset" lists "tomato" three times, so it is the main colour and the others are accents.
- dot, box and peak each draw a shape centred on x, y with the same three numbers. That is why f.random_choice([dot, box, peak]) can pick any of them: the list holds the functions themselves.
- setup() chooses the 24 shapes once, with their places and sizes, and keeps them in the list shapes. Every panel draws that same list, so only the colours change.
- f.random_seed(5) in panel() makes the colour picks the same on every frame, so nothing flickers.
- f.translate() moves each panel to its corner, so the shapes are drawn as if each panel were a small canvas of its own.

**Make it yours**

- Make a scheme of your own: copy a line in SCHEMES and change the name and the colours.
- Put one ink in a list several times to make it the main colour.
- Use f.COLORS in a list, such as [f.COLORS.NAVY, f.COLORS.GOLD], so your editor lists the names.
- Change the seed 1 in setup() for a different layout, or range(24) for more shapes.
- Draw a stroke in the paper colour around each shape with f.stroke(paper) and f.stroke_width(3).

</details>

Source: [`examples/gallery/colour/06_colour_schemes.py`](../../examples/gallery/colour/06_colour_schemes.py)

## Blending, opacity and shadows

### Blend modes, opacity and shadows

![Blend modes, opacity and shadows](images/compositing-01_blend_opacity_shadow.png)

f.blend_mode() changes how new drawing mixes with what is already on the canvas: "multiply" darkens like overlapping inks, "screen" lightens like overlapping lights. f.opacity() makes everything after it see-through, and f.shadow() gives it a soft shadow.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.blend_mode(mode) decides how a new shape mixes with what is under it. trio() draws the same three circles in each mode, then sets "normal" again.
- "multiply" darkens, as when inks overlap. "screen" and "add" lighten, as when lights overlap. That is why they sit on a dark panel: on white there would be nothing to see.
- f.opacity(amount) makes everything after it see-through. 255 is solid and 0 is invisible. The three green squares use 255, 170 and 85. The 255 call afterwards puts it back.
- f.shadow(x_offset, y_offset, blur=...) adds a soft shadow under what you draw next. It moves right and down by the first two numbers. f.no_shadow() switches it off.

**Make it yours**

- Try other modes in the trio() calls: "overlay", "darken", "lighten" or "difference".
- Change the three numbers in [255, 170, 85] to make the squares more or less see-through.
- Change the shadow: a bigger blur makes it softer, and negative offsets throw it up and left.
- Give the shadow a colour: f.shadow(6, 8, blur=10, color=(255, 0, 0, 120)).
- Change the three circle colours in the list inside trio().

</details>

Source: [`examples/gallery/compositing/01_blend_opacity_shadow.py`](../../examples/gallery/compositing/01_blend_opacity_shadow.py)

### Off-screen graphics: a trail

![Off-screen graphics: a trail](images/compositing-02_graphics.png)

f.create_graphics() makes a picture: an off-screen canvas with the same drawing commands as the window. Painting a translucent rectangle over it every frame, instead of clearing it, makes older drawing fade instead of vanish - a comet trail, the same trick Processing's PGraphics is used for. f.image() then places the picture wherever you like, at any size.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.create_graphics(400, 400) makes a picture. It is created once in setup(). It has its own fill(), circle(), rect() and so on, which draw on the picture and not on the window.
- Every frame, trail.rect() paints a nearly see-through black square over the whole picture. The old gold dots dim a little each frame, so they fade out.
- The gold dot goes round in a circle. Its place comes from math.cos() and math.sin() of an angle that grows with f.frame_count. f.radians() turns degrees into the radians those functions need.
- f.image(trail, 0, 0) draws the picture on the window. Giving a width and height, as in f.image(trail, 480, 20, 140, 140), draws a smaller copy.

**Make it yours**

- Change the 24 in trail.fill((0, 0, 0, 24)). A smaller number gives a longer trail.
- Change the 6 in f.frame_count * 6 to make the dot go faster or slower.
- Change the 150 in the x and y lines to make a bigger or smaller circle of travel.
- Move or resize the small copy: change the numbers in f.image(trail, 480, 20, 140, 140).
- Draw a second dot with another colour, at the opposite side of the circle.

</details>

Source: [`examples/gallery/compositing/02_graphics.py`](../../examples/gallery/compositing/02_graphics.py)

### Scratch card: erasing

![Scratch card: erasing](images/compositing-03_scratch_card.png)

After f.erase(), everything you draw removes what is under it instead of painting. Here a grey "foil" picture covers a prize. Wavy scratch marks erase the foil, so the prize shows through the holes. Strength 255 removes the foil completely. A smaller number, like 90, only thins it. f.no_erase() goes back to normal painting.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.create_graphics(520, 260) makes the foil: a picture drawn once in setup(). It starts see-through, and foil.background() paints it grey.
- foil.erase(90, 90) makes the next shapes remove only about a third of what is under them. That is the thin scratch.
- foil.erase() with no numbers erases at full strength. The loops of foil.circle() calls cut a wavy track, using math.sin() for the wobble.
- foil.no_erase() goes back to normal painting.
- In draw(), the prize is drawn first. f.image(foil, 60, 70) then lays the foil on top. The prize shows wherever the foil was erased.

**Make it yours**

- Change the 90 in foil.erase(90, 90) for a lighter or stronger first scratch.
- Change the 30 in foil.circle(x, ..., 30) to make a wider scratch.
- Add another track: change range(3) to range(4).
- Change the words in f.text("YOU WIN", ...) or the prize colour.
- Change the foil colour in foil.background((150, 155, 165)). Try gold: (212, 175, 55).

</details>

Source: [`examples/gallery/compositing/03_scratch_card.py`](../../examples/gallery/compositing/03_scratch_card.py)

### Layers: a sky that stays and a trail that builds up

![Layers: a sky that stays and a trail that builds up](images/compositing-04_layers.png)

`with f.layer("name"):` sends everything drawn inside the block to a see-through layer that sits over the canvas. A layer keeps its drawing from one frame to the next. Here the canvas is wiped and redrawn every frame, yet the "trail" layer keeps every dot the ball leaves behind. The "sky" layer is drawn once, in the first frame, and never again. hide_layer() and show_layer() switch it off and on; it keeps its stars while it is hidden.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.background() wipes the canvas at the start of each frame, so normal drawing does not last.
- with f.layer("trail"): sends the drawing in the block to a layer with that name. The layer is kept between frames, so each new dot is added to the old ones.
- The "sky" layer is filled only when f.frame_count is 0. After that it just stays.
- f.hide_layer("sky") and f.show_layer("sky") switch the layer off and on. A hidden layer keeps its contents, so the stars come back unchanged.
- The ball itself is drawn on the canvas, under the layers. Its height comes from math.sin() of the frame number.

**Make it yours**

- Change the last 140 in f.fill(255, 140, 60, 140) to make the trail dots more or less solid.
- Change the 0.3 in math.sin(t * 0.3) for a faster or slower wave.
- Change the t % 40 numbers to make the sky blink more or less often.
- Add a third layer with another colour: with f.layer("echo"): drawing a circle at y + 40.
- Add more stars: change range(40) in the sky layer to range(80).

</details>

Source: [`examples/gallery/compositing/04_layers.py`](../../examples/gallery/compositing/04_layers.py)

## Fill, stroke and lines

### Fill and stroke

![Fill and stroke](images/lines-01_fill_and_stroke.png)

fill is the inside, stroke the outline. no_fill() and no_stroke() switch either off; the stroke is centred on the edge, half outside and half inside.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- Every closed shape has two parts. f.fill() sets the inside colour. f.stroke() sets the outline colour. f.stroke_width() sets how thick the outline is.
- f.no_fill() draws outlines only. f.no_stroke() draws the inside only.
- A style stays until you change it, so each group of shapes sets what it needs.
- The outline is centred on the edge. Half of it is outside the shape and half is inside, so a thick stroke makes a shape look bigger.
- A line has no inside. It uses the stroke only. The loop draws eight lines with widths 1 to 8.

**Make it yours**

- Change the 10 in the tomato square's f.stroke_width(). A thicker stroke eats into the shape.
- Swap the colour names: "gold", "skyblue", "tomato" and "navy" can be any other name.
- Make the lines grow faster: use f.stroke_width(i * 2) in the loop.
- Give the last ellipse an outline: replace f.no_stroke() with f.stroke("black").
- Use a see-through fill: f.fill((255, 215, 0, 100)).

</details>

Source: [`examples/gallery/lines/01_fill_and_stroke.py`](../../examples/gallery/lines/01_fill_and_stroke.py)

### Line ends, corners and dashes

![Line ends, corners and dashes](images/lines-02_caps_joins_dashes.png)

stroke_cap sets how a line ends, stroke_join how corners look, and stroke_dash draws dashed outlines. They are style, like fill: saved_state puts them back.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.stroke_cap() sets how a line ends: "butt" stops at the end, "square" goes a little further, and "round" adds a half circle.
- f.stroke_join() sets how a corner looks: "miter" is sharp, "bevel" is cut flat and "round" is smooth. The zigzag() shape uses f.begin_shape(), f.vertex() and f.end_shape().
- f.miter_limit(4) stops a very sharp corner from sticking out too far.
- f.stroke_dash([16, 8]) draws dashes 16 pixels long with 8-pixel gaps. f.no_dash() makes lines solid again.
- Cap, join and dash are style, like fill. f.saved_state() puts them back after each block, so one line does not change the next.

**Make it yours**

- Change the numbers in f.stroke_dash([16, 8]). Try [4, 4] or [30, 10].
- Make the lines thicker or thinner: change f.stroke_width(18) at the top.
- Change f.miter_limit(4) to 1 and watch the sharp corner get cut.
- Change the shape in zigzag(): move the f.vertex() points to make the corners sharper.
- Dash the line at the bottom: add f.stroke_dash([10, 6]) before f.line(380, 370, 560, 370).

</details>

Source: [`examples/gallery/lines/02_caps_joins_dashes.py`](../../examples/gallery/lines/02_caps_joins_dashes.py)

### Pixel art with no_smooth

![Pixel art with no_smooth](images/lines-03_pixel_art.png)

no_smooth() turns off the soft edges, so every pixel is either the shape's colour or not. Draw big and blocky with scale() and it looks like a retro game. smooth() switches back: compare the two white circles.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- INVADER is a list of text rows. An "X" is a filled square and a "." is an empty one.
- Two loops, over rows and then over the letters in each row, call f.rect(col, row, 1, 1) for every "X". Each square is just 1 unit big.
- f.scale(30) makes one unit 30 pixels. f.translate(100, 80) moves the origin first. f.saved_state() puts both back afterwards.
- f.no_smooth() in setup() turns off anti-aliasing, so the edges stay hard and blocky.
- f.smooth() turns it back on. The second white circle is soft at the edge, and the first is jagged.

**Make it yours**

- Change the "X" and "." characters in INVADER to draw your own picture. Keep every row the same length.
- Change the 30 in f.scale(30) to make the picture bigger or smaller.
- Change f.fill("lime") to another colour name.
- Add a second picture: copy the loops and use another list of rows and another f.translate().
- Remove f.no_smooth() from setup() and see how the pixels get soft.

</details>

Source: [`examples/gallery/lines/03_pixel_art.py`](../../examples/gallery/lines/03_pixel_art.py)

## Curves

### Curves

![Curves](images/curves-01_curves.png)

bezier_vertex bends toward two control points; curve_vertex draws a smooth curve through the points (the first and last only steer it); curve_tightness straightens it. bezier and curve draw one curve in a single call; bezier_point and bezier_tangent find places and directions along it.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.bezier_vertex(x1, y1, x2, y2, x3, y3) inside f.begin_shape() ... f.end_shape() draws a curve that bends towards two control points. The grey lines show them. f.quadratic_vertex() uses one.
- f.curve_vertex() draws a smooth curve that passes through each point. The first and last points only steer the ends.
- f.curve_tightness() changes the same points from loose (0) to straight (close to 1).
- f.bezier() and f.curve() draw a whole curve in one call.
- f.bezier_point() gives the position at a place t along the curve, from 0 to 1. f.bezier_tangent() gives its direction. The example uses both to turn small arrowheads along the curve.

**Make it yours**

- Move the control points of the first f.bezier_vertex() and watch the bend.
- Change the points list: move a point, or add one more. Both curves follow.
- Try another value in the (0, "tomato") pair, such as 0.5.
- Change range(7) and t = i / 6 to range(13) and i / 12 for more arrowheads.
- Change the numbers in f.bezier(400, 330, ...). Keep the arrowhead code in step if you do.

</details>

Source: [`examples/gallery/curves/01_curves.py`](../../examples/gallery/curves/01_curves.py)

## Text

### Text

![Text](images/text-01_text.png)

f.text_size() sets the size in pixels, and f.text() places a message by its top-left corner. f.text_width() measures a message, which is how the first line is centred.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.text(message, x, y) draws words with their top-left corner at (x, y). It uses the current fill colour.
- f.text_size() sets the size in pixels. It stays the same until you change it, so the example sets 40 for the heading and 18 for the notes.
- f.text_width(message) tells you how wide a message is. Centring is (f.width - width) / 2.
- f.text() turns a number into text for you, so f.text(3.14159, 40, 200) works.
- The color= option sets the colour for one call only, as in the frame counter. f.frame_count is the number of frames drawn so far.

**Make it yours**

- Change the message, or change 40 in f.text_size(40), and watch the centring keep up.
- Change the heading colour: f.fill("black") can be any colour name, such as "navy".
- Centre the grey lines too. Use f.text_width() on each one, in the same way as the heading.
- Show a changing number: f.text(f.mouse_x, 40, 280) follows the mouse.
- Write a line several times: for i in range(5): f.text("Hi", 40, 280 + i * 20).

</details>

Source: [`examples/gallery/text/01_text.py`](../../examples/gallery/text/01_text.py)

### Aligning text

![Aligning text](images/text-02_align.png)

f.text_align() says which point of the text the (x, y) you give is. Each red cross is the (x, y) passed to f.text(), so you can see where the words land. f.text_ascent() and f.text_descent() measure how far letters reach above and below the baseline.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.text_align(horizontal, vertical) takes two words. The first is "left", "center" or "right". The second is "top", "center", "baseline" or "bottom".
- The point (x, y) stays put and the text moves around it. That is why every red cross is a fixed anchor.
- The baseline is the line the letters sit on. Letters like g and y hang below it.
- The two loops step through every pair of words, so you see all twelve ways in one picture.
- f.text_ascent() and f.text_descent() give the height above and below the baseline for the current size. The line at the bottom prints both numbers.

**Make it yours**

- Change the words in the two lists: use "center" in both, or leave one out.
- Change f.text_size(20) to something bigger and see how each alignment copes.
- Move the grid: change 70 and 250 in the x line, or 50 and 80 in the y line.
- Write a label against the right edge: f.text_align("right", "top") and then f.text("end", f.width, 0).
- Change the size on the last line, f.text_size(14), and watch the ascent and descent numbers grow.

</details>

Source: [`examples/gallery/text/02_align.py`](../../examples/gallery/text/02_align.py)

### Text in boxes and columns

![Text in boxes and columns](images/text-03_text_box.png)

f.text_box() wraps text inside a box and gives back whatever did not fit. That leftover text flows on into the second box, so the story runs across two columns.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.text_box(message, x, y, width, height) breaks the words into lines that fit the width, and stops when the height is full.
- It returns the part it could not show, as text. Pass that to the next f.text_box() call, and the story carries on.
- If the leftover is empty, everything fitted. The example checks "if rest:" to show a warning.
- A "\n" in the message starts a new line. The heading uses one.
- f.text_leading() sets the distance between lines. f.text_leading(None) goes back to automatic, which is 1.25 times the text size.

**Make it yours**

- Change the box width, 256, or the height, 216, and see where the story breaks.
- Make the text bigger: change f.text_size(15), and watch more of it spill out of the second box.
- Change the line gap: use f.text_leading(22) for the story, instead of None.
- Add a third column: draw another f.rect(), then pass rest to a third f.text_box().
- Write your own words in STORY.

</details>

Source: [`examples/gallery/text/03_text_box.py`](../../examples/gallery/text/03_text_box.py)

### Fonts and styles

![Fonts and styles](images/text-04_fonts.png)

The first four lines use the four built-in styles. The fifth uses a font loaded from a file. The last line goes back to the built-in font.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.text_style() picks one of four styles: "normal", "bold", "italic" or "bold_italic".
- f.load_font() reads a font file from disk and gives you a font to use. The path is relative to the example.
- f.text_font(font, size=28) switches to that font, and can set the size in the same call.
- f.text_font(None) goes back to the built-in family. The style you set before is remembered.
- A font setting stays until you change it. That is why the example resets it at the end.

**Make it yours**

- Change a line of text, or its size: f.text_size(32) sets the size for the four style lines.
- Change the colour of one line with f.fill() just before it.
- Draw the four styles in a loop over ["normal", "bold", "italic", "bold_italic"].
- Change the size of the loaded font: the 28 in f.text_font(mono, size=28).
- Load a font file of your own and use it in place of "fonts/DejaVuSansMono.ttf".

</details>

Source: [`examples/gallery/text/04_fonts.py`](../../examples/gallery/text/04_fonts.py)

### Letters as shapes

![Letters as shapes](images/text-05_text_path.png)

f.text_path() gives the outlines of a word as a path. Here the word CUT is cut out of a panel, the word EDGE shows only its edge, and the word FILL is filled with a gradient.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.text_path(message, x, y) returns a path set exactly as f.text() would set it. It has no colour yet, so you choose one when you draw it.
- panel.difference(word) cuts the letters out of the panel. The stripes behind show through the holes.
- f.clip() keeps the stripes inside the panel shape. f.push() and f.pop() end the clip afterwards.
- expand_stroke(4, join="miter") turns the outline of the letters into a thin shape you can fill. Only the edge is left.
- f.linear_gradient() makes a fill that changes colour along a line. f.draw_path() draws the letters with it.

**Make it yours**

- Change the words: "CUT", "EDGE" and "FILL" can be any text.
- Change the gradient colours in the list ["deeppink", "orange", "gold"].
- Make the edge thicker: change the 4 in expand_stroke(4, ...), or try join="round".
- Cut a different shape from the panel: use f.path().circle(320, 105, 70) in place of word.
- Change the stripes: use other colours in the f.fill() line, or change 40 for wider stripes.

</details>

Source: [`examples/gallery/text/05_text_path.py`](../../examples/gallery/text/05_text_path.py)

### Spacing and ligatures

![Spacing and ligatures](images/text-06_tracking_and_features.png)

f.text_tracking() adds space after every letter, or takes it away. f.text_features() turns font features on or off by name. The notes on the left say what each line shows.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.text_tracking(n) adds n pixels after each letter. A negative number pulls the letters closer.
- f.text_width() counts the extra space too. The red line is as wide as the widest word.
- f.text_features(liga=False) turns off ligatures. A ligature joins letters, like f and i, into one shape.
- f.text_features(salt=True) picks the font's alternate letters. Look at the a.
- f.text_features() with nothing in the brackets goes back to the font's own choices.
- The label() helper uses f.push() and f.pop() so its own settings do not leak into the sample.

**Make it yours**

- Change the list [-3, 0, 4, 12] to other tracking values, and the word in f.text("Spacing", ...).
- Try wide tracking on a short heading in capitals. It often looks smart.
- Change the sample words for ligatures. Try "fi", "fl" and "ff" in your own text.
- Turn the ligatures off with f.text_features(liga=False) and look at "fi" and "fl": the letters part.
- Print a width: f.text(f.text_width("Spacing"), 24, 380).

</details>

Source: [`examples/gallery/text/06_tracking_and_features.py`](../../examples/gallery/text/06_tracking_and_features.py)

### Mixed styles in one text

![Mixed styles in one text](images/text-07_formatted.png)

A FormattedString holds runs of text. Each run can have its own size, style and colour. It can be drawn, wrapped into columns, or turned into outlines.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.FormattedString() starts an empty text. .append(text, size=, style=, color=) adds a run, and you can chain the calls.
- A setting you leave out follows the drawing state. The sentence uses the f.text_size() and f.fill() set in draw().
- f.text() draws a FormattedString in one go, and f.text_box() wraps it into a box.
- f.text_box() returns what did not fit, still styled. The second box carries on in the same styles.
- f.text_path() turns a FormattedString into outlines, so "Out" and "line" at different sizes become one shape.

**Make it yours**

- Change the colours in INK and RED. They are plain (red, green, blue) numbers.
- Add a run to the heading: heading.append("!", size=44, style="italic", color=INK).
- Make the BIG word bigger: change size=40 in that append() call.
- Change the box width, 280, in both f.text_box() calls and watch the lines re-wrap.
- Fill the outline with f.linear_gradient() instead of the flat colour.

</details>

Source: [`examples/gallery/text/07_formatted.py`](../../examples/gallery/text/07_formatted.py)

### Variable font axes

![Variable font axes](images/text-08_variations.png)

Some fonts have axes, such as weight and width, that you can slide between values. This example asks for different weights. The built-in font has no axes, so all the lines look the same.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.font_variations(wght=700) sets axes of a variable font by name. wght is weight and wdth is width.
- An axis the font does not have is ignored. That makes the call safe to leave in a sketch.
- You can set more than one axis at once, as in f.font_variations(wght=700, wdth=75).
- f.font_variations() with nothing in the brackets goes back to the font's own defaults.
- f.load_font() loads a font file. With a variable font, the weight really changes.

**Make it yours**

- Change the words and the size, f.text_size(36). The weights will not change, but the layout will.
- Change the numbers: wght=100 is thin and wght=900 is very heavy, in fonts that allow them.
- Load a variable font file with f.load_font(), then call f.text_font() with it before the lines.
- Animate it: f.font_variations(wght=300 + f.frame_count % 400) in draw(). It moves with a variable font.
- Try another axis name, such as slnt or opsz. The call is safe to try.

</details>

Source: [`examples/gallery/text/08_variations.py`](../../examples/gallery/text/08_variations.py)

### Words made of dots

![Words made of dots](images/text-09_text_dots.png)

f.text_to_points() walks along the outline of a word and gives back a point every few pixels. Draw a small circle at each point and the word is made of beads.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.text_to_points(message, x, y, spacing) returns a list of (x, y) points along the letters.
- A smaller spacing gives more points. "DOTS" uses 9 and "closer" uses 4.
- The loop draws f.circle() at each point. The colour changes with the point number i, so it shifts along the word.
- It follows f.text_path(), so it works with any font, size, style and alignment you have set.
- f.current_font() tells you which font is in use. font.family(), font.style() and font.contains() say what it is and whether it has the letters you need.

**Make it yours**

- Change the words, or the spacing numbers 9 and 4.
- Change the dot size: the last number in f.circle(x, y, 7).
- Draw squares instead: use f.rect(x, y, 6, 6) in the loop.
- Make the dots jiggle: add f.random(-2, 2) to x and y.
- Colour by position: use f.map_range(x, 0, f.width, 0, 255) for a colour channel.

</details>

Source: [`examples/gallery/text/09_text_dots.py`](../../examples/gallery/text/09_text_dots.py)

### Letters from other fonts

![Letters from other fonts](images/text-10_fallback.png)

No font has every letter. When the font you use lacks one, funground draws it from another font and keeps the line together. One greeting mixes English, Hindi and emoji, with no extra code.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- When a letter is missing, funground borrows it from another font. Size and baseline stay the same.
- The emoji have one colour: the colour of the fill. Each one in the row gets its own fill.
- f.text_width() measures the whole line, borrowed letters included. The bar shows that width.
- f.text_fallback(None) turns the help off. The missing letters then show as empty boxes.
- f.system_font() looks for an installed font by its family name. It raises FileNotFoundError if there is none, so setup() catches that.

**Make it yours**

- Change GREETING to your own words. Try another language or more emoji.
- Change the emoji in the row of five, or the colours in f.color().
- Change the size of the first line: the 54 in f.text_size(54).
- Move the switched-off line: change the 340 in f.text(GREETING, 320, 340), and compare the two greetings.
- Ask for a font you have installed: put its family name in f.system_font() in setup().

</details>

Source: [`examples/gallery/text/10_fallback.py`](../../examples/gallery/text/10_fallback.py)

### A headline that fills its width

![A headline that fills its width](images/text-11_fitted_headline.png)

Each word of this poster fills the column, as big as its band of the page allows. f.fit_text_size() works out the size that makes a text a given width, with the font, style and tracking you have set, and keeps it within a height if you give one.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.fit_text_size(word, width) returns a text size. Setting f.text_size() to it makes the word that wide.
- Long words are limited by the width, so SOMETHING spans the column.
- Short words would grow taller than the page, so each word also gets a height: its share of the page, BAND. f.fit_text_size(word, width, BAND) picks the largest size that respects both.
- The size depends on the font and style: the words are bold, the tagline uses a wide tracking.
- The thin lines show the column's edges.

**Make it yours**

- Change the words in WORDS, or add more.
- Change MARGIN to make the column narrower or wider, or BAND to give the words more height.
- Try f.text_style("italic") or a font of your own with f.load_font() before fitting.
- Change f.text_tracking(6) on the last line and see the size change to keep the width.

</details>

Source: [`examples/gallery/text/11_fitted_headline.py`](../../examples/gallery/text/11_fitted_headline.py)

### Justified columns with hyphens

![Justified columns with hyphens](images/text-12_justified_columns.png)

A poster column with two straight edges. f.text_align("justify") stretches the spaces of each line so that the words reach both sides, and soft hyphens let long words break at the end of a line.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.text_align("justify") works in f.text_box(). Every line is stretched to the box's width by making the spaces between words wider. The letters are never changed.
- The last line of a paragraph stays on the left, and so does a line with one word in it.
- A soft hyphen is a character you cannot see: "\u00ad" in Python. A long word may break there, and a hyphen is drawn only at the end of a line that breaks there. Where the word is not broken, nothing shows.
- This sketch writes the soft hyphens as "|" in the story, to make it easy to read, and swaps every "|" for a soft hyphen before it draws.
- A line breaks at a space whenever it can. It uses a soft hyphen when a word does not fit in the rest of the line.
- f.text_box() hands back the words that did not fit, so the story flows from the first column into the second. The thin lines show the columns.

**Make it yours**

- Change COLUMN_WIDTH, or the text size in f.text_size(), and watch the breaks move.
- Take out the "|" marks from a word and see it move to the next line, leaving a big gap.
- Change f.text_align("justify") to "left" to see the ragged edge it replaces.
- Write your own story in STORY. Put a "|" inside every long word where it may break.

</details>

Source: [`examples/gallery/text/12_justified_columns.py`](../../examples/gallery/text/12_justified_columns.py)

### Type on a path

![Type on a path](images/text-13_text_on_a_path.png)

A round stamp with words running round its rim, upright at the top and at the bottom, and a line of text that rides a wave. f.text_on_path() stands each letter on a path and turns it to face along the path.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.text_on_path(message, path, offset) sets the message along a path made with f.path(). The message is shaped as a whole first, so ligatures and kerning stay. Then every letter is set on the path.
- A circle from f.path().circle() runs clockwise, so text on it stands on the outside. The words at the bottom use the same circle flipped with .scale(-1, 1) and .translate(), which runs the other way. Its text stands on the inside and still reads from left to right.
- f.text_align("center", "baseline") puts the middle of the text at the middle of the path, with the letters standing on it. A circle starts at its right-hand side, so an offset of 0.785 times the diameter moves the middle of the text up to the top.
- Text that is too long for the path is not drawn. f.text_on_path() returns what did not fit, and the sketch writes it under the wave.
- The thin rings are ordinary lines. The letters are real text, so a PDF of this stamp can be selected and searched.

**Make it yours**

- Change TOP_WORDS and BOTTOM_WORDS, and the text size, to fill the rim differently.
- Change the offset in the first f.text_on_path() call to turn the words round the badge.
- Draw the wave again with other numbers in f.path().curve_to(), or use a circle, and watch the words follow.
- Try f.text_style("italic") or f.text_tracking(4) before the calls to change the look of the letters.

</details>

Source: [`examples/gallery/text/13_text_on_a_path.py`](../../examples/gallery/text/13_text_on_a_path.py)

### A font from the web

![A font from the web](images/text-14_font_from_the_web.png)

A small poster set in Lora, a font that is not on your computer. The sketch gives f.load_font() the address of the font file. The first run downloads it. After that the sketch uses the copy that was kept in the fonts folder beside it, so it works without the internet.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.load_font() takes a web address where it would take a path. An address starts with https://.
- The first run downloads the file into fonts/ beside the sketch. A small file there, sources.json, says where the font came from. The second run finds the copy and does not use the internet.
- Lora is a variable font, so one file gives every weight. f.font_variations(wght=700) makes the headline bold and f.font_variations(wght=400) makes the next line light again.
- f.text_font() then chooses the font, and f.text_size() and f.text_align() place the words as with any font.
- Keep the font file and its licence (OFL.txt, in the same folder) with the sketch when you share it.

**Make it yours**

- Change HEADLINE and SUBTITLE to your own words.
- Try wght=500 or wght=600 for a weight in between.
- Use another font file: on GitHub, open the file, copy the address from the browser, and give it to f.load_font(). A github.com address is read from the right place for you.
- Ask for a family by name instead, with f.load_font("Lora", provider=f.CONSTANTS.PROVIDERS.GOOGLE_FONTS, weight=700).

</details>

Source: [`examples/gallery/text/14_font_from_the_web.py`](../../examples/gallery/text/14_font_from_the_web.py)

## Animation and time

### Bounce

![Bounce](images/animation-01_bounce.png)

Change a variable a little in every draw() and you have motion. Flip the speed at the edges and the circle bounces.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- x and speed are variables outside draw(), so they keep their values from one frame to the next. global lets draw() change them.
- Each frame, x += speed moves the circle a few pixels. f.background() wipes the last frame first, so it looks as if one circle moves.
- At either edge the sketch sets speed = -speed. A positive speed becomes negative, so the circle turns round.
- f.width gives the window's width, so the right edge is found for you.
- f.fill() sets the colour and f.circle() draws the circle at x.

**Make it yours**

- Change speed = 7 to a smaller or bigger number. Try a negative one.
- Change the colour in f.fill("tomato") to another colour name.
- Change the 80 in f.circle() to make the ball bigger or smaller. Then change the 40 in the edge check to half the new size, so it still touches the edge.
- Add a y and a vertical speed, move both in draw(), and flip each at its own edges.
- Draw a second ball that starts at a different place with a different speed.

</details>

Source: [`examples/gallery/animation/01_bounce.py`](../../examples/gallery/animation/01_bounce.py)

### Time-based motion

![Time-based motion](images/animation-02_time_based.png)

f.delta_time is the number of seconds the last frame took. Moving by speed * delta_time keeps the same speed on a fast or a slow computer. *(Uses real time, so the picture varies from run to run.)*

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.delta_time is the time the last frame took, in seconds. At 60 frames a second it is about 0.017.
- x += 150 * f.delta_time adds 150 pixels for every second. A slow computer takes bigger steps less often and the circle still covers the same distance.
- Moving by a fixed number of pixels in each frame would be faster on a fast computer. This way is fair on every computer.
- When x passes f.width, the sketch sets x back to 0 and the circle starts again.
- f.background(), f.fill() and f.circle() draw each frame from scratch.

**Make it yours**

- Change 150 to another speed, in pixels per second.
- Change the colour in f.fill("seagreen").
- Make the circle go up and down as well. Use math.sin(f.millis() / 500) in the y value, with import math at the top.
- Add a second circle that moves at 300 pixels per second.
- Make the circle grow as it crosses: use 20 + x / 10 as its size.

</details>

Source: [`examples/gallery/animation/02_time_based.py`](../../examples/gallery/animation/02_time_based.py)

### A clock

![A clock](images/animation-03_clock.png)

hour(), minute() and second() read the computer's clock. day(), month() and year() give the date. millis() counts milliseconds since the sketch started. frame_rate() says how many frames a second it is really drawing. *(Uses real time, so the picture varies from run to run.)*

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.hour(), f.minute() and f.second() give the time as whole numbers. f.day(), f.month() and f.year() give the date.
- hand() draws one hand. It moves the origin to the middle of the clock with f.translate() and turns with f.rotate(). Then it draws a line along the x axis.
- An angle of 0 points right, but a clock starts at 12. So hand() turns by angle - 90.
- The hour hand turns 30 degrees an hour, the minute and second hands 6 degrees a step. The hour hand also adds half a degree for each minute, so it creeps round.
- f.saved_state() keeps each hand's turn and stroke from leaking into the next one.
- f.millis() and f.frame_rate() are written at the bottom, with an f-string.

**Make it yours**

- Change the hand colours, widths and lengths in the three hand() calls.
- Add tick marks. Loop 12 times, rotate 30 degrees each time, and draw a short line at the edge.
- Make a stopwatch hand: hand(f.millis() / 1000 * 6, 140, 2, "navy") turns once a minute from the start.
- Show the time in 12-hour form: use f.hour() % 12 in the f-string.
- Move the clock and the text to new places by changing the 200 and 400 values.

</details>

Source: [`examples/gallery/animation/03_clock.py`](../../examples/gallery/animation/03_clock.py)

### Pause, step and quit

![Pause, step and quit](images/animation-04_pause.png)

no_loop() stops draw() being called every frame, though it still runs once. Press keys to run, pause, take one step or quit.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.no_loop() in setup() means the sketch starts paused. draw() runs once and then waits.
- key_pressed() runs once each time a key goes down. f.key says which key it was.
- Space calls f.loop() to carry on, or f.no_loop() to stop again. f.is_looping() says which it is doing now, and the text shows it.
- The "s" key calls f.redraw(), which runs draw() exactly one more time. That is a single step.
- The "q" key calls f.exit() and the sketch ends.
- angle goes up by 6 in each draw(), and f.rotate() turns the square by it.

**Make it yours**

- Change angle += 6 to a smaller or bigger step.
- Change the colours in f.fill() and f.stroke().
- Swap f.rect(-80, -80, 160, 160) for f.circle(0, 0, 160) or f.ellipse(0, 0, 200, 100). The shape is centred on (0, 0), so it turns about its middle.
- Add a key: in key_pressed(), add elif f.key == "r": and set angle = 0. Put angle in the global line of key_pressed() first.
- Start running instead of paused: delete the f.no_loop() line in setup().

</details>

Source: [`examples/gallery/animation/04_pause.py`](../../examples/gallery/animation/04_pause.py)

### Record an animation as a GIF

![Record an animation as a GIF](images/animation-05_record_a_gif.png)

f.save_gif("spinner.gif", 2) records the next 2 seconds and writes them as a GIF that loops for ever. The animation turns once in 60 frames, so the GIF loops without a jump.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.size(240, 240, fps=30) sets the window and the frame rate. Each GIF frame is shown for 1 divided by the frame rate.
- f.save_gif("spinner.gif", 2) records the next 2 seconds of the sketch. Call it once. Here it is on the first frame, so the test is f.frame_count == 0.
- 2 seconds at 30 frames a second is 60 frames. The dots turn 6 degrees a frame, so 60 frames is a full turn. The last frame joins up with the first, and there is no jump.
- Eight dots sit 45 degrees apart on a circle. f.hsb() gives each its own hue.
- f.save_movie("spinner.mp4", 2) does the same for an MP4, but it needs the free program ffmpeg.

**Make it yours**

- Change the 80 in the dot position to a bigger or smaller circle.
- Change the 24 to make the dots bigger or smaller.
- Use 12 dots: change range(8) to range(12), and 45 to 30 and i * 45 to i * 30, so they stay evenly spaced.
- Make the dots turn the other way: use - f.frame_count * 6 in the angle.
- Change the saved name in f.save_gif(), and try f.save_movie() if you have ffmpeg.

</details>

Source: [`examples/gallery/animation/05_record_a_gif.py`](../../examples/gallery/animation/05_record_a_gif.py)

## Motion

### Movers with vectors

![Movers with vectors](images/motion-01_movers.png)

A Vector holds an x and a y together: a position, a velocity or a force. Six gold dots fall, bounce and drift in the wind, each with a little arrow that shows where it is going.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.Vector(x, y) holds two numbers. Each mover has a position and a velocity, both vectors.
- Each frame, forces add to the velocity and the velocity adds to the position. velocity.add(gravity).add(wind) does the first. position.add(velocity) does the second.
- Methods like add() and limit() change the vector itself. limit(12) stops the speed passing 12.
- Operators such as position + velocity * 6 make new vectors, so the old ones stay as they are.
- At the floor and the sides the sketch flips the velocity with * -1. f.constrain() keeps the dot inside the window.
- f.Vector.from_angle() makes the first velocity. velocity.heading() gives the direction, and f.rotate() uses it to turn the arrow heads.

**Make it yours**

- Change the gravity: f.Vector(0, 0.3). Try a bigger y, or a negative one to fall upwards.
- Change the wind: f.Vector(0.05, 0). Make it bigger, or give it a y part.
- Change the 0.9 in the floor bounce: closer to 1 bounces higher, smaller bounces lower.
- Change range(6) to add more movers, and the 95 spacing so they still fit.
- Change f.random_seed(3) to another number to start them differently.

</details>

Source: [`examples/gallery/motion/01_movers.py`](../../examples/gallery/motion/01_movers.py)

### Sparks that fade: a class and a list of objects

![Sparks that fade: a class and a list of objects](images/motion-02_fading_sparks.png)

A spark fountain travels across the night. Every frame it throws a few new sparks into the air. Each spark falls, turns from yellow to red and fades until it is gone, so the old ones do not vanish at once.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- class Spark describes one spark: what it knows (its position, velocity and age, set in __init__) and what it can do (move, draw itself, say when it has faded). Spark(x, y) makes a new one.
- The list sparks holds every spark that is still alive. Each frame, draw() appends a few new ones.
- Each spark's age grows by 1 every frame. f.map_range() turns the age into its opacity, from 255 (solid) down to 0, and f.lerp_color() turns it from yellow to red.
- with f.saved_state(): keeps each spark's f.opacity() to that spark alone.
- Faded sparks are dropped: the list is made again from only the sparks that are still alive. Without that, the list would grow for ever and the sketch would slow down.

**Make it yours**

- Change NEW_EACH_FRAME to throw more or fewer sparks.
- Change LIFETIME: a longer life gives long, slow trails.
- Throw the sparks from the mouse: use Spark(f.mouse_x, f.mouse_y).
- Give Spark a colour of its own, chosen in __init__ with f.random_choice().
- Add a second class, such as Smoke, with its own list.

</details>

Source: [`examples/gallery/motion/02_fading_sparks.py`](../../examples/gallery/motion/02_fading_sparks.py)

## Transforms

### Rotating squares

![Rotating squares](images/transforms-01_rotating_squares.png)

Five squares spin at different sizes. Each one is moved to its own spot, turned, then drawn at the origin.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.translate() moves the origin, the point (0, 0), to a new place. Everything drawn afterwards is measured from there.
- f.rotate() turns everything drawn afterwards, in degrees. f.frame_count * 3 makes it spin.
- f.scale() grows or shrinks what comes next. Here each square is a little bigger than the last.
- The square is drawn with f.rect(-25, -25, 50, 50), so its middle is at the origin and it spins on its middle.
- f.push() saves the current transform and style. f.pop() brings them back, so each square starts fresh.

**Make it yours**

- Change the 3 in f.frame_count * 3: a bigger number spins faster, a negative one spins back.
- Change 18 in i * 18 to make the squares start at different angles.
- Draw an oblong, f.rect(-25, -25, 50, 25), and see that it still spins around the origin.
- Spin around a corner: draw f.rect(0, 0, 50, 50) instead of f.rect(-25, -25, 50, 50).
- Make more squares: change range(5) to range(8), and the 120 in f.translate() to 75.

</details>

Source: [`examples/gallery/transforms/01_rotating_squares.py`](../../examples/gallery/transforms/01_rotating_squares.py)

### saved_state and angles

![saved_state and angles](images/transforms-02_saved_state.png)

Two rings of twelve shapes. The gold bars are placed with rotate(). The blue dots are placed with sine and cosine. The text at the bottom turns a maths answer back into degrees.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- with f.saved_state(): is f.push() and f.pop() in one block. Whatever the block changes is undone at the end.
- Inside the block, f.translate() and f.rotate() turn each bar around the centre (200, 200). The blue ring is then not affected.
- f.rotate() takes degrees. Python's math.sin and math.cos want radians, so f.radians() converts.
- The blue ring uses x = centre + radius * cos(angle) and y = centre + radius * sin(angle). It is the same kind of ring, made another way.
- f.degrees() goes the other way, so atan2 gives 45 degrees for the point (1, 1).

**Make it yours**

- Change the 30 in range(0, 360, 30) to 20 or 45 and see how many bars you get.
- Change the radius 100 in the blue ring, or the bar length 80.
- Make the bars turn: use f.rotate(angle + f.frame_count) in draw().
- Colour each bar differently: put f.fill(f.color(angle % 255, 100, 200)) inside the block.
- Draw the blue dots with a smaller step and a smaller circle for a smoother ring.

</details>

Source: [`examples/gallery/transforms/02_saved_state.py`](../../examples/gallery/transforms/02_saved_state.py)

### Shear and matrices

![Shear and matrices](images/transforms-03_shear_and_matrices.png)

Three chequerboards: one leaning to the right, one climbing to the right, and one rotated and stretched with a single matrix. A red circle ignores the transform.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.shear_x() slants everything drawn afterwards sideways. f.shear_y() slants it up and down. Both take degrees.
- f.apply_matrix() multiplies in any transform at once. The third board turns and stretches in one go.
- Its six numbers are a, b, c and d, which turn and stretch, then the two that move the board.
- f.reset_matrix() forgets every transform inside the block, so the circle uses plain window coordinates.
- Each board sits in a with f.saved_state(): block, so one board's transform does not touch the next.

**Make it yours**

- Change the 25 in f.shear_x(25): try 45, or a negative number.
- Change the 1.4 in f.apply_matrix(): it is the sideways stretch. 1.0 means no stretch.
- Change the angle in math.radians(20) to 45 and see the third board turn.
- Make the board bigger: checker(12, 8) in place of checker() draws a 12 by 12 board of 8 pixel cells.
- Add a fourth board that uses f.shear_x() and f.shear_y() together.

</details>

Source: [`examples/gallery/transforms/03_shear_and_matrices.py`](../../examples/gallery/transforms/03_shear_and_matrices.py)

## Moving the paper

### Moving the paper, step 1: where is (0, 0)?

![Moving the paper, step 1: where is (0, 0)?](images/paper-01_where_is_zero.png)

Two petals and the paper's own arrows. The orange arrow is the paper's x direction, the turquoise arrow its y direction, and the white dot is where both are 0. This is the first step of the project Moving the paper in the guide.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- axes() draws the arrows from (0, 0). Every step of the project has it, so you can always see where the paper is.
- (0, 0) is the top-left corner of the canvas. x grows to the right, y grows downwards.
- ellipse(x, y, width, height) puts the middle of the ellipse at (x, y). The first petal's middle is (0, 0), so three quarters of it are off the canvas: only the part to the right of and below the corner shows.
- The second petal's middle is (300, 200), the middle of the canvas.

**Make it yours**

- Move the first petal to (60, 60). Which way did it move?
- Change the second petal's width and height to 120 and 24. Which way does it lie now?
- Draw a third petal at (600, 400). How much of it can you see, and why?

</details>

Source: [`examples/gallery/paper/01_where_is_zero.py`](../../examples/gallery/paper/01_where_is_zero.py)

### Moving the paper, step 2: translate slides the paper

![Moving the paper, step 2: translate slides the paper](images/paper-02_translate_slides_the_paper.png)

The same petal as step 1, drawn with the same call, ellipse(0, 0, 24, 120), lands in the middle of the canvas. The petal did not move: the paper moved under the pen. This is step 2 of the project Moving the paper in the guide.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- The faded arrows show the paper before the move, with (0, 0) in the corner.
- translate(300, 200) slides the paper 300 to the right and 200 down. Its (0, 0), the white dot, is now in the middle of the canvas.
- Everything drawn after translate() is drawn on the moved paper, so (0, 0) now means the middle.
- The bright arrows show the paper after the move. They still point the same way: sliding does not turn.

**Make it yours**

- Change translate(300, 200) to translate(100, 300). Where does the petal go?
- Add a second translate(100, 0) after the first. Do the two moves add up?
- Try a negative number: translate(-100, 0) after the first. Which way does the paper go?

</details>

Source: [`examples/gallery/paper/02_translate_slides_the_paper.py`](../../examples/gallery/paper/02_translate_slides_the_paper.py)

### Moving the paper, step 3: rotate turns the paper around its (0, 0)

![Moving the paper, step 3: rotate turns the paper around its (0, 0)](images/paper-03_rotate_turns_the_paper.png)

A petal pointing up from the white dot, before and after the paper turns by 30 degrees. The petal swings around the dot, not around its own middle. This is step 3 of the project Moving the paper in the guide.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- translate(300, 240) first slides the paper so that its (0, 0) is in view.
- ellipse(0, -60, 24, 120) is a petal 120 long whose middle is 60 above (0, 0): up is negative y. So the petal starts at the dot and points up.
- The faded petal and arrows are the paper before the turn.
- rotate(30) turns the paper 30 degrees clockwise around its (0, 0). Angles are in degrees, and a positive angle turns clockwise on the screen.
- The same ellipse call, made again on the turned paper, draws the bright petal.

**Make it yours**

- Change 30 to 90, to 180, to -30 and to 360. Which way does a negative angle turn?
- Remove the translate() line. The paper now turns around the top-left corner of the canvas: where did the petal go?
- Change the petal to ellipse(0, 0, 24, 120). Why does the turn now look like a spin in place?

</details>

Source: [`examples/gallery/paper/03_rotate_turns_the_paper.py`](../../examples/gallery/paper/03_rotate_turns_the_paper.py)

### Moving the paper, step 4: turns add up

![Moving the paper, step 4: turns add up](images/paper-04_turns_add_up.png)

Four petals from the same ellipse call, with rotate(30) between them. Each rotate turns the paper from where the last one left it, so the petals fan out 30 degrees apart. This is step 4 of the project Moving the paper in the guide.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- The first petal is drawn before any turn: straight up.
- Each rotate(30) adds 30 degrees to the turns before it: 30, then 60, then 90 in all.
- The arrows, drawn at the end, show the paper after all three turns: x points down and y points left.
- translate() adds up in the same way: two translate(100, 0) are one translate(200, 0).

**Make it yours**

- Change the three 30s to 15. How wide is the fan now?
- Write the same thing as a loop: for i in range(4), with a petal and a rotate(30) inside. Then try range(12).
- What does a loop of rotate(1) and a petal, 180 times, draw? Predict first, then try it.

</details>

Source: [`examples/gallery/paper/04_turns_add_up.py`](../../examples/gallery/paper/04_turns_add_up.py)

### Moving the paper, step 5: order matters

![Moving the paper, step 5: order matters](images/paper-05_order_matters.png)

The same two lines, translate(300, 160) and rotate(30), in two orders. Slide then turn puts the pink petal at (300, 160), tilted. Turn then slide puts the gold one somewhere else, because the paper slides along its own turned arrows. This is step 5 of the project Moving the paper in the guide.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- Pink, translate first: the paper slides to (300, 160), then turns there.
- Gold, rotate first: the paper turns around the corner of the canvas (the faded arrows), then slides 300 along its turned x arrow and 160 along its turned y arrow. It ends lower and further left.
- reset_matrix() puts the paper back where it started, so the second try begins from the corner. Step 6 shows push() and pop(), a tidier way to go back.

**Make it yours**

- Change both 30s to 0. Is there any difference between the two orders now? Why not?
- Change both 30s to 90. Where does the gold petal go?
- Add scale(2) in each order, once before translate() and once after. Does the order of scale and translate matter too?

</details>

Source: [`examples/gallery/paper/05_order_matters.py`](../../examples/gallery/paper/05_order_matters.py)

### Moving the paper, step 6: push and pop

![Moving the paper, step 6: push and pop](images/paper-06_push_and_pop.png)

The same loop of petals twice. On the left, without push() and pop(), every turn adds to all the turns before it, and the petals end up bunched and lopsided. On the right, push() saves the paper before each turn and pop() puts it back, so every petal starts from the same unturned paper. This is step 6 of the project Moving the paper in the guide.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- The loop asks for turns of -90, -75, -60 ... 90 degrees, 15 apart.
- Left: the turns add up. The paper is turned -90 in all, then -165 (-90 - 75), then -225, -270, -300, -315, -315, -300, -270, -225, -165, -90 and finally 0. Some petals land on top of each other and some directions get none.
- Right: push() remembers the paper as it is, rotate() turns it for one petal, and pop() brings back the remembered paper. Each petal gets exactly the angle the loop asks for.
- The arrows, drawn after the right-hand loop, show that pop() left the paper unturned.
- push() also saves the fill, the stroke, the opacity and the other drawing settings, and pop() brings them back.

**Make it yours**

- On the right, move pop() above the ellipse line. What is drawn, and why?
- On the left, change range(-90, 91, 15) to range(0, 181, 15). Is the left flower still lopsided?
- Make the left flower right without push() and pop(): turn once to -90 before the loop, then rotate(15) each time.

</details>

Source: [`examples/gallery/paper/06_push_and_pop.py`](../../examples/gallery/paper/06_push_and_pop.py)

### Moving the paper, step 7: where the shape sits on the paper

![Moving the paper, step 7: where the shape sits on the paper](images/paper-07_where_the_shape_sits.png)

The same call, ellipse(0, -60, 24, 120), in two drawing modes, before a turn (faded) and after a turn of 45 degrees. The white outline is the box around each ellipse. In the default mode (x, y) is the middle of the box; with ellipse_mode(CORNER) it is the box's top-left corner, so the same numbers put the petal somewhere else. This is step 7 of the project Moving the paper in the guide.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- Pink, the default mode: the middle of the box is (0, -60), so the petal runs from the white dot straight up.
- Gold, CORNER mode: the top-left corner of the box is (0, -60), so the box reaches from x 0 to 24 and from y -60 to 60. The petal sits to the right of the y arrow and runs through the dot, half above it and half below.
- Either way, rotate() turns the paper around its (0, 0), the white dot, and the box turns with the paper.
- To draw the pink petal in CORNER mode, give the corner instead: ellipse(-12, -120, 24, 120). In general the corner is (x - width / 2, y - height / 2).
- The drawing mode is saved by push() and brought back by pop(), like the colours. rect_mode() works the same way for rectangles, whose default is the corner.

**Make it yours**

- Change the gold call to ellipse(-12, -120, 24, 120). Does it now match the pink one?
- Draw circle(0, 0, 30) in each mode. Where does the circle go in CORNER mode?
- Try rect(0, -60, 24, 120) in each mode with rect_mode(). Which mode does rect() use when you do not choose one?

</details>

Source: [`examples/gallery/paper/07_where_the_shape_sits.py`](../../examples/gallery/paper/07_where_the_shape_sits.py)

### Moving the paper, step 8: the flower

![Moving the paper, step 8: the flower](images/paper-08_the_flower.png)

Everything from the project in one picture: a half flower with petals from -90 to 90 degrees, a gold middle, a stem and two leaves. Each part slides and turns the paper for itself and puts it back with push() and pop(). This is the last step of the project Moving the paper in the guide.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- translate(300, 230) moves the paper's (0, 0) to the middle of the flower. Every number after it is measured from there: the stem runs from (0, 0) down to (0, 170).
- Each leaf is a push(), a translate() down the stem, a rotate() and a pop(). The leaf is drawn pointing up from its own (0, 0), so the turn swings it out from the stem.
- The petals are the loop from step 6: push(), rotate(angle), a petal pointing up, pop(). -90 points left, 0 up and 90 right.
- The middle is drawn last, on the unturned paper, so it covers the ends of the petals.

**Make it yours**

- Change range(-90, 91, 15) to range(0, 360, 15) for a whole flower, then move the stem behind it.
- Change PETALS to 20 or to 7: the angle between petals is worked out from it.
- Draw a smaller ring of petals in another colour inside the first.
- Put the whole flower in a function flower(x, y) and draw three of them in a row.

</details>

Source: [`examples/gallery/paper/08_the_flower.py`](../../examples/gallery/paper/08_the_flower.py)

## Paths and clipping

### A star from vertices

![A star from vertices](images/paths-01_star.png)

A five-pointed star is built from ten corners, and an open zig-zag is drawn beside it. The star is filled and the zig-zag is only a line.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.begin_shape() starts a shape. Each f.vertex(x, y) adds a corner. f.end_shape() finishes it.
- f.end_shape(close=True) joins the last corner back to the first. A closed shape is filled and stroked. An open one is only stroked.
- The star() function alternates between a big radius and a small one. That makes the points and the dents.
- Each corner is found with cos and sin of an angle. math.pi * i / points steps round half a turn per two corners.
- f.no_fill() makes the zig-zag a plain line, and f.stroke() sets its colour.

**Make it yours**

- Change the last number in star(200, 200, 140, 60, 5): try 7 for a seven-pointed star.
- Change the inner radius, 60: a bigger number gives fatter points.
- Change the colours in f.fill("gold") and f.stroke("darkorange"), or the f.stroke_width(4).
- Change the zig-zag's f.end_shape() to f.end_shape(close=True) and watch it join up.
- Draw a second star with a different size at another place: star(480, 80, 50, 20, 5).

</details>

Source: [`examples/gallery/paths/01_star.py`](../../examples/gallery/paths/01_star.py)

### Reusable paths and clipping

![Reusable paths and clipping](images/paths-02_path_and_clip.png)

A leaf shape is built once and drawn six times, turned a little each time. On the right, a row of circles is clipped so it only shows inside a tall window.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.path() starts a path. .move_to(), .line_to() and .close() build a shape from straight lines.
- f.draw_path(path) draws it with the current fill and stroke. You build it once and draw it many times.
- f.translate() and f.rotate() inside the loop place each copy. The path itself does not change.
- f.clip(path) keeps later drawing inside the path. The circles that spill past the window are hidden.
- The clip ends with the with f.saved_state(): block, so the window outline is drawn afterwards, with no clipping.

**Make it yours**

- Change the range(6) in the leaf loop, or the 15 in f.rotate(i * 15).
- Change the leaf: move the points in .line_to(24, 0), for a fatter or thinner leaf.
- Make the window a different shape: add another .line_to() before .close().
- Change the circle size, 90, or the step, 20, in the clipped loop.
- Clip with a circle: use f.path().circle(510, 200, 120) in place of window.

</details>

Source: [`examples/gallery/paths/02_path_and_clip.py`](../../examples/gallery/paths/02_path_and_clip.py)

### Clipping on and off

![Clipping on and off](images/paths-03_no_clip.png)

Stripes are clipped so they only show inside a tall window. A red circle on the left ignores the clip, and a gold circle on the right obeys it.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.clip(path) keeps later drawing inside the path. Anything outside it is hidden.
- f.no_clip() switches the clipping off. It lasts until the end of its with f.saved_state(): block.
- When that block ends, the clip that was there before comes back. The gold circle is clipped again.
- Blocks can sit inside blocks. The inner one holds the exception, and the outer one holds the clip.
- f.fill() with four numbers, such as (255, 99, 71, 200), is a see-through colour. The last number is the see-through amount.

**Make it yours**

- Move the tomato circle: change 160 in f.circle(160, 200, 160) and see where the clip cuts.
- Change the porthole: edit the four corners in the path at the top.
- Change the stripe colours or width: "navy", "skyblue" and the 40 in the loop.
- Remove the inner block: take out f.no_clip() and see the circle get cut.
- Change the last number in the fill colour, 200, to 100 for a fainter circle.

</details>

Source: [`examples/gallery/paths/03_no_clip.py`](../../examples/gallery/paths/03_no_clip.py)

### Shapes with holes

![Shapes with holes](images/paths-04_holes.png)

A square frame and a wheel. Each is one shape with a hole cut out of the middle.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.begin_shape() starts a shape and f.vertex() lists the corners of the outside edge.
- f.begin_contour() starts a hole. List the corners of the hole, then call f.end_contour().
- funground makes the hole cut out whichever way round you list the corners, so you do not have to think about direction.
- f.end_shape(close=True) finishes the whole shape. The fill and stroke follow both outlines.
- ring_of_points() makes the corners of a ring with cos and sin. A hole of 6 corners is a hexagon.

**Make it yours**

- Change the 6 in ring_of_points(460, 180, 60, 6): 3 makes a triangle hole and 40 a round one.
- Change the wheel's hole radius, 60, to make a thicker or thinner rim.
- Make the square's hole bigger or smaller: move the corners in the second list.
- Add a second hole: put another f.begin_contour() and f.end_contour() pair before f.end_shape().
- Change the colours: f.fill("skyblue") and f.stroke("navy").

</details>

Source: [`examples/gallery/paths/04_holes.py`](../../examples/gallery/paths/04_holes.py)

### Combining shapes

![Combining shapes](images/paths-05_booleans.png)

Two shapes can be joined, overlapped, cut and mixed with union, intersection, difference and xor. Each one gives back a new path. The bottom panel shows remove_overlap, which turns a crossing outline into one clean edge.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.path() starts an empty path. Its methods .circle() and .polygon() add a ring and a star outline to it.
- Four path methods combine two paths: union, intersection, difference and xor. Each gives back a new path and leaves the old ones alone.
- The example writes them as the operators | & - and ^. They mean the same as the four methods, in that order.
- f.draw_path() draws a path with the current fill and stroke. Combined paths are real shapes, so they can have holes.
- star_points() takes every second corner of a pentagon. The outline crosses itself, and path.remove_overlap() turns it into one clean edge.
- f.push(), f.translate() and f.pop() slide the clean copy to the right. The path itself does not change.

**Make it yours**

- Move the star: change cx + 14 in two_shapes() to cx + 40 and watch each result change.
- Swap the two paths in the difference: star - ring is not the same as ring - star.
- Replace the ring with f.path().rect(...) or f.path().ellipse(...).
- Cut a hole in a result with a third shape: (ring | star) - f.path().circle(x, y, 15).
- Fill a result with f.linear_gradient() instead of a flat colour.

</details>

Source: [`examples/gallery/paths/05_booleans.py`](../../examples/gallery/paths/05_booleans.py)

### Outlines, tests and moving paths

![Outlines, tests and moving paths](images/paths-06_outlines.png)

Three thick lines are turned into shapes with a gradient. A grid of dots tests which points are inside a shape. A ring of petals is made by turning and shrinking one path.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- path.expand_stroke() turns a thick line into a shape you can fill, so it can take a gradient. The options are width, cap, join and dash.
- f.linear_gradient() fills a shape with colours that change along a line.
- path.contains(x, y) says whether a point is inside the shape. The dots are green when it does.
- path.bounds() gives the box around the shape as (x, y, width, height). The red rectangle is drawn from it.
- path.rotate(), path.translate() and path.scale() give back a moved copy. The petals are one path changed twelve times.

**Make it yours**

- Change the width= numbers in jobs, such as width=18 for the wave.
- Change the dash list [22, 10]: the first number is the dash and the second is the gap.
- Move the shape in blob().translate(330, 170) and watch the green dots follow it.
- Change the step of the petals: i * 30 and the range(12) for more or fewer.
- Change the gradient colours in ["tomato", "slateblue"].

</details>

Source: [`examples/gallery/paths/06_outlines.py`](../../examples/gallery/paths/06_outlines.py)

## Randomness and noise

### Confetti

![Confetti](images/randomness-01_confetti.png)

160 dots of confetti land in random places. Dots near the middle are tomato red and the rest are sky blue. The picture is the same every frame because the random seed is fixed.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.random(high) gives a random number from 0 up to high. f.random(low, high) gives one between low and high.
- f.random_seed(7) makes the "random" numbers repeat. Without it, the confetti would jump about every frame.
- f.constrain(value, low, high) keeps a number in range. Dots that start off-screen are pulled back.
- f.distance(x1, y1, x2, y2) measures between two points. Here it asks how far each dot is from the middle.
- The result picks the colour: tomato inside 120 pixels, sky blue outside.

**Make it yours**

- Change the seed 7 to any other number for a new picture. Take the line out and it changes every frame.
- Change range(160) for more or fewer dots.
- Change the 120, the distance for tomato, to make a bigger or smaller patch.
- Change the dot size: f.random(6, 18) in f.circle().
- Make it move by taking out f.random_seed(7), or by using f.random_seed(f.frame_count // 30).

</details>

Source: [`examples/gallery/randomness/01_confetti.py`](../../examples/gallery/randomness/01_confetti.py)

### Bell-curve randomness and random choices

![Bell-curve randomness and random choices](images/randomness-02_gaussian_and_choice.png)

400 dots cluster around the middle of the window, each in a colour picked at random from a list. Most dots land near the centre and a few land far away.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.random_gaussian(mean, sd) gives numbers that cluster around the mean. The sd says how far they spread.
- Heights in a class work this way: most people are near the middle, a few are very tall or short.
- x uses a spread of 90 and y uses 50, so the cloud is wider than it is tall.
- f.random_choice(PALETTE) picks one item from the list, with the same chance for each.
- f.random_seed(11) makes both repeat exactly, so the picture is the same each frame.

**Make it yours**

- Change the 90 and 50 spreads. A small number gives a tight cluster.
- Change PALETTE: add colour names, or use fewer for a simpler look.
- Change the seed 11 for a different cloud.
- Change range(400) for more dots, and the size 8 in f.circle() to make them smaller.
- Colour by distance instead of by choice: use f.distance(x, y, 320, 200) to decide the fill.

</details>

Source: [`examples/gallery/randomness/02_gaussian_and_choice.py`](../../examples/gallery/randomness/02_gaussian_and_choice.py)

### Noise: smooth randomness

![Noise: smooth randomness](images/randomness-03_noise.png)

Noise is randomness that changes smoothly, like hills instead of static. The left grid shows 2-D noise. The blue hills scroll over time. The red line has less detail.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.noise(x) gives a number from 0 to 1 that changes smoothly as x changes.
- f.noise(x, y) makes a smooth 2-D pattern. Each tile of the grid takes its shade from it.
- Small steps in x, such as x * 0.01, give gentle hills. Bigger steps give a rougher line.
- f.noise_seed(2026) picks the pattern. The same seed gives the same values.
- f.noise_detail(1) turns the rough extra layers off, so the red line is smoother. f.noise_detail(4) puts them back.
- Adding f.frame_count * 0.02 to x makes the blue hills scroll.

**Make it yours**

- Change the seed 2026 for a new landscape.
- Change the 0.01 in x * 0.01: smaller is smoother, bigger is rougher.
- Change the scroll speed: the 0.02 in f.frame_count * 0.02.
- Change f.noise_detail(1) to 8 and look at the red line become jagged.
- Use noise for colour: f.fill(f.noise(x * 0.01) * 255) in the landscape loop.

</details>

Source: [`examples/gallery/randomness/03_noise.py`](../../examples/gallery/randomness/03_noise.py)

## Useful maths

### Mapping and blending numbers

![Mapping and blending numbers](images/maths-01_map_and_lerp.png)

map_range re-scales a number from one range to another; lerp finds a point part of the way between two numbers; norm says how far along a range a number is; mag measures an arrow.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.map_range(value, in_low, in_high, out_low, out_high) moves a number from one range to another. Here 0 to 11 becomes 40 to 600 for the x, and 230 to 30 for the shade.
- f.lerp(a, b, t) finds the number part of the way from a to b. At t = 0 it gives a, at 1 it gives b, and at 0.5 it gives the middle. It is used for both x and y along the line.
- f.norm(value, low, high) says how far along a range a number is, from 0 to 1. The circles turn green once they pass the half way mark.
- f.mag(dx, dy) measures the length of an arrow from its two sides. It gives the length of the line.

**Make it yours**

- Change range(12) to range(20), and both 11s in the first loop to 19, for more circles.
- Swap 230 and 30 in the shade line, so the circles go from dark to light.
- Change the 0.5 in the f.norm() test to move where the colour switches.
- Change range(9) and i / 8 to range(17) and i / 16 for more circles on the line.
- Move the line's end point and watch the length in the text change.

</details>

Source: [`examples/gallery/maths/01_map_and_lerp.py`](../../examples/gallery/maths/01_map_and_lerp.py)

## Interaction

### Follow the mouse

![Follow the mouse](images/interaction-01_follow_the_mouse.png)

A circle sits under the mouse. It turns red while a button is held, and the up and down arrow keys make it bigger or smaller.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.mouse_x and f.mouse_y are where the mouse is now. The circle is drawn there in every frame.
- f.is_mouse_pressed is True while a mouse button is held. The fill is chosen from it.
- f.key_down("up") is True for as long as that key is held. Every frame it is held, size grows by 2, so the change is smooth.
- max(10, size - 2) stops the circle getting smaller than 10.
- f.background() wipes the window at the start of each frame, so only one circle shows.

**Make it yours**

- Change the 2 in size += 2 to make the circle grow faster.
- Change the two colours in the f.fill() line.
- Use f.key_down("left") and f.key_down("right") to change something else, such as the circle's colour.
- Leave a trail: delete the f.background() line and the f.text() line. The circles now pile up.
- Draw a second circle at (f.width - f.mouse_x, f.height - f.mouse_y). It moves the opposite way.

</details>

Source: [`examples/gallery/interaction/01_follow_the_mouse.py`](../../examples/gallery/interaction/01_follow_the_mouse.py)

### A paint program

![A paint program](images/interaction-02_paint.png)

Drag the mouse to paint. The wheel changes the brush, the keys r, g and b pick a colour, and c clears the page. A right click drops a dot.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- Callbacks are functions with special names, such as mouse_dragged(). You define them, and funground calls them when something happens.
- f.background("white") is in setup(), so it runs once. draw() never wipes the canvas, and the paint stays.
- mouse_dragged() draws a line from f.pmouse_x, f.pmouse_y (where the mouse was last frame) to f.mouse_x, f.mouse_y (where it is now). That joins the strokes up smoothly.
- mouse_pressed() checks f.mouse_button and draws a dot on a right click. mouse_wheel(delta) changes the brush size, and f.constrain() keeps it between 1 and 40.
- key_pressed() uses f.key to clear or to pick a colour. key_typed() prints the key to the console.
- draw() redraws the strip at the bottom each frame, so the words stay up to date.

**Make it yours**

- Add colours: put "y": "gold" in the dictionary in key_pressed().
- Change the brush limits: 1 and 40 in f.constrain().
- Change the starting colour (colour = "navy") or the starting brush (brush = 8).
- Make the right click drop a bigger dot: change brush * 3 to brush * 6 in mouse_pressed().
- Delete the print line in key_typed() if you do not want the messages in the console.

</details>

Source: [`examples/gallery/interaction/02_paint.py`](../../examples/gallery/interaction/02_paint.py)

### Move with the keyboard

![Move with the keyboard](images/interaction-03_keyboard_mover.png)

The arrow keys move a circle. The space bar changes its colour. The words at the bottom say which key came up last.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- There are two ways to read the keyboard. For smooth movement, ask in every frame whether a key is held: f.key_down("left").
- For one-off actions, define key_pressed(). It runs once for each press, and f.key says which key it was. Here the space bar switches the colour.
- key_released() runs when a key comes back up, and the sketch writes the key into message.
- Each held key changes x or y by speed. f.constrain() then keeps the circle inside the window.
- draw() wipes with f.background() and draws the circle at x, y every frame.

**Make it yours**

- Change speed = 4 for a faster or slower circle.
- Add the letter keys: write if f.key_down("a") or f.key_down("left"): to move with either.
- Change the two colours in key_pressed(), or add a third.
- Make a key change the size. Use f.key == "b" in key_pressed() and a size variable in f.circle().
- Add a second circle that moves with w, a, s and d.

</details>

Source: [`examples/gallery/interaction/03_keyboard_mover.py`](../../examples/gallery/interaction/03_keyboard_mover.py)

### The window: cursor, size and full screen

![The window: cursor, size and full screen](images/interaction-04_window.png)

The pointer is a hand over the button and crosshairs everywhere else. Press f for full screen, 1, 2 or 3 to change the window's size, and h to hide the pointer.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.cursor() picks the mouse pointer: "arrow", "cross", "hand", "move", "text" or "wait". f.no_cursor() hides it.
- over_button() compares f.mouse_x and f.mouse_y with the button's box. draw() uses it to pick the cursor and the colour.
- f.full_screen() makes the window fill the screen. f.width and f.height then become the screen's size.
- f.resize_canvas() changes the size when you press 1, 2 or 3. The sizes are in the SIZES dictionary.
- Everything is placed with f.width and f.height, so the drawing fits whatever the size is.

**Make it yours**

- Add a size: put "4": (300, 600) in SIZES. Press 4 to try it.
- Change "hand" to "move" or "wait" to see other pointers.
- Change the size of the button: the 90 and 30 are half its width and height. Change them in over_button() and in f.rect() together.
- Make a second button lower down and give it its own over test.
- Change the colours in f.background() and f.fill().

</details>

Source: [`examples/gallery/interaction/04_window.py`](../../examples/gallery/interaction/04_window.py)

### Sliders, a checkbox and a button

![Sliders, a checkbox and a button](images/interaction-05_controls.png)

A slider, a checkbox and a button sit in a panel below the canvas. The sliders set the number and the length of the petals, the checkbox makes the flower spin, and the button picks the next colour.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.create_slider(), f.create_checkbox() and f.create_button() each make one control. Make them in setup() and keep each in a variable.
- In draw(), ask a control for its value. petals.value() gives the slider's number and spin.checked() says if the box is ticked.
- next_colour.clicked() is true if the button was clicked since it was last asked, so a click moves one step along COLOURS (two quick clicks between frames count as one).
- The petals are drawn with a loop. Each one is turned 360 / count degrees from the last, using f.rotate() between f.push() and f.pop().
- f.translate() at the start moves the middle of the flower to the middle of the canvas.

**Make it yours**

- Add a colour: put another (red, green, blue) group in COLOURS.
- Change the slider ranges. In f.create_slider(3, 24, 9) the numbers are lowest, highest and start.
- Add a third slider for the size of the middle circle, and use its value() in f.circle(0, 0, 18).
- Change the 1.5 in turn += 1.5 for a faster or slower spin.
- Change the 150 in f.fill(red, green, blue, 150) to make the petals more or less see-through.

</details>

Source: [`examples/gallery/interaction/05_controls.py`](../../examples/gallery/interaction/05_controls.py)

## Saving your work

### Saving your work

![Saving your work](images/saving-01_save_a_picture.png)

A tomato circle is drawn and saved twice, as my_picture.png and my_picture.pdf. A PDF, or an SVG, is made of shapes, so it stays sharp at any size.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.save("my_picture.png") writes the frame when it is finished. The file goes in the folder the sketch runs from.
- The file ending says the format. .png makes a picture of pixels. .pdf and .svg make a picture of shapes.
- The save is inside if f.frame_count == 0, so it happens once, on the first frame. Without that test, it would save again in every frame.
- f.background(), f.fill() and f.circle() make the drawing. f.text() writes on it.

**Make it yours**

- Change the names in f.save() to your own. Keep the endings.
- Save an SVG as well: f.save("my_picture.svg").
- Change the picture: use other shapes, colours and words before the save.
- Save a different frame: change 0 in f.frame_count == 0 to 30. Then make something change with f.frame_count, so the saved frame is different.
- Change the colour in f.fill("tomato") before you save.

</details>

Source: [`examples/gallery/saving/01_save_a_picture.py`](../../examples/gallery/saving/01_save_a_picture.py)

### A picture with a transparent background

![A picture with a transparent background](images/saving-02_transparent_png.png)

f.clear() makes every pixel transparent. A PNG saved afterwards keeps the transparency, so the shape can go on any background later. The window shows transparent as black.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.clear() makes the whole canvas see-through. f.background() would paint it a solid colour.
- f.fill(), f.stroke() and f.stroke_width() set the look of the circle, and f.circle() draws it.
- f.save("sticker.png") writes the frame. A PNG can hold transparency. Pixels the circle did not cover stay see-through.
- The save runs once, on the first frame, because of f.frame_count == 0.
- To see it, open sticker.png in a program that shows transparency, or place it on a coloured page.

**Make it yours**

- Change the colours in f.fill() and f.stroke().
- Make a different sticker: draw a few shapes, or some text, in place of the circle.
- Make part of it half see-through: use f.fill(255, 99, 71, 128). The last number is the alpha.
- Change the size: f.circle(320, 200, 260) has a diameter of 260.
- Change the file name in f.save().

</details>

Source: [`examples/gallery/saving/02_transparent_png.py`](../../examples/gallery/saving/02_transparent_png.py)

### Saving an animation as frames

![Saving an animation as frames](images/saving-03_save_frames.png)

Twelve coloured dots go round in a circle. f.save_frames() saves 30 numbered pictures of it, which loop without a jump when they are joined up.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.save_frames("frames/####.png", 30) saves this frame and the next 29. The #### is replaced by the frame number: frames/0001.png, frames/0002.png and so on.
- It is called once, on the first frame, by the test f.frame_count == 0.
- The twelve dots are 30 degrees apart. The animation turns by 30 degrees in 30 frames, so the last frame leads straight back to the first.
- The colour and the size depend only on the angle, so they join up too. f.hsb() makes the colour.
- A program such as ffmpeg can join the pictures into a video or a GIF. Chapter 13 of the guide shows how.

**Make it yours**

- Change the 140 in the dot position to make a bigger or smaller circle.
- Change the size of the dots: the 30 in f.circle() is the middle size.
- Change the 30 in f.save_frames() to save fewer or more pictures.
- Change the 80 in f.hsb() to make the colours paler or stronger.
- Change the folder: "pics/####.png".

</details>

Source: [`examples/gallery/saving/03_save_frames.py`](../../examples/gallery/saving/03_save_frames.py)

### A poster file

![A poster file](images/saving-04_poster_file.png)

This script draws a poster and saves it as poster.pdf and poster.svg, and again as poster_final.pdf and poster_final.svg. The files carry more than a picture.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- The poster has four layers, made with f.layer("name"). The "notes" layer is hidden with f.hide_layer(), so it is in the files but switched off.
- The words are real text, with English, Hindi and an emoji. funground's fallback fonts draw the Hindi and the emoji.
- The PDF opens in Acrobat or Illustrator, with the layers in the layers panel. The SVG opens in Inkscape or Illustrator, where the layers are Inkscape layers. The text can be selected and changed.
- To edit the text, the font must be installed on your computer. For Hindi in Illustrator, switch on the World-Ready Composer in its Type settings. Guide chapter 13 has more on fonts.
- Save two copies for a handoff. poster.pdf and poster.svg have live text, for you to edit. poster_final.pdf and poster_final.svg use text="shapes". Every letter is a shape, so they look right without the font. The layers are still layers, but the letters cannot be edited.
- The gallery picture shows the poster. The hidden notes are not in it.

**Make it yours**

- Change the headline "Open Day" and the other words.
- Change the gradient colours in the "background" layer.
- Hide another layer: f.hide_layer("artwork") after drawing it.
- Add a layer of your own with a new with f.layer("stars"): block.
- Save a copy with a different name, such as f.save("poster2.svg", text="shapes").

</details>

Source: [`examples/gallery/saving/04_poster_file.py`](../../examples/gallery/saving/04_poster_file.py)

## Documents and pages

### A booklet with three pages

![A booklet with three pages](images/documents-01_booklet.png)

A script can make a document. Three pages are drawn, and f.save("booklet.pdf") writes them into one PDF. The gallery picture shows the last page, which is on its side.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.new_page() ends one page and starts the next. A size name such as "A5" sets the page size.
- Colours and text settings carry over to the next page, so page 2 does not set its size again.
- f.page_size("A5", landscape=True) gives the width and height as numbers. They go straight into f.new_page(*...) for the last page. The * unpacks the pair into two values.
- f.linear_gradient() fills the cover and the last page with a smooth blend of colours.
- f.text_box() wraps a long line of text inside a box, and f.text_align() places it.
- f.save("booklet.pdf") writes every page into one PDF. f.page_count() says how many there are, and f.show() shows the last page in a window.

**Make it yours**

- Change "A5" to "A4" or "A6" in the first f.new_page() call.
- Change the texts, the title and the colours on the three pages.
- Add a fourth page. Call f.new_page() and draw on it before f.save().
- Make the last page upright. Replace the page_size line with a plain f.new_page().
- Draw more on page 2. Use f.width and f.height to place shapes, so they fit if you change the size.

</details>

Source: [`examples/gallery/documents/01_booklet.py`](../../examples/gallery/documents/01_booklet.py)

### A flip book saved as a GIF

![A flip book saved as a GIF](images/documents-02_flip_book.png)

Every page of a script is one frame of a GIF. Eight pages show a ball bouncing across, and f.save("flip_book.gif") writes them in order. The gallery picture shows the last page.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.size(320, 240) sets the size of every page. All the pages must be the same size.
- f.frame_duration(0.15) says how long each page is shown, in seconds.
- The loop draws one page for each step. f.new_page() starts each new page after the first.
- across goes from 0 to 1 over the pages. It sets the ball's x, and height sets how high the ball is. height is 0 at both ends and 1 in the middle, which makes the bounce.
- The shadow gets smaller as the ball rises, so f.ellipse() uses 40 - 20 * height.
- f.save("flip_book.gif") writes every page, and the GIF loops for ever. An MP4 works the same way with f.save("flip_book.mp4"), but it needs the free program ffmpeg.

**Make it yours**

- Change STEPS = 8 to a bigger number for a smoother flip book. Try 16.
- Change 0.15 in f.frame_duration() to speed it up or slow it down.
- Change 140 in the ball's y value to make it bounce higher or lower.
- Change the colours in f.background() and f.fill().
- Make the ball grow as it rises: use 40 + 20 * height as its size.

</details>

Source: [`examples/gallery/documents/02_flip_book.py`](../../examples/gallery/documents/02_flip_book.py)

## Pictures and images

### Loading and drawing an image

![Loading and drawing an image](images/images-01_load_image.png)

f.load_image() reads a picture file and gives you a picture. f.image() draws it at its own size, smaller, turned and half see-through.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.load_image("data/photo.jpg") reads PNG, JPEG, GIF, BMP and TGA files. A relative path is looked for next to this file. It runs once, outside draw(), so the file is read only once.
- f.image(photo, x, y) draws the picture at its own size, with its top-left corner at (x, y).
- Give a width and a height and the picture is stretched to fit.
- A picture follows f.translate(), f.rotate() and f.opacity() like any other drawing. The smaller copy is turned inside f.saved_state(), so the turn stays inside it.
- The red stripe shows that the last copy, with f.opacity(128), is half see-through.

**Make it yours**

- Put your own picture in the data folder and change "data/photo.jpg" to its name.
- Change the 160 and 120 in the turned copy to make it bigger. Keep 4 by 3 so it is not squashed.
- Change the -10 in f.rotate() to turn it another way.
- Change the 128 in f.opacity() from 0 (gone) to 255 (solid).
- Draw the photo again at several places with a loop.

</details>

Source: [`examples/gallery/images/01_load_image.py`](../../examples/gallery/images/01_load_image.py)

### Tinting a picture and drawing part of it

![Tinting a picture and drawing part of it](images/images-02_tint_and_parts.png)

The same photo is drawn three times with a tint, and then three small parts of it are drawn bigger. A tint colours every picture drawn after it.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.tint() multiplies each pixel's red, green and blue by the tint, and its alpha too. f.tint(255, 170, 120) keeps all the red and takes some green and blue away, which looks warm.
- f.tint(255, 120) is white at about half strength, so the picture is half see-through.
- f.no_tint() stops the tint. Without it, every later picture would be tinted too.
- f.image(photo, x, y, w, h, sx, sy, sw, sh) draws only part. The last four numbers are the left, top, width and height of the part, in the photo's own pixels.
- The part is drawn into the box x, y, w, h, so a small part fills a bigger box.

**Make it yours**

- Change the three numbers in a tint. Try f.tint(100, 255, 100) for green.
- Use a colour name, as the last picture does: f.tint("gold") or f.tint("skyblue").
- Change the numbers in a part, such as 130, 160, 100, 75, to pick out a different bit.
- Make a part smaller, such as 50 by 38, to zoom in more.
- Draw a part into a tall, thin box and see how it stretches.

</details>

Source: [`examples/gallery/images/02_tint_and_parts.py`](../../examples/gallery/images/02_tint_and_parts.py)

### Reading and writing single pixels

![Reading and writing single pixels](images/images-03_pixels.png)

Five small tricks work on single pixels. A tile is built with f.set() and read with f.get(), colours are swapped over, and a band of the canvas turns grey.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.set(x, y, colour) makes one pixel a colour. f.get(x, y) reads one back as a colour, with .red, .green and .blue.
- f.get(x, y, w, h) with a size gives a picture, which is a copy of that part of the canvas.
- f.load_pixels() copies the canvas into the list f.pixels. It holds four numbers for each pixel (red, green, blue, alpha), row by row.
- The loops change the numbers in the list. f.update_pixels() writes them back to the canvas. A picture made with f.create_graphics() has its own load_pixels() and update_pixels(), used on the scene copy.
- f.create_graphics(w, h) makes an empty picture to draw on. The tile and the scene use it.
- A Python loop over every pixel is slow, so the example keeps the areas small.

**Make it yours**

- Change the 14 and 12 in make_tile() to change its colours.
- Change what the swap does: in the loop, set pixels[i + 1] = 0 to remove the green.
- Change the grey band: the range(350, 400) says which rows. Try range(0, 400) to grey everything.
- Change the wave: use 18 * math.sin(x / 30) with other numbers for a bigger or tighter wave.
- Change probe_x and probe_y to read the colour from another place.

</details>

Source: [`examples/gallery/images/03_pixels.py`](../../examples/gallery/images/03_pixels.py)

### Changing pictures: copy, resize, mask and filters

![Changing pictures: copy, resize, mask and filters](images/images-04_filters.png)

One photo is copied, shrunk and put through a set of filters. A mask lets a round hole show the photo. The big photo is never changed, only copies of it.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- picture.copy() makes a new picture. Changing the copy does not touch the first.
- picture.resize(w, h) changes the size of a picture.
- A picture's filter(kind) changes every pixel. The kinds are "threshold", "gray", "invert", "blur", "posterize", "erode", "dilate" and "opaque". Some take a value, such as pic.filter("blur", 3).
- picture.mask(other) lets the other picture decide what shows through. Its alpha is what counts, so a black circle drawn on a see-through picture makes a round hole.
- f.filter() does the same to the whole canvas. Here it is used once, then f.get() picks the result up as a new picture.
- filtered() and put() are helper functions, so each cell of the grid is one short line.

**Make it yours**

- Change the 3 in filtered("blur", 3) to blur more or less.
- Change the 4 in "posterize" to 2 or 8.
- Try a different filter in a cell, such as "invert" in place of "gray".
- Change the circle size in masked(): 100 is its diameter.
- Use a different shape for the mask: draw hole.rect(...) in place of hole.circle(...).

</details>

Source: [`examples/gallery/images/04_filters.py`](../../examples/gallery/images/04_filters.py)

### Loading an SVG drawing

![Loading an SVG drawing](images/images-05_svg.png)

f.load_svg() reads an SVG file and gives you a picture. It is made of shapes, not pixels, so it stays sharp when it is large. f.svg_paths() gives the same shapes as paths.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.load_svg("data/badge.svg") works like f.load_image(). A relative path is looked for next to this file.
- f.image() draws the badge small, large and turned. It follows f.translate() and f.rotate().
- f.svg_paths() gives one path for each shape in the file. The first, the round plate, is kept in plate.
- A path can be changed with .translate() and .scale() and combined with other paths. plate - inner cuts the middle out and leaves a ring.
- f.clip(ring) means anything drawn afterwards only shows inside the ring. The tomato stripes are clipped to it.
- f.saved_state() puts the clip and the transforms away again.

**Make it yours**

- Use your own SVG: put it in the data folder and change both file names.
- Change 0.6 in the inner scale to make the ring thicker or thinner.
- Change the stripe colour in f.stroke("tomato").
- Change the 14 in range(-160, 320, 14) to space the stripes closer or wider.
- Draw the badge many times in a loop, with a different size each time.

</details>

Source: [`examples/gallery/images/05_svg.py`](../../examples/gallery/images/05_svg.py)

### A mirror of dots

![A mirror of dots](images/images-06_mirror_of_dots.png)

You, drawn as a grid of white dots on black. Bright parts of you get big dots and dark parts get small ones. Move around and the dots follow. With no camera, it draws the same dots from a photo, so it always works.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- camera.open() makes a camera object, and cam.start(400, 300) opens it. The computer asks your permission first. It opens only here, and the light goes off when the sketch ends.
- cam.picture() is a still copy of the latest frame. It is an ordinary picture, so picture.get(x, y) gives the colour at one point.
- Looking at a grid of points, one every 10 pixels, is quick. Looking at every pixel of every frame would not be.
- The size of each dot comes from the brightness: red, green and blue added up, divided by 765 (3 x 255).
- cam.is_ready() is False until the first frame arrives, and for ever if there is no camera. Then the sketch loads a photo with f.load_image() and draws that instead.

**Make it yours**

- Change STEP to 6 for more, smaller dots, or to 16 for fewer and bigger ones.
- Change the background and the dot colour. Try dark dots on a white background.
- Draw squares with f.square() or letters with f.text() in place of circles.
- Show the colour of the dot: use f.fill(c) in place of the white.
- Call cam.start(400, 300, mirror=False) to see what the camera sees, not a mirror.

</details>

Source: [`examples/gallery/images/06_mirror_of_dots.py`](../../examples/gallery/images/06_mirror_of_dots.py)

### Photo booth

![Photo booth](images/images-07_photo_booth.png)

The camera, live on the canvas, with buttons along the top. Record starts a take and Stop ends it; Pause holds it in between. While a take is recording, the picture has a red frame, a blinking light and a timer, and while it is paused the frame turns amber. Stop saves the take as take.gif, and the sound heard during it as take.wav. Photo saves a still picture, and - and + zoom in for a close-up. With no camera, it shows a photo.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- camera.open() makes a camera object, and cam.start() opens it. f.image(cam, ...) draws its latest frame, here only its middle part when zoomed in.
- cam.record(MAX_TAKE) starts a clip that keeps one frame for each frame the sketch draws. clip.pause() and clip.resume() hold and continue it, and clip.stop() ends it. clip.save("take.gif") writes the animated GIF.
- mic.capture(seconds) gives the sound of the last few seconds as a sound. The sketch takes one piece of sound each time a recording stretch ends (Pause or Stop), joins them with sound.sequence() and saves take.wav, so the pauses are left out.
- f.millis() measures how long each stretch really took. Counting frames would not do: a slow phone draws fewer than 15 a second, and the sound would be cut short.
- The buttons are rectangles the sketch draws. mouse_pressed() checks which one the mouse is inside.
- cam.save("photo.png") writes a still photo. camera.names() lists the cameras, and the sketch prints them. With no camera or no microphone the sketch still runs.

**Make it yours**

- Change MAX_TAKE for longer takes, up to 10 seconds.
- Change f.run(fps=15) to 10 for a smaller file, or to 24 for smoother movement.
- Add f.tint("gold") or another colour before f.image() for a coloured filter.
- Number the files, such as "take-1.gif", "take-2.gif", so a new take does not replace the last one.
- Load take.gif and take.wav in another sketch and make the video react to the sound.

</details>

Source: [`examples/gallery/images/07_photo_booth.py`](../../examples/gallery/images/07_photo_booth.py)

### Play a take

![Play a take](images/images-08_play_a_take.png)

A short video, played back under your control. Drag across the picture to scrub through it, frame by frame. The arrow keys change the speed, and below zero it plays backwards. Space pauses. It plays your own take.gif when one is next to the sketch (save one with the photo booth), and a little film of a paper boat when there is none.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- camera.load_clip("take.gif") reads an animated GIF into a clip: len(clip) counts its frames, clip.frame(i) gives frame i as a picture, and clip.fps is how fast it was made to play.
- The sketch keeps a playhead, a number that can sit between two frames. Each frame of the sketch moves it on by speed * clip.fps / 30, so speed 1 plays the clip at its own pace, 2 twice as fast, -1 backwards.
- int(playhead) % len(clip) picks the frame to show, so the clip loops both ways.
- While the mouse is pressed, f.map_range() turns the mouse's x into a frame number: that is scrubbing.
- try and except FileNotFoundError fall back to the boat when there is no take.gif.

**Make it yours**

- Make it a boomerang: when the playhead reaches the end, turn the speed round.
- Leave a trail: draw the two frames before this one first, with f.opacity(60).
- Save the frame on the screen with f.save("still.png") when you press S.
- Try f.filter("posterize", 4) after drawing the frame.

</details>

Source: [`examples/gallery/images/08_play_a_take.py`](../../examples/gallery/images/08_play_a_take.py)

### You as a line drawing

![You as a line drawing](images/images-09_line_drawing.png)

The camera turned into lines, live. Wherever the picture changes from light to dark there is a line, so your face, your hands and the room become a moving drawing. Press Space to switch between white lines on black and dark lines on paper. With no camera, the photo is drawn in lines.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- cam.picture() gives the camera's latest frame as an ordinary picture, which is yours to change.
- picture.filter("edges") keeps only the outlines: white where the brightness changes, black where it stays the same. Colours of the same brightness make no line.
- picture.filter("invert") then swaps black and white, for dark lines on paper.
- f.image() draws the changed picture. The camera itself is never changed: each frame starts from a new copy.

**Make it yours**

- Blur first, with picture.filter("blur", 2), for fewer, calmer lines.
- Draw the camera itself, then the lines on top with f.opacity(120), for an outlined photo.
- Use f.tint("gold") before f.image() for coloured lines.
- Try f.filter("edges") on your own drawings, not only on the camera.

</details>

Source: [`examples/gallery/images/09_line_drawing.py`](../../examples/gallery/images/09_line_drawing.py)

### In front of a picture

![In front of a picture](images/images-10_in_front_of_a_picture.png)

You, standing in front of a sunset. Press E while you are out of view, so the camera sees the empty room. Then step back in: whatever looks like the empty room becomes see-through, and the sunset shows behind you. With no camera, a drawn figure sways in a drawn room, so it always works.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- cam.picture() is a still copy of the latest frame. Take one of the empty room and keep it.
- picture.remove_background(empty, tolerance=30) makes every pixel see-through that is almost the same as the same pixel of the empty room. The tolerance is how different a pixel may be and still count as the same.
- A camera flickers a little, even in a still room, so a tolerance of 0 rarely works. Raise it if specks are left.
- Draw the new background first with f.image(). Then draw the cut-out picture on top: you are in front.
- picture.remove_color() does the same for one colour, such as a green cloth, with no empty room.

**Make it yours**

- Change TOLERANCE to 10, then 80. See what is left behind each time.
- Hang a green cloth behind you and use picture.remove_color("green", tolerance=60) instead.
- Draw a moving background in place of the photo, such as drifting circles.
- Draw something between the background and you, such as f.text(), for a title behind your head.

</details>

Source: [`examples/gallery/images/10_in_front_of_a_picture.py`](../../examples/gallery/images/10_in_front_of_a_picture.py)

### Drag the outline

![Drag the outline](images/images-11_drag_the_outline.png)

A drawn person is cut out of a drawn room and set in front of a new sky. Red dots mark the outline of the cut-out. Drag a dot with the mouse and the shape that cuts the picture follows it. Pull a dot in to trim the person, or push it out to show more of the room.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- picture.remove_background(empty, tolerance=30, tidy=True) removes the room. The ball on the floor is a speck, so tidy drops it. The pocket is the colour of the wall, so it is a hole, and tidy fills it with the picture's own colours.
- picture.outline(40) gives the border of what is left as a list of 40 (x, y) points, spread evenly along it.
- f.path().polygon(points) turns the list into a shape. f.draw_path() draws its yellow line.
- f.clip(path) inside f.saved_state() draws the photo only inside the shape. Because the shape is built again in every frame, a point you move changes the cut at once.
- mouse_pressed() grabs the nearest dot, mouse_dragged() moves it and mouse_released() lets go.

**Make it yours**

- Change POINTS to 12, then 120. See how few dots still cut the person well.
- Drag a dot far out. What does the cut show there?
- Draw a different person in draw_figure(), or move the ball next to the legs.
- Add a key_pressed() that prints points, so you can keep your own correction.

</details>

Source: [`examples/gallery/images/11_drag_the_outline.py`](../../examples/gallery/images/11_drag_the_outline.py)

## Pixels to marks

### From pixels to marks, step 1: a grid of colours

![From pixels to marks, step 1: a grid of colours](images/pixels-01_a_grid_of_colours.png)

A photo, cut into a grid of squares. Each square takes the colour of the photo at its centre, so the picture becomes a mosaic, like a picture made of tiles or a very old computer game. This is the first step of the project From pixels to marks in the guide.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- A picture is a grid of pixels, and each pixel is a colour. photo.get(x, y) gives the colour at one point.
- Two loops walk over the canvas in steps of CELL: the outer loop goes down, the inner loop goes across.
- For each cell the sketch reads the colour at the cell's centre and fills a square of that colour.
- Nothing is drawn of the photo itself: the squares are the whole picture.

**Make it yours**

- Change CELL to 10 for more detail, or to 40 for big, bold tiles.
- Draw circles with f.circle() instead of squares.
- Leave a gap between tiles: draw each square 2 pixels smaller than CELL.
- Put f.stroke("white") before the loops for a grid of lines.

</details>

Source: [`examples/gallery/pixels/01_a_grid_of_colours.py`](../../examples/gallery/pixels/01_a_grid_of_colours.py)

### From pixels to marks, step 2: dots by brightness

![From pixels to marks, step 2: dots by brightness](images/pixels-02_dots_by_brightness.png)

The same grid, but now every cell is a black dot on white paper, and the colour decides only its size: dark parts of the photo give big dots, light parts small ones. From a step back the dots become the picture again. Printers have used this trick, called halftone, for over a hundred years.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- colour.brightness is a number from 0 (black) to 100 (white).
- f.map_range() turns brightness into a diameter: 0 becomes the whole cell, 100 becomes nothing.
- The dot is drawn at the centre of its cell, with no outline.
- min() keeps the point read inside the photo: 400 is not a whole number of cells, so the last column of cells reaches past its edge.
- The background is white, so where the photo is light there is mostly paper.

**Make it yours**

- Swap the colours: white dots on black, with big dots where the photo is light.
- Change CELL. Small cells give a finer picture, big ones an abstract pattern.
- Draw squares with f.rect() instead of dots, centred in the cell.
- Colour each dot with the photo's own colour, as in step 1, and keep the size from brightness.

</details>

Source: [`examples/gallery/pixels/02_dots_by_brightness.py`](../../examples/gallery/pixels/02_dots_by_brightness.py)

### From pixels to marks, step 3: the live camera

![From pixels to marks, step 3: the live camera](images/pixels-03_live_camera.png)

Step 2's dots, drawn from your camera, again and again. Move, and the dots follow. With no camera it keeps using the photo, so the sketch still works.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- The drawing from step 2 moved into draw(), which runs many times a second.
- cam.picture() gives the camera's latest frame as a picture, so the rest of the code does not change at all: only the line that chooses the picture is new.
- camera.open() and cam.start() open the camera. If there is none, the try and except keep the photo instead.
- f.run(fps=15) asks for 15 frames a second: the dots are a lot of work, and 15 is plenty.

**Make it yours**

- Change CELL while it runs: try 8 for detail or 24 for a bold poster.
- Add f.filter("blur", 1) to the picture before reading it, for smoother dots.
- Save a frame with f.save("dots.png") in key_pressed().
- Use squares, or the photo's own colours, as in the earlier steps.

</details>

Source: [`examples/gallery/pixels/03_live_camera.py`](../../examples/gallery/pixels/03_live_camera.py)

### From pixels to marks, step 4: grid and contrast

![From pixels to marks, step 4: grid and contrast](images/pixels-04_grid_and_contrast.png)

Now the mouse holds the controls. Left and right change the size of the grid, from fine to coarse. Up and down change the contrast: at the top the dots are bold, with only big dots and paper, and at the bottom they are gentle and grey-looking.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.map_range() turns the mouse's x into a cell size from 6 to 30 pixels. round() keeps it a whole number.
- Contrast is a power: brightness from 0 to 1, raised to a power from 0.5 to 3. A power above 1 pushes middle greys towards dark, so more dots grow big; below 1 pushes them towards light.
- The two numbers are shown at the top, so you can write down the settings you like.
- With no camera the photo is used, as in step 3.

**Make it yours**

- Swap the mouse directions, so up and down change the grid.
- Use the arrow keys instead of the mouse, with key_pressed().
- Show the settings only while a key is held.
- Keep a picture you like with f.keep(), which also saves the settings.

</details>

Source: [`examples/gallery/pixels/04_grid_and_contrast.py`](../../examples/gallery/pixels/04_grid_and_contrast.py)

### From pixels to marks, step 5: other marks

![From pixels to marks, step 5: other marks](images/pixels-05_other_marks.png)

The dots are only one choice. Press 1, 2 or 3 to change the mark: letters chosen by brightness, so the picture is written in characters; short lines that turn with brightness, like strokes of a pen; or the words of a sentence, one per cell, sized by darkness. Each mark gives the same photo a different voice.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- MARKS is a string of characters from light to dark. The brightness picks one by its position in the string, so dark cells get dense characters like @ and light cells get a dot or a space.
- A line is drawn inside f.saved_state(): f.translate() moves to the cell's centre and f.rotate() turns it by an angle that comes from brightness, then f.line() draws it.
- The words come round again and again: the cell's number, modulo the number of words, picks one.
- key_pressed() remembers the chosen mark in a variable; draw() asks which mark to draw.

**Make it yours**

- Change MARKS to your own characters, from light to dark.
- Write your own sentence in WORDS.
- Make the lines longer, or let brightness change their width with f.stroke_width().
- Add a fourth mark: a small shape you draw, chosen with the key 4.

</details>

Source: [`examples/gallery/pixels/05_other_marks.py`](../../examples/gallery/pixels/05_other_marks.py)

### From pixels to marks, step 6: a palette and a GIF

![From pixels to marks, step 6: a palette and a GIF](images/pixels-06_palette_and_gif.png)

The dots get colour, but only from a palette of three colours you choose: dark cells take the first, middle ones the second and light ones the third, on a paper of your choice. Fewer colours make a stronger picture, like a print. Press G to keep two seconds of it as a GIF.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- PALETTE holds three colours, from dark to light. f.lerp_color() blends between neighbours, so the colours change smoothly with brightness instead of jumping.
- The dot's size still comes from darkness, as in step 2, so the picture keeps its shape.
- f.save_gif("dots.gif", 2) keeps the next two seconds. Saving a GIF takes a moment, so the bar says "Saving" while it records and "Saved" afterwards.
- With no camera the photo is used, and the GIF shows it still.

**Make it yours**

- Choose your own palette and paper: a sunset, the sea, your school colours.
- Use four colours: add one to PALETTE and change how the blend is picked.
- Leave out the size change, so every dot is the same and only the colour speaks.
- Make the GIF longer, and remember that a long GIF is slow to save.

</details>

Source: [`examples/gallery/pixels/06_palette_and_gif.py`](../../examples/gallery/pixels/06_palette_and_gif.py)

## Models: your body and your hands

### A stick figure from your own photo

![A stick figure from your own photo](images/models-01_stick_figure.png)

A photograph with a green stick figure on it, and the same stick figure alone beside it. The computer finds the body, and the sketch joins the points it found. Press the button to keep the stick figure by itself as a picture. It uses your own photo when you give it one, and a photograph of the cricketer Kumar Sangakkara until then (photo by Sampath s at the English Wikipedia, from Wikimedia Commons, CC BY-SA 3.0; see data/SOURCES.md). It needs the models library, which is a separate install: funground-ml.

*Photo: Sampath s at the English Wikipedia, Wikimedia Commons ([File:Kumar Sangakkara.jpg](https://commons.wikimedia.org/wiki/File:Kumar_Sangakkara.jpg)), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). This picture is CC BY-SA 3.0 too.*

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- The sketch tries my_photo.jpg, my_photo.png, my_photo.jpeg and my_photo.svg in turn. A photo opens with f.load_image(); a drawing made in a vector app (.svg) opens with f.load_svg(), and the model looks at it as it is drawn. When there is no file of those names, it opens PHOTO instead: the cricket photograph.
- ml.pose(photo) looks for a body in a picture. It gives a body with 33 named points, or None if no one is there. The first run downloads the pose model (once) into a models folder beside the sketch.
- draw() asks for the body until it has one (in Play the answer comes a few frames later, while the model starts). Then draw_figure() draws the figure once, on a see-through picture the size of the photo (f.create_graphics). Each point is in the photo's own pixels, so the figure lines up with the body.
- BONES is a list of pairs of names. The loop looks each name up in body.points and draws a line between the two points. A bone is bright when the model is sure of both ends (body.scores says how sure it is of each point, from 0 to 1) and faint when one end is a guess: in the cricket photograph the whole body can be seen, so every bone is bright, but in a photo with an arm hidden behind the body, that arm is faint. Tick All 33 points and draw_figure() draws again with MORE_BONES too (the face, the hands and the feet) and a dot on every point the model gives.
- draw() shows the photo with the figure over it on the left, and the figure alone on the right. f.image(picture, x, y, w, h) scales both to the canvas.
- The button saves only the figure's picture, so stick_figure.png has the figure on a see-through background and no photo. In Play it shows up under the canvas: press Keep to put it in My files. On your computer it goes in the folder you ran the sketch from.

**Make it yours**

- Try another photo: change PHOTO to "data/standing_woman_640.jpg". Then use your own photo. In Play: open My files, press Add file and choose a photo of one whole person, then press Rename beside it and call it my_photo (the .jpg or .png ending stays). On your computer: put the photo beside this sketch and call it my_photo.jpg or my_photo.png. Run the sketch again. A drawing works too: draw a whole person in a vector app and save it as my_photo.svg (in Play, add it the same way). The model does best when the person faces the camera and both legs can be seen; from the side, or with crossed legs, it can mix the legs up.
- Tick All 33 points and look at the hands and feet. Then give them a colour of their own: draw MORE_BONES with another figure.stroke().
- Change "lime" and the line's thickness to give the figure a new look.
- Change SURE to 0.9 and more bones go faint; change it to 0 and every bone is bright.
- Give the right half a colour of its own: change f.fill(30) before the rect.

</details>

Source: [`examples/gallery/models/01_stick_figure.py`](../../examples/gallery/models/01_stick_figure.py)

### Follow your finger

![Follow your finger](images/models-02_follow_your_finger.png)

Hold up a hand to your camera. A golden trail follows the tip of your index finger, and it fades as the finger moves on. With no camera, it uses a photo, so it still works. It needs the models library, which is a separate install: funground-ml. *(Uses real time, so the picture varies from run to run.)*

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- ml.hand(cam) looks for a hand in the camera's latest frame. It gives a hand with 21 named points, or None.
- hand.index_finger_tip is a Vector. The sketch keeps the last TRAIL of them in a list, newest last.
- Each line of the trail is more solid than the one before it, so the oldest part fades away.
- When the hand goes away, the trail shrinks one point at a time until it is gone.
- The camera is mirrored by default, so the trail moves the way your finger seems to move on the screen.

**Make it yours**

- Change TRAIL to 15 for a short tail, or to 120 for a long ribbon.
- Follow another point, such as hand.thumb_tip or hand.wrist.
- Draw a trail for the thumb as well, in another colour.
- Use f.stroke_width() to make the line thicker near the fingertip.

</details>

Source: [`examples/gallery/models/02_follow_your_finger.py`](../../examples/gallery/models/02_follow_your_finger.py)

### In front of the sea

![In front of the sea](images/models-03_in_front_of_the_sea.png)

A person is cut out of a photograph and put in front of a sunset sea that the sketch draws itself. The computer finds the person, and everything else in the photograph becomes see-through. It uses your own photo when you give it one, and a woman on a catwalk until then. It needs the models library, which is a separate install: funground-ml.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- The sketch tries my_photo.jpg, my_photo.png, my_photo.jpeg and my_photo.svg in turn. When there is none, it opens the catwalk photograph instead. An SVG is read with f.load_svg(), so only its shapes count: a photo saved inside an SVG is left out.
- The canvas is always HEIGHT tall. A photo of another size is drawn scaled, f.image(cutout, 0, 0, WIDTH, HEIGHT), so a big phone photo fits too.
- ml.person(photo) gives a new picture the size of the photo. Only the person is left in it. The rest is see-through. The edge is soft: a pixel on the edge is a little see-through, so the cut-out blends into what is behind it.
- The sky is a stack of thin bands. Each band is a step of f.lerp_color() between two colours. The sea is built the same way, with wavy lines drawn on it by f.begin_shape(), f.vertex() and a sine wave.
- draw() asks for the cut-out until it has one, then keeps it (in Play the answer comes a few frames later, while the model starts). The background is drawn first, and the person last, so they stand in front.
- With a camera, ml.person(cam) works the same way. Use f.image(ml.person(cam), 0, 0) to put yourself in front of the sea.

**Make it yours**

- Use your own photo. In Play: open My files, press Add file and choose a photo of one whole person, then press Rename beside it and call it my_photo (the ending stays). On your computer: put the photo beside this sketch and call it my_photo.jpg or my_photo.png. Run the sketch again.
- Change the four colours at the top for a morning, or a night.
- Move HORIZON to put the sea higher or lower behind the person.
- Add stars to the sky with f.circle() and f.random_seed().
- Draw the person twice: first with f.opacity(80) and a shift in x, then normally, for a shadow.

</details>

Source: [`examples/gallery/models/03_in_front_of_the_sea.py`](../../examples/gallery/models/03_in_front_of_the_sea.py)

### Say a colour

![Say a colour](images/models-04_say_a_colour.png)

Say the name of a colour into your microphone. The big circle takes that colour, and the words you said are written under it. Each time you say something new, the computer writes it a moment after you stop. It needs the models library, which is a separate install: funground-ml.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- ml.words(mic) listens to the microphone beside the sketch, so draw() never waits. It gives the words last heard, or None.
- words.text is what was said, with capitals and full stops. words.is_new is True in the one frame when new words arrive.
- The sketch lowercases the words and looks at each one. If a word is in COLOUR_NAMES, the circle is filled with it.
- textwrap.fill() cuts a long sentence into short lines so that it stays on the screen.
- The first run downloads the words model (42 MB, once) into a models folder beside the sketch. It understands English.

**Make it yours**

- Add more names to COLOUR_NAMES, such as "coral", "navy" or "silver".
- Draw a square when you say "square", and a circle when you say "circle".
- Change SIZE to make the words bigger, or draw them with f.text_font().
- Try ml.words(mic.capture(3)) to listen to the last three seconds in one go.

</details>

Source: [`examples/gallery/models/04_say_a_colour.py`](../../examples/gallery/models/04_say_a_colour.py)

### Name that sound

![Name that sound](images/models-05_name_that_sound.png)

Make a noise near your microphone: clap, whistle, hum, tap a glass, play some music, bark like a dog. The computer says what it thinks it heard. The big word is its best guess. The bars below are its next guesses, and the longer the bar, the surer it is. When the room goes quiet, the words go away. It needs the models library, which is a separate install: funground-ml.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- ml.sound(mic) listens to the last second of the microphone, and works out a new answer about twice a second. It does this beside the sketch, so draw() never waits. It gives None when there is nothing to name.
- heard.name is the best guess and heard.score says how sure the model is, from 0 to 1. heard.next is a list of up to four more guesses, and each has its own name and score.
- heard.is_new is True in the one frame when a new answer arrives. Here it makes the small dot flash.
- The model often gives a broad name, such as "Music" or "Speech", and it can be wrong. That is why the other guesses are shown.
- While nothing is named, a circle that follows mic.level() shows that the microphone is working.
- The first run downloads the sound model (16 MB, once) into a models folder beside the sketch.

**Make it yours**

- Change BAR_WIDTH to make the bars longer or shorter.
- Draw a picture for some names, such as a circle for "Clapping", and let it grow with heard.score.
- Keep a list of the names you have heard, and add to it when heard.is_new is True.
- Try ml.sound(mic.capture(3)) to name the last three seconds as one sound.

</details>

Source: [`examples/gallery/models/05_name_that_sound.py`](../../examples/gallery/models/05_name_that_sound.py)

### Teach by example

![Teach by example](images/models-06_teach_by_example.png)

Teach the computer three things with your camera, then let it guess. Hold up a thumb inside the gold box and hold down the 1 key: each moment you hold the key, what is in the box is kept as one example of "thumbs up". Do the same with 2 for "thumbs down" and 0 for "nothing" (the box with no hand in it). Then put a hand in the box and watch the guess on the right. With no camera it shows two photos in turn (the cricketer's photo is by Sampath s at the English Wikipedia, from Wikimedia Commons, CC BY-SA 3.0; see data/SOURCES.md), and the keys teach the photo on the screen. It needs the models library, which is a separate install: funground-ml.

*Photo: Sampath s at the English Wikipedia, Wikimedia Commons ([File:Kumar Sangakkara.jpg](https://commons.wikimedia.org/wiki/File:Kumar_Sangakkara.jpg)), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). This picture is CC BY-SA 3.0 too.*

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- The model looks at the whole picture it is given. A whole camera picture is mostly you and the room, so the sketch cuts out a box from the middle (focus, a picture drawn again every frame) and teaches and guesses only that. Then the thing you hold up fills most of what the model sees, and the room behind matters less.
- ml.teach(name, focus) keeps what is in the box as one example of name, and gives back how many examples that name has now. Holding a key teaches as fast as the computer can, one picture at a time, so draw() never waits.
- ml.guess(focus, k=3) names the taught thing the box is most like. guess.name is the best guess, guess.score says how sure it is (0.5 is a guess between two, 0.95 is fairly sure), and guess.next holds the next two names.
- The computer always picks the nearest thing it was taught. That is why "nothing" is taught too: without it, an empty box would still be called "thumbs up" or "thumbs down".
- Teach at least 5 pictures of each name, and move a little while you teach: nearer, further, to the side. Different pictures teach it more than the same picture many times.
- What you taught lasts while the sketch runs. The first teach downloads the picture model (10 MB, once) into a models folder beside the sketch, and the pictures never leave your computer.

**Make it yours**

- Change the names in KEYS, or add a fourth key and name.
- Make BOX bigger or smaller, or move the box to where your hand is (ml.hand(cam) can tell you).
- Teach things on your desk instead of hands: a cup, a pen, a book.
- Do something when the guess changes, such as playing a sound or changing the background colour.
- Try ml.teach(name, focus, model="dinov2") on the first teach: a bigger, slower model that sometimes tells look-alike things apart better.

</details>

Source: [`examples/gallery/models/06_teach_by_example.py`](../../examples/gallery/models/06_teach_by_example.py)

### Go live

![Go live](images/models-07_go_live.png)

A green stick figure that follows you. The computer looks at the camera, finds your body, and the sketch joins the points it found. Raise your left hand and the gold dot rises. With no camera, it uses a photo, so it still works. It needs the models library, which is a separate install: funground-ml.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- Every pose sketch has the same three steps: get a picture, ask for the body in it, and draw with the 33 points you get back. Only the third step changes from one project to the next.
- The first line of draw() chooses the picture for this frame: the camera if it has a frame ready, the photo if not. cam.is_ready() is false for the first moments, before the first frame arrives.
- ml.pose(source) gives a body, or None when it sees no one. Always check for None before you use the body. Here the sketch writes a hint and leaves draw() early with return.
- BONES is a list of pairs of point names. The loop looks up both points of each pair and draws a line between them. Twelve pairs make the figure. A bone is faint when the model is not sure of one of its ends: body.scores says how sure it is of each point, from 0 to 1. Tick All 33 points and MORE_BONES joins in (the face, the hands and the feet), with a dot on every point.
- The gold and blue dots mark your left and right wrists. The camera is mirrored, but left is your own left: raise your left hand and the gold dot rises. Tick Fingers and a second model, ml.hand(), finds one hand and its 21 points. The sketch draws its fingers and gives its wrist, which is more exact, to the side whose wrist is nearer. Two models do twice the work, so the figure moves less smoothly.
- f.run(fps=24) asks for 24 frames a second. Finding a body is real work for the computer, and 24 is smooth enough.

**Make it yours**

- Hide the camera picture by deleting the f.image(source, 0, 0) line. Only the figure remains.
- Tick All 33 points and wave. The fingers and toes wobble more than the elbows: they are small, and the model is less sure of them.
- Tick Fingers and count on your hand: hand.index_finger_tip and hand.thumb_tip are two of its points. Show how sure the model is: f.text(round(body.score, 2), 20, 340).
- Walk half out of the picture and watch what the model does with the points it cannot see. It guesses them, and their bones go faint.
- Leave the guesses out: change the faint stroke to f.no_stroke().

</details>

Source: [`examples/gallery/models/07_go_live.py`](../../examples/gallery/models/07_go_live.py)

### Show the numbers

![Show the numbers](images/models-08_show_the_numbers.png)

The angle at each elbow and knee, written beside the joint. It also counts squats and draws the knee angle as a graph over time. The picture becomes a measuring tool. This is a teaching tool, not accurate enough for medical or sports decisions. With no camera, it uses a photo, so it still works. It needs the models library, which is a separate install: funground-ml.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- MEASURED lists four joints. Each entry names three points: the joint in the middle and its two neighbours. For the left elbow these are the shoulder, the elbow and the wrist.
- angle_at(a, b, c) makes the arrow from b to a and the arrow from b to c, then asks for the turn between them. A straight arm gives 180 degrees, a fully bent arm a small number. abs removes the sign.
- knee is the average of the two knee angles. Standing straight gives about 175 and a deep squat gives less than 100. A squat is counted when knee first drops below 100 and then rises above 160. The variable is_down remembers the drop. With one threshold, a small wobble around it would be counted many times.
- history keeps the last 200 knee angles, and del history[:-200] throws away everything older. f.map_range turns an angle between 40 and 180 into a height between 470 and 400, and each frame moves 3 pixels to the right.
- The camera sees a flat picture, so these are angles as they look on the screen. For a true knee angle, stand side-on to the camera, so the leg bends in the plane of the picture. Compare a slow squat with a fast one: the slow one makes a wide dip.

**Make it yours**

- Change 100 to 120 to count shallower squats.
- Measure the shoulder: add ("left_hip", "left_shoulder", "left_elbow") to MEASURED.
- Save the graph as numbers. Add print(round(knee)) and copy the output into a spreadsheet.
- Ask two friends to squat at different speeds and compare their graphs.

</details>

Source: [`examples/gallery/models/08_show_the_numbers.py`](../../examples/gallery/models/08_show_the_numbers.py)

### Change the costume

![Change the costume](images/models-09_change_the_costume.png)

The same body points, drawn three ways: as a Warli figure, as a robot, and as brush strokes. Press a button to change the costume. The points say where the body is. They say nothing about what it looks like. With no camera, it uses a photo, so it still works. It needs the models library, which is a separate install: funground-ml.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- Warli is a painting tradition of the Warli people of Maharashtra, made in white on an earth-coloured wall. Its people are two triangles joined at the waist, a circle for the head and thin lines for limbs. It is worth showing learners real Warli paintings next to this sketch.
- middle(a, b) gives the point halfway between two points: add them and halve the result. The waist is halfway between the middle of the shoulders and the middle of the hips, and both triangles meet there. wide_left and wide_right push the hips out to 1.8 times their distance from the centre, because a Warli skirt is wide.
- block(a, b, thickness) draws a bar from one point to another. It moves the drawing origin to a, turns the page to face b, and draws a plain rectangle along the x axis. The with f.saved_state(): line undoes the move and the turn afterwards. Move, turn, draw is a very useful pattern.
- stroke_through(points, width) draws one smooth brush stroke with f.curve_vertex. The first and last points are given twice, because the curve needs a neighbour on each side of every point it passes through. The red square is a seal, as on an ink painting.
- Each button is made once in setup(). In draw(), button.clicked() is True once for each click, and the sketch remembers which costume you chose.

**Make it yours**

- Draw the camera picture nowhere at all, as here, and ask a friend to guess the pose from the costume alone.
- Give the Warli figure a hair bun: a small circle beside the head.
- Invent a fourth costume: write a function, make a fourth button in setup(), and add one more elif in draw().
- Draw two costumes side by side with f.translate to compare them.

</details>

Source: [`examples/gallery/models/09_change_the_costume.py`](../../examples/gallery/models/09_change_the_costume.py)

### Leave trails

![Leave trails](images/models-10_leave_trails.png)

The last 20 poses stay on screen, the older ones fainter, like one photographic plate with many moments on it. In the 1880s Eadweard Muybridge and Étienne-Jules Marey photographed people and animals many times a second to see how they move. Marey put all the moments on one plate, so a walking man became a row of overlapping figures. This sketch does the same with stick figures. With no camera, it uses a photo, so it still works. It needs the models library, which is a separate install: funground-ml.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- trail is a list of poses. Each entry is body.points, the dictionary of all 33 points at one moment.
- f.frame_count % EVERY == 0 is true on every third frame. Keeping every frame would pack the figures too close together to read. At 24 frames a second, 20 kept poses cover two and a half seconds. del trail[:-KEEP] removes everything except the last 20.
- The fourth number in f.stroke(255, 255, 255, ...) is how solid the line is, from 0 to 255. Older poses have a smaller i, so they are fainter. The newest pose is drawn in gold and thicker.
- The camera picture is not drawn at all. The black background is what makes the white figures look like an old photographic plate.
- The Save button writes the picture with f.save("trails.pdf"). A PDF holds lines, not pixels, so the poster stays sharp at any print size. For a good poster, choose one clear movement, such as a jump or one step of a dance, and cross the camera's view from one side to the other. Press Clear, perform, and press Save at the end.

**Make it yours**

- Change EVERY to 6 for figures that are further apart, or KEEP to 40 for a longer memory.
- Colour the figures by age with f.hsb: f.stroke(f.hsb(i * 12, 80, 100)).
- Draw only one point's path, such as the right wrist, as a single curved line. This is how sports coaches study a throw.
- Use a white background and black figures for a poster that uses less ink.

</details>

Source: [`examples/gallery/models/10_leave_trails.py`](../../examples/gallery/models/10_leave_trails.py)

### Body as instrument

![Body as instrument](images/models-11_body_as_instrument.png)

Your right hand plays the notes of a raga: low at the hip, high above the head. Lift your right foot and put it down, and a drum sounds. A quiet drone hums underneath. With no camera, it uses a photo, so it still works, but you will need the camera to hear it change. It needs the models library, which is a separate install: funground-ml.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- sangeet.raga("Bhupali") gives a record of the raga. Its aroha, the rising line, is the text "S R G P D S'", and split() cuts it into six swaras. sound.note_to_frequency(swara, sa=SA) turns each swara into a pitch, counted from D4 as Sa. sound.pluck makes a plucked-string sound. All six are made once, before the sketch starts, so playing them later costs no time.
- low is the height of your hip and high is a little above your head. Both are measured from your body on every frame, so the instrument still works if you step nearer or further away.
- f.map_range turns the height of your right wrist into a number from 0 to just under 6. int cuts that to a whole step from 0 to 5, and clamp=True keeps it inside that range when your hand goes below the hip or above the top.
- A note is played only when step differs from last_step. Without that check, the same note would restart 24 times a second.
- A stamp is a foot that was up and is now down. foot_is_up is true when the right ankle is higher than the left by more than a fifth of your torso length. The drum plays in the one frame where foot_was_up is true and foot_is_up is false. Using the torso as the unit, not a fixed number of pixels, keeps this working at any distance.
- sound.drone("D3", 8, volume=0.2).loop() starts a quiet drone that repeats for as long as the sketch runs.

**Make it yours**

- Change the raga. sangeet.ragas() lists them all, among them Yaman, Durga and Bhairav. Listen to how the mood changes with the same movement.
- Come down by a different path: use raga.avaroha when the hand is falling.
- Give the left hand its own job, such as the volume: notes[step].set_volume(...).
- Replace the drum with a whole theka: sangeet.tala("Keherwa", tempo=100).loop().
- Two players: each one's hand plays a different octave. Change SA to "D3" for the second set of notes.

</details>

Source: [`examples/gallery/models/11_body_as_instrument.py`](../../examples/gallery/models/11_body_as_instrument.py)

### Teach with numbers

![Teach with numbers](images/models-12_teach_with_numbers.png)

Teach the computer two gestures, "hands up" and "namaste", and then let it name the one you make. A pose becomes seven numbers, and the sketch compares them with the poses it was taught. You write the teaching and the guessing yourself, so you see how it works inside. With no camera, it uses a photo, so it still works. It needs the models library, which is a separate install: funground-ml.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- describe(body) turns a pose into seven numbers: four joint angles (both elbows and both shoulders), how far each wrist is above its shoulder, and the distance between the wrists.
- Every number is a ratio. Angles are divided by 180, heights by the torso length, and the wrist distance by the shoulder width. So the numbers stay the same when you step closer, further or sideways. Pixel positions would not.
- teach(name, numbers) only remembers. It adds the seven numbers to the list for that name. There is no training step.
- guess(numbers) finds the nearest memory. math.dist measures how far apart two lists of numbers are, and the name with the closest example wins. The score compares the best with the runner-up: 0.5 is a coin toss and 1 is an exact match. This is called nearest neighbour.
- You cannot press a button and pose at the same time. So a button starts a countdown of 3 seconds, counted in frames, and then the sketch teaches that name on every 4th frame for one second: 6 examples. Teach "hands up", then "namaste", then "nothing".
- "Nothing" must be taught too. The sketch always names the nearest thing it knows, so an untaught pose gets a name with a low score. A low score means "I am guessing". Act on a gesture only when the score is high.

**Make it yours**

- Act on a gesture only when you are sure: if name == "namaste" and score > 0.7:.
- Teach each name from two different distances, and watch the score stay high. Ratios make this work.
- Add a fourth name, such as "arms wide", with its own button.
- Add an eighth number to describe(), such as the angle at one knee, and see if the guesses improve.

</details>

Source: [`examples/gallery/models/12_teach_with_numbers.py`](../../examples/gallery/models/12_teach_with_numbers.py)

### Teach with a pose card

![Teach with a pose card](images/models-13_teach_with_a_pose_card.png)

Teach the computer two gestures, "hands up" and "namaste", with the real ml.teach, and then let it name the one you make. ml.teach learns from pictures. If you give it the camera picture, it also learns your shirt and your room. So the sketch gives it a pose card instead: the stick figure alone, white on black, always the same size and in the same place. With no camera, it uses a photo, so it still works. It needs the models library, which is a separate install: funground-ml.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.create_graphics(160, 160) makes a small second picture called card. It has the same drawing commands as f.
- draw_card subtracts the hip position from every point, so the figure is always centred. It multiplies by zoom, so the torso is always the same length on the card. This does for a picture what the ratios did in Teach with numbers.
- ml.teach(name, card) keeps the card as one example of that name and returns how many examples the name has now. The first ml.teach downloads a picture model of about 10 MB, once.
- ml.guess(card, k=2) gives a guess with a name, a score, and the runner-up in guess.next. It gives None until something has been taught.
- You cannot press a button and pose at the same time. So a button starts a countdown of 3 seconds, counted in frames, and then the sketch teaches that name on every 4th frame for one second. Teach "hands up", then "namaste", then "nothing". The same picture twice adds nothing, so move a little.
- "Nothing" must be taught too: the computer always names the nearest thing it knows. Compare this with Teach with numbers, and see which tells your poses apart better.

**Make it yours**

- Make CARD bigger, such as 224, and draw the lines thicker. A bigger card shows more detail.
- Show the runner-up under the name, using guess.next[0].name and guess.next[0].score.
- Teach each name from two different distances, and see if the guess holds.
- Add a fourth name, such as "arms wide", with its own button.

</details>

Source: [`examples/gallery/models/13_teach_with_a_pose_card.py`](../../examples/gallery/models/13_teach_with_a_pose_card.py)

### Mark the joints

![Mark the joints](images/models-14_mark_the_joints.png)

Before a drawing can dance, the computer must know where its joints are. Tap the drawing once for each joint, in the order the sketch asks: the nose, then the shoulders, elbows, wrists, hips, knees and ankles. Tap a dot to pick it up and tap again to put it down somewhere better. When all thirteen are marked, press Save: the puppet sketches read the joints from the file it writes, and your drawing is ready to move. It works with a finger on a phone too.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- This sketch has a second file, puppet.py, beside it. load_drawing() opens your own drawing, my_drawing.png, when there is one, and data/hero.png until then. Its name, "hero" or "my_drawing", names the file the joints are saved in.
- NAMES is the list of the thirteen joints, in the order they are asked for. "left" is the character's own left, so a character who faces you has its left shoulder on your right. A pose model names a person's joints the same way, which is what lets the puppet copy you arm for arm.
- joints is a dictionary that starts empty. mouse_pressed() adds the next name with the place you tapped, so the next name to ask for is NAMES[len(joints)].
- A finger hides the spot it taps, so a dot is easy to put a little wrong. A tap close to a dot (nearer than REACH) picks it up instead: held remembers its name, and the next tap moves it there. Tapping is all it needs, so it works on a phone, where dragging a finger would move the page instead.
- The Undo button takes back the last dot: joints.popitem() removes the newest entry of a dictionary.
- Save writes the dictionary into hero_joints.json (or my_drawing_joints.json) with json.dump(). In Play the file shows up under the canvas: press Keep to put it in My files, where the puppet sketches find it. On your computer it goes in the folder you ran the sketch from. Save also prints the JOINTS line, which you can paste into a sketch instead.

**Make it yours**

- Mark your own character. Draw it standing with its arms a little away from its body (every piece must be clear of the others) on a plain sheet of paper and take a photo. In Play: open My files, press Add file, choose the photo, then Rename it to my_drawing. On your computer: put it beside this sketch as my_drawing.png. Mark it, Save (and Keep), then run 15_mirror_puppet.py: it opens my_drawing too.
- Mark data/friend.png: change "data/hero.png" to "data/friend.png" and check your numbers against the FRIEND line in 17_replay_on_any_drawing.py.
- Make REACH bigger if picking up a dot is hard with your finger, or smaller if the joints are close together.

</details>

Source: [`examples/gallery/models/14_mark_the_joints.py`](../../examples/gallery/models/14_mark_the_joints.py)

### Mirror puppet

![Mirror puppet](images/models-15_mirror_puppet.png)

You move, and a character drawn on paper copies you. The camera finds your body, the sketch measures the direction of ten of your bones, and the drawing's own bones are turned to point the same way. The drawing is cut into pieces like a cardboard puppet held together with paper fasteners. With no camera, it uses a photo, so it still works. It needs the models library, which is a separate install: funground-ml.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- This sketch has a second file, puppet.py, beside it. from puppet import Puppet, bone_angles, arm_lengths, ease, mirrored reads it. In Play it opens as a second tab; on a computer, keep the two files in the same folder.
- JOINTS is the line 14_mark_the_joints.py printed for the drawing: where its thirteen joints are. load_drawing() opens your own my_drawing.png instead when there is one, and load_joints() reads the joints you saved for it with Save in 14_mark_the_joints.py (my_drawing_joints.json). Without a saved file, JOINTS is used.
- picture.remove_color(picture.get(4, 4), 60, tidy=True) takes away the paper: every colour close to the corner's colour becomes see-through, and tidy keeps only the character.
- bone_angles(body.points) gives the directions of your ten bones, and arm_lengths(body.points) how long your arms are for your size, so the puppet reaches as high as you do. A camera shows you as a mirror does: your left arm is on the picture's left, where the drawing has its right arm. mirrored() swaps left and right, so the puppet moves as your reflection does. Tick Fingers and a second model, ml.hand(), finds one hand: its wrist is more exact, so it takes the place of the nearer wrist.
- ease() moves each angle half of the way towards the new one in each frame, and each length moves half of the way too. A pose model's points jump a little from frame to frame, and easing smooths the jumps away.
- hero.draw(angles, 620, 300, zoom=0.62) draws the puppet with its hips at 620, 300, at 62 % of the drawing's size.

**Make it yours**

- Draw your own character, save it as my_drawing.png (in Play: Add file in My files, then Rename), mark its joints with 14_mark_the_joints.py and press Save (in Play, then Keep). This sketch then moves your character.
- Change 0.5 in ease() to 0.2 for a slow, floaty puppet, or to 1 for no smoothing at all.
- Make the arm and leg pieces wider or narrower: they are the arm=26 and leg=28 of Puppet(...). Too narrow cuts off the outline; too wide takes a bit of the body with each arm.
- Look at the shoulders when you lift your arms. The pieces are cut with straight edges, so a joint shows a small gap or a stub. puppet.py is yours to change: try drawing a circle over each joint.

</details>

Source: [`examples/gallery/models/15_mirror_puppet.py`](../../examples/gallery/models/15_mirror_puppet.py)

### Record a dance

![Record a dance](images/models-16_record_a_dance.png)

Dance in front of the camera while the puppet copies you, and the sketch writes your dance down: the ten bone directions of every frame, as numbers. Save, and the numbers go into a file, dance.json, that the next sketch replays on any drawing. With no camera, it uses a photo, so it still works, but the dance is a very still one. It needs the models library, which is a separate install: funground-ml.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- This is the mirror puppet with a recorder. Press Record, dance, press Stop, then Save.
- While recording is True, each frame adds one dictionary to the list frames: the ten angles, rounded to whole degrees, and the four arm lengths. Twenty-four frames make one second of dance.
- json is the Python library for writing lists and dictionaries as text. json.dump() writes the frames and the frame rate into dance.json. Open the file and look: it is only numbers, so it is small, and any drawing can dance it.
- Recording keeps the eased angles, mirrored as the puppet showed them, so the replay looks like what you saw.
- In Play, "Saved dance.json" shows up under the canvas: press Keep to put it in My files, where 17 and 18 find it. On a computer, it is written in the folder the sketch runs in.

**Make it yours**

- Record a short dance: two or three seconds of one clear move, done twice, replays best.
- Add a count-in: wait three seconds after Record before the first frame is kept.
- Record at 12 frames a second (fps=12 in f.run, and in the file) and see whether the replay still looks smooth.

</details>

Source: [`examples/gallery/models/16_record_a_dance.py`](../../examples/gallery/models/16_record_a_dance.py)

### Replay on any drawing

![Replay on any drawing](images/models-17_replay_on_any_drawing.png)

The dance you recorded is only numbers: ten directions for each frame. So any drawing with marked joints can dance it. Here two characters who look nothing alike dance the same dance side by side. It does not need a camera or the models library. Until you have recorded a dance of your own, they dance one made up from sine waves.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- json.load() reads dance.json back into a dictionary: the frame rate and the list of frames. If there is no dance.json yet, open() fails with FileNotFoundError, and made_up_dance() from puppet.py makes one instead.
- f.frame_count counts the frames drawn so far. f.frame_count % len(frames) counts 0, 1, 2 ... up to the last frame, then starts at 0 again, so the dance loops.
- Each puppet has its own JOINTS, measured on its own drawing, and its own piece sizes. The angles and lengths are the same for both, so they move together. frame.get("lengths") is None for the made-up dance: each keeps its own.
- The friend is thin, so its arm and leg pieces are narrow (arm=12, leg=11). Its body piece grows more (grow=1.75) because its tunic is wider than the line between its shoulders and hips.

**Make it yours**

- Record a dance with 16_record_a_dance.py, then run this again.
- Draw a third character, mark it with 14_mark_the_joints.py, and add it to the line-up.
- Play the friend's dance a quarter of a second behind the hero's: use frames[(f.frame_count - 6) % len(frames)].
- Mirror the friend: give it 180 - angle for every bone, and swap left and right.

</details>

Source: [`examples/gallery/models/17_replay_on_any_drawing.py`](../../examples/gallery/models/17_replay_on_any_drawing.py)

### Print a flip book

![Print a flip book](images/models-18_print_a_flipbook.png)

Your dance on paper: eight frames of it on one A4 page, saved as flipbook.pdf. Print it, cut out the eight cards along the lines, stack them in order with card 1 on top, staple the left edge, and flick through them with your thumb. It does not need a camera or the models library. Until you have recorded a dance of your own, it prints one made up from sine waves.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- This is a script, not an animation: it draws one page from top to bottom, saves it and shows it.
- f.size("A4", margin=f.mm(12)) makes the page an A4 sheet with a 12 mm margin. f.grid(2, 4, gutter=f.mm(6)) cuts the inside of the margins into eight cards with 6 mm between them. The grid goes row by row, left to right.
- The eight frames are spread evenly through the dance: card n shows frame n * len(frames) // 8.
- hero.draw(..., zoom=0.28) draws the puppet small enough for a card. The hips are put the same distance from the top of every card, so the puppet does not jump about when you flick.
- f.save("flipbook.pdf") writes the page. A PDF keeps the shapes sharp at any printer's size. The drawing is stored in the file once, however many pieces of it the page shows, so the file stays small.

**Make it yours**

- Use the friend instead: copy its FRIEND line and its Puppet(...) from 17_replay_on_any_drawing.py.
- Make a thicker flip book: f.grid(3, 6, ...) gives 18 smaller cards, and a smoother flick.
- Write the card's number on the right edge instead, if you staple on the right.
- Print a second page with the next eight frames: draw it after f.new_page().

</details>

Source: [`examples/gallery/models/18_print_a_flipbook.py`](../../examples/gallery/models/18_print_a_flipbook.py)

### Guess my doodle

![Guess my doodle](images/models-19_guess_my_doodle.png)

Draw with the mouse on the white pad, and a model names your drawing while you draw: its three best guesses, with how sure it is of each. It knows 15 things, listed at the side. It starts with a clock already drawn; press C, or the Clear button, to draw your own. It needs the models library, which is a separate install: funground-ml.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- The pad is a picture of its own (f.create_graphics). Each time the mouse is dragged, a short line is drawn on it from where the mouse was to where it is.
- ml.doodle(pad, k=3) looks at the picture and gives a Guess: guess.name is the likeliest thing, guess.score how likely (0 to 1), and guess.next the next two.
- The model learnt from 52,500 drawings that people made in Google's game Quick, Draw!. It has seen nobody's drawings but those, and it knows only its 15 things: draw anything else and it gives the nearest of them.
- Before it looks, the drawing is fitted to a tiny picture, 28 pixels wide and 28 tall. So where you draw on the pad, and how big, does not matter.
- SURE is how big the best score must be before the sketch says "It is a ...". Under it, it says "Maybe a ...".
- In Play the guess comes a moment after you draw, and the first time it asks to download the model (2 MB). On a computer it downloads the model once into a models folder beside the sketch. The drawing never leaves your computer.

**Make it yours**

- Change SURE from 0.6 to 0.9. The sketch says "Maybe" more often. Is it wrong less often when it does not?
- Draw a thing that is not on the list. What does it call it, and how sure is it?
- Change PEN to 20. Does the model still know your drawing?
- Turn it into a game: show one of THINGS at random, and give a point when the first guess is that thing.

</details>

Source: [`examples/gallery/models/19_guess_my_doodle.py`](../../examples/gallery/models/19_guess_my_doodle.py)

### Doodle cards

![Doodle cards](images/models-20_doodle_cards.png)

A card game against a model, with three levels. The machine deals a card such as "Draw a ladder. 20 seconds." Draw it on the white pad with the mouse. The model says what it sees as you draw, but it judges your drawing only at the end: when the time runs out, or when you press Done (or Enter) because you have finished. A round is five cards. Win 3 of the 5 and the next level opens. The side shows what the model sees: your drawing made 28 x 28, and how sure it is of each thing. Level 1 names one thing. Level 2 adds how many, how big and what colour. Level 3 draws a thing from shapes, and your rules say what the shapes make. Press C, or the Clear button, to wipe the pad. Z, or Undo, takes back your last stroke, and Y, or Redo, brings it back. It needs the models library, which is a separate install: funground-ml.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- The game starts at level 1, the only one open. At the end of a round, 3 points or more open the next level, and Space plays it. Fewer points: Space plays the same level again. Keys 1, 2 and 3 start a round of any level that is open. LEVELS lists the three levels: each has its name, its seconds, and small functions that deal the cards, look at your drawing, decide if the card is won, and show what a missed card could have looked like. Gallery 21, Three small apples, and gallery 22, Shapes and rules, are these levels as games on their own.
- Level 1, Fifteen things: the pad is a picture of its own (f.create_graphics). ml.doodle(pad, 15) looks at it and gives a Guess: guess.name is the thing it thinks you drew, from the 15 in THINGS, and guess.next holds the other 14, so the card's thing always has a score for the bars. guess.drawing is what the model looked at: your drawing made 28 x 28, shown with f.image(guess.drawing, x, y, w, h). With nothing drawn yet, or while the answer is still on its way, there is no Guess: it is None. You win the card when, at the end, the first guess is the card's thing.
- Level 2, How many, how big, what colour: only the noun is the network. Plain Python puts your strokes together into drawings (group_strokes), counts them, and measures each one: size_of says small or big, color_of says which colour has the most ink. Each drawing is painted again in black on a picture of its own, and ml.doodle names it. Pen colour buttons appear on this level only.
- Level 3, Shapes and rules: each stroke is one shape, so draw each shape in one go. ml.doodle_shape names each one: circle, square, triangle, line, star, diamond, zigzag, squiggle or rectangle. It knows nothing about houses. Your rules, plain Python functions in RULES, say what the shapes make together: a triangle above a square is a house. A rule's docstring says it in words, and EXAMPLES_OF_RULES holds a picture of it.
- state says what the game is doing: "play" (a card is on: you draw), "look" (the card has stopped: the time ran out or you pressed Done, and the model takes a last look, SETTLE long, so its answer is about your last stroke), "got" (you won it: "Got it!"), "time" (you missed it: "Time!", or "Not quite!" after Done, with a drawing from doodle_examples.py, or the rule, to show how it could look, until Space) or "over" (the round has ended). The clock, f.millis(), starts with your first stroke, so time spent reading the card, or waiting for the model to download, does not count. strokes is every stroke on the pad. A stroke, or Clear, puts the strokes so far on the list past, and Undo and Redo move the strokes between past and future. The pad is painted again from them, so even Clear can be undone.
- The models learnt from drawings that people made in Google's game Quick, Draw!. In Play the answer comes a moment after you draw, and the first time it asks to download the model (2 MB; 1.5 MB for the shapes). The drawing never leaves your computer. A series on the website, Doodle cards: how a machine names your drawing, under How machines learn, explains how it works.

**Make it yours**

- Change the seconds of level 1 in LEVELS from 20 to 10. Is the game fair? Which things are hard to draw fast?
- Change NEEDED from 3 to 5. Now a level opens only when you win every card.
- Add a rule of your own for level 3: an ice cream is a circle above a triangle. Write the function and its docstring, give it a picture in EXAMPLES_OF_RULES, then put it in RULES.
- Change GAP from 28 to 5. Do two apples drawn close together count as two now in level 2? What goes wrong with a big GAP?
- Draw your own example for a thing in doodle_examples.py. Does the model still name it? Run a card of that thing, and miss it.

</details>

Source: [`examples/gallery/models/20_doodle_cards.py`](../../examples/gallery/models/20_doodle_cards.py)

### Three small apples

![Three small apples](images/models-21_three_small_apples.png)

A card game with harder cards. The machine deals a card such as "Draw three small red apples. 30 seconds." Draw it on the white pad with the mouse, and pick the pen colour with the buttons. You win the card when everything on it is true: how many drawings, how big they are, what colour they are, and what they are. A round is five cards. Press C, or the Clear button, to wipe the pad. Z, or Undo, takes back your last stroke, and Y, or Redo, brings it back. It needs the models library, which is a separate install: funground-ml.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- Only one part is the neural network: the noun. ml.doodle(picture) looks at ONE drawing and says which of its 15 things it is. It knows nothing about numbers, sizes or colours. Everything else is plain Python, with no model.
- The pen path is kept as a list of strokes. Each stroke is a dictionary: its colour, and a list of points. A stroke, or Clear, puts the strokes so far on the list past, and Undo and Redo move the strokes between past and future. The pad is painted again from them, so even Clear can be undone.
- HOW MANY: group_strokes() puts strokes together when their boxes touch, after the boxes are made a little bigger (GAP). Each group is one drawing, so the number of groups is how many things you drew. Three apples with gaps between them are three groups. Two apples touching are one group.
- HOW BIG and WHAT COLOUR: size_of() compares the group's longer side with the pad: under a quarter is "small", over a half is "big", and in between has no size word, so a card with no size word takes any size. color_of() adds up the length of ink of each colour in the group, and the colour with the most ink wins.
- The model only learnt black drawings, so each group is painted again, in black, on a picture of its own (f.create_graphics), and ml.doodle looks at that picture. A few pictures are made once and used again. This happens when you lift the pen, and again after Clear, Undo or Redo.
- In Play each answer comes a moment after you draw, and the first time it asks to download the model (2 MB). The drawing never leaves your computer.

**Make it yours**

- Change GAP from 28 to 5. Do two apples drawn close together count as two now? What goes wrong with a big GAP?
- Change SECONDS from 30 to 15. Which cards are too hard?
- Add a pen colour: a name and an RGB number in PENS, and a place for it in the buttons.
- Add a new size word: "tiny" for a group under a tenth of the pad.
- Add a card rule of your own, such as "all the drawings must be in a row".

</details>

Source: [`examples/gallery/models/21_three_small_apples.py`](../../examples/gallery/models/21_three_small_apples.py)

### Shapes and rules

![Shapes and rules](images/models-22_shapes_and_rules.png)

Draw a thing made of simple shapes: a house is a triangle on top of a square. A network names each shape, and your rules, in plain Python, say what the shapes make together. As a card game, the machine deals a card such as "Draw a house. 30 seconds." and you win it when the house rule holds. In free drawing there is no card and no clock: draw anything, and read which rule fits. Press F, or the button, to change between them. Press C, or the Clear button, to wipe the pad. Z, or Undo, takes back your last stroke, and Y, or Redo, brings it back. It needs the models library, which is a separate install: funground-ml.

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- Only one part is the network: naming each shape. ml.doodle_shape(picture) looks at ONE shape and says which of 9 simple shapes it is: circle, square, triangle, line, star, diamond, zigzag, squiggle or rectangle. It knows nothing about houses or cars.
- Everything else is plain Python: where the shapes are, and which rule holds. The rules are near the top: each is a small function that looks at the parts and says True or False. RULES lists them, in order, and the first one that holds names the whole thing.
- A part is one stroke: draw each shape in one go, without lifting the pen. So a square drawn side after side is four parts, and no rule will fit it. A stroke, or Clear, puts the strokes so far on the list past, and Undo and Redo move the strokes between past and future. The pad and the parts are made again from them, so even Clear can be undone.
- Each part is drawn again on a picture of its own (f.create_graphics), and ml.doodle_shape looks at that picture. Its word is written on the pad beside the part, so you can see what the network said before any rule runs. One more line of plain Python: a "square" much longer than it is tall is called a rectangle.
- Naming the simple shapes first, and then writing rules for what they make together, is an old idea from sketch recognition: Tracy Hammond and Randall Davis's LADDER (2003) built an arrow out of three lines, and Kevin Ellis and others (2018) had a network find the shapes in a hand drawing before a program found how they fit. Here it is small enough for you to write the rules yourself.
- In Play each answer comes a moment after you draw, and the first time it asks to download the shape model (1.5 MB). The drawing never leaves your computer.

**Make it yours**

- Add a rule of your own: an ice cream is a circle above a triangle. Write the function, then put it in RULES.
- Add a flag: a rectangle beside a line.
- Change the house rule so it needs the triangle BELOW the square. Does a house still win?
- Draw a thing no rule fits, and read what the parts were called.
- Draw a square side after side, in four strokes. What does each stroke get called?

</details>

Source: [`examples/gallery/models/22_shapes_and_rules.py`](../../examples/gallery/models/22_shapes_and_rules.py)

## Sound

### Sound: play a tune and watch it

![Sound: play a tune and watch it](images/sound-01_visualiser.png)

A tune plays over and over, and you see it. Each bar is one range of pitch, low notes on the left and high notes on the right. The wide bar below shows how loud it is. With no sound device, the sketch still runs, in silence. *(Uses real time, so the picture varies from run to run.)*

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- sound.load("data/tune.wav") reads a sound file. The path is found next to this file.
- In setup(), tune.set_volume() sets how loud it is, and tune.loop() plays it again and again.
- tune.spectrum(BANDS) gives a list of 24 numbers from 0 to 1, one for each range of pitch. The for loop draws one bar for each number. A stronger range gives a taller bar.
- f.lerp_color() mixes deepskyblue into hotpink, a little more for each bar along the row.
- tune.level() gives one number from 0 to 1 for how loud the sound is now. It sets the width of the white bar. The min(1, ...) stops the bar from growing past its box.

**Make it yours**

- Change BANDS to 48 for thinner bars, or to 8 for fat ones. The bar width follows.
- Change the two colours in f.lerp_color(), or the background colour.
- Change the 1.5 in tune.level() * 1.5 to make the white bar more or less sensitive.
- Draw circles instead of bars: use f.circle(20 + i * bar_width + bar_width / 2, 200, 120 * strength).
- Play another sound. Put your own .wav file next to this one and change the name in sound.load().

</details>

Source: [`examples/gallery/sound/01_visualiser.py`](../../examples/gallery/sound/01_visualiser.py)

### Making sound: write a tune, then watch it play

![Making sound: write a tune, then watch it play](images/sound-02_write_a_tune.png)

A tune is written as a short list in the code. The same list makes the sound and draws the bars. The top shows the wave itself. A soft chord plays underneath. The text at the bottom names the note that is sounding. With no sound device, the sketch still runs, in silence. *(Uses real time, so the picture varies from run to run.)*

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- TUNE is a list of (note, beats) pairs. The code joins it into text such as "E4:1 G4:1 A4:2". A note is a name like "E4", a dash is a rest, and :2 means two beats.
- sound.melody(text, tempo=TEMPO) turns that text into a sound. reverb(0.2) puts it in a small room.
- tune.samples() gives the wave as a list of numbers. The loop in draw() draws the few that are around the place where tune.current_time() says the sound is now.
- sound.mix() adds three quiet, long notes into one chord. sound.note() and sound.tone() make them. Each is quiet, so the sum stays below the loudest a sound can be.
- The bars use the same TUNE list. A note is gold while tune.current_time() is inside it.
- tune.pitch() gives the pitch that is sounding, and sound.frequency_to_note() turns it into a name.

**Make it yours**

- Change TEMPO to play the tune slower or faster.
- Change the notes in TUNE, or add ("C5", 2) at the end. The sound and the bars both follow.
- Change the chord. Try "F3" and "A3" in place of "E3" and "G3" in sound.mix().
- Change 0.2 in .reverb(0.2) to 0.6 for a bigger room.
- Use a sharper voice: sound.melody(text, tempo=TEMPO, wave="square").

</details>

Source: [`examples/gallery/sound/02_write_a_tune.py`](../../examples/gallery/sound/02_write_a_tune.py)

### Making sound: a sargam phrase over a drone

![Making sound: a sargam phrase over a drone](images/sound-03_sargam_over_a_drone.png)

A short phrase in sargam (note names used in Indian music) plays over a drone. A ladder has one row for each swara, with Sa at the bottom. The row for the swara you hear lights up, and a pink line follows the voice up and down. *(Uses real time, so the picture varies from run to run.)*

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- Sa is the home note, the one the music is built on. Here it is D4. A swara is a note named from Sa: S r R g G m M P d D n N. A small letter is komal (flat), and a capital M is tivra (sharp).
- sound.melody(PHRASE, sa=SA, tuning="just") reads swaras instead of note names. A ' after a swara is the octave above, and a comma is the octave below. "just" tuning uses pure ratios from Sa.
- A drone is a steady background that holds Sa and Pa. This one imitates a tanpura, the stringed instrument that plays it. sound.pluck() makes plucked strings, sound.sequence() joins them one after another, and reverb() gives them a room to ring in.
- The hum is made from numbers: sound.create() turns a list of three added sine waves into a sound.
- phrase.pitch() gives the pitch now. swara_height() uses a % 12 to fold it into one octave, so the voice always lands on a row of the ladder.
- The pink line takes the middle of the last five readings, so it is calm, and it breaks at rests.

**Make it yours**

- Change SA to "C4" or "A3". The whole phrase and the drone move to that key.
- Change PHRASE. S is Sa, and R, G, m, P, D, N are the other swaras. Add :2 to make one last longer.
- Change TEMPO to sing it faster or slower.
- Change tuning="just" to tuning="equal" and listen for the small differences.
- Change the first string of the drone: use "m," in place of "P," in strings. A drone for some ragas has Ma there.

</details>

Source: [`examples/gallery/sound/03_sargam_over_a_drone.py`](../../examples/gallery/sound/03_sargam_over_a_drone.py)

### Sound: a tuner that listens

![Sound: a tuner that listens](images/sound-04_tuner.png)

Sing or play one note into your microphone. The big letters show its name, like A4. The needle shows whether you are a little flat (left) or sharp (right), and it turns green when you are in tune. The bar at the bottom is how loud you are, so you can see it hears you. Nothing is recorded or played back. With no microphone, the sketch still runs and waits. *(Uses real time, so the picture varies from run to run.)*

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- sound.microphone() makes the microphone, and mic.start() begins listening. sound.microphones() lists the ones the computer has, and the first is named at the top.
- mic.pitch() gives the pitch of the one note it hears, in hertz, or None when it is quiet. mic.level() says how loud it is, from 0 to 1. Laptop microphones can be very quiet, so the bar at the bottom uses decibels (loudness()) and still moves for a soft voice.
- sound.frequency_to_note() turns the pitch into a name. cents_off() then measures how far the pitch is from that note. A cent is one hundredth of a semitone, so 50 cents is halfway to the next note.
- The needle moves a third of the way to its target each frame, which smooths the shaking.
- f.arc() draws the dial, and sin() and cos() put the needle at the right angle. 50 cents is 45 degrees.
- A note needs 20 quiet frames before the name goes back to "-", so a short gap does not wipe it.

**Make it yours**

- Change the 5 in abs(needle) < 5 to 10 and the tuner is easier to please.
- Change the 0.3 in needle += (target - needle) * 0.3. A smaller number is calmer, a bigger one is quicker.
- Change quiet_frames > 20 to hold the name for longer or shorter.
- Change the colours: "limegreen" and "tomato" in draw(). Change the -70 and 50 in loudness() if the bar moves too much or too little.
- Change f.text_size(80) to make the note name bigger or smaller.

</details>

Source: [`examples/gallery/sound/04_tuner.py`](../../examples/gallery/sound/04_tuner.py)

## Music

### Music: tap along to the beat

![Music: tap along to the beat](images/music-01_tap_along.png)

A tune plays over and over. The circle lights up on each beat. Press the space bar in time with it. Each press is scored: on time, a little early, or a little late. With no sound device, the tune is silent but still keeps time. *(Uses real time, so the picture varies from run to run.)*

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- sound.melody(..., tempo=TEMPO) makes the tune. The last note is followed by a short rest, so the tune is exactly 16 beats long and the loop keeps the beat.
- tune.beats() lists the time of every beat in seconds. It is found by listening to the sound itself. tune.tempo() gives the speed that was heard.
- Each frame, tune.current_time() minus the last beat is how long ago the beat was. The glow fades over a quarter of a second, and f.lerp_color() sets the colour.
- key_pressed() runs when a key goes down, and f.key says which. distance_to_beat() finds the nearest beat. It also tries the beats of the loop before and after.
- A press within ON_TIME seconds of a beat is on time. Before it is early, after it is late. A dictionary keeps the three counts.
- tune.is_onset() says whether a new note begins right now. It is shown at the bottom.

**Make it yours**

- Change TEMPO to 70 for a slow beat, or 140 for a fast one.
- Make the game stricter. Change ON_TIME from 0.07 to 0.04.
- Change the notes in the sound.melody() text. Keep the total length and the final rest.
- Make the circle a square: swap f.circle() for f.rect() and move its corner.
- Count a streak. Add a global called streak, add 1 when name is "on time" in key_pressed(), and set it to 0 otherwise.

</details>

Source: [`examples/gallery/music/01_tap_along.py`](../../examples/gallery/music/01_tap_along.py)

### Music: see a chord

![Music: see a chord](images/music-02_see_a_chord.png)

Chords play one after another. The twelve bars show how strong each note name is right now. The chord's name is at the top, and the notes of the chord are lit on a small keyboard. With no sound device, the chords stay silent and the bars stay flat. *(Uses real time, so the picture varies from run to run.)*

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- PROGRESSION is a list of chord names. sound.chord_notes("Am") lists the note names in a chord. voicing() adds octave numbers to them, going up from octave 3.
- Each chord is sound.mix() of sound.note() sounds. The notes are quiet, so the sum does not clip. sound.sequence() puts the chords one after another, and reverb(0.2) adds a little room.
- song.chroma() gives 12 numbers for C, C#, D ... B. Each says how strong that note name is now, in any octave. The bars are those twelve numbers.
- shown[i] moves a third of the way to the new number each frame, so the bars glide.
- song.chord() names the chord that fits what is sounding. It gives nothing between chords, so the sketch keeps the last name.
- The keys are rectangles. White ones are drawn first and black ones on top. The notes of the chord are gold or orange.

**Make it yours**

- Change PROGRESSION. Try "Em", "A7" or "Cmaj7".
- Change SECONDS to make the chords shorter or longer.
- Change "triangle" in make_chord() to "sine" or "square". The bars show the new sound.
- Change the colours: "gold" and "steelblue" in draw().
- Change the 0.3 in the bars' smoothing. A smaller number glides more slowly.

</details>

Source: [`examples/gallery/music/02_see_a_chord.py`](../../examples/gallery/music/02_see_a_chord.py)

### Music: sing with the drone

![Music: sing with the drone](images/music-03_sing_with_the_drone.png)

A drone plays, and you sing along. The microphone hears you, and your pitch is drawn as a line that moves to the left. The bright lines are Sa and Pa. Try to hold your voice on them. With no microphone, the drone still plays and the line waits. *(Uses real time, so the picture varies from run to run.)*

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- Sa is the home note of Indian music, and the drone holds it. SA = "D3" is a comfortable Sa for many voices. sound.drone(SA, 7) makes a sound like a tanpura: plucked strings that play Pa, Sa, Sa, Sa and ring on. Pa is the fifth note above Sa.
- Reverb makes the strings warmer, but it adds a tail, and the loop would pause. room() folds the tail back onto the start, so the loop has no gap.
- mic.pitch() gives your pitch in hertz, or None when you are quiet. The code turns it into cents above Sa: 100 cents is one semitone, so Pa is 700 and the next Sa up is 1200.
- GUIDES holds the lines to sing to. y_for() turns cents into a height on the screen.
- line keeps the last 280 readings. A None is a gap, where the line breaks.
- sound.frequency_to_note(hz, sa=SA) names the swara you sing, for example "P" or "G". The small bar at the top right shows how loud the microphone hears you, in decibels (loudness()), so you can see it hears you even if your microphone is quiet.

**Make it yours**

- Change SA to "C3" or "A3" to suit your voice. The lines move with it.
- Add a guide line for Ga, the third swara. Add (400, "G", "tomato") to GUIDES.
- Change the drone for a raga without Pa. Use sound.drone(SA, 7, pattern="m S' S' S"), with Ma on the first string.
- Change 0.4 in room(sound.drone(...), 0.4) to 0 for a dry drone, or to 0.7 for a big room.
- Change the pink line's colour and f.stroke_width(). Change the -70 and 50 in loudness() if the bar moves too much or too little.

</details>

Source: [`examples/gallery/music/03_sing_with_the_drone.py`](../../examples/gallery/music/03_sing_with_the_drone.py)

### Music: hear a raga

![Music: hear a raga](images/music-04_hear_a_raga.png)

Pick a raga with the slider or the left and right keys. Its aroha (the way up) and avaroha (the way down) play over a drone, and each swara lights up as it sounds. The text gives its thaat, vadi, samvadi, pakad and time of day, and the three ragas with the most similar swaras. *(Uses real time, so the picture varies from run to run.)*

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- sangeet.ragas() lists the names funground knows. sangeet.raga(name) gives one raga, with .thaat, .swaras, .aroha, .avaroha, .vadi, .samvadi, .time and .pakad.
- sound.drone() makes a steady background note, and sound.melody() turns a string of swara names into a tune. Sa is the home note and "-" is a rest.
- The tune and the drone each use .reverb() and .loop(). The room() helper adds the echo's tail back onto the start, so the loop has no gap.
- Every frame, tune.current_time() divided by the length of a beat says which swara is sounding. That one is drawn in gold.
- f.create_slider() picks the raga, and choose() builds a new tune when the slider moves.
- sangeet.match_ragas() takes how often each of the 12 swaras is used. It gives back the ragas whose swaras are most alike, best first.

**Make it yours**

- Change SA from "C#4" to another note, such as "D4". The whole tune and its lights move to that key.
- Change TEMPO to make the tune slower or faster.
- Change tuning="just" to tuning="equal" in sound.melody() and listen for the small differences.
- Play the pakad instead: build the tune from raga.pakad.split() instead of the aroha and avaroha.
- Change the background colour to fit raga.time, for example a dark blue for night ragas and a warm one for morning.

</details>

Source: [`examples/gallery/music/04_hear_a_raga.py`](../../examples/gallery/music/04_hear_a_raga.py)

### Music: a tala goes round

![Music: a tala goes round](images/music-05_tala.png)

A tala is a cycle of beats that comes round again and again. Here the bols sit round a circle, and the beat playing now glows. The sam, beat 1, is marked X, and a wave is marked 0. Keys 1 to 6 pick a tala. *(Uses real time, so the picture varies from run to run.)*

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- A tala is a repeating pattern of beats. The beats fall in groups called vibhags. You clap at the start of some groups (tali) and wave at the start of others (khali). Beat 1 is the sam, where the cycle begins and lands. A bol is the syllable a tabla player says for one beat, and the theka is the whole pattern of bols.
- sangeet.talas() lists the six talas. sangeet.tala_info(name) gives .beats, .vibhag, .tali, .khali, .sam and .bols.
- sangeet.tala(info.name, tempo=TEMPO) makes one cycle with simple drum sounds. choose() stops the old cycle, makes a new one and loops it.
- Each frame, cycle.current_time() divided by the length of a beat says which beat is playing.
- Each bol sits at an angle on the circle, found with math.cos() and math.sin(). The beat that is playing glows gold.
- marks() decides the sign over each beat: X for the sam, 0 for a wave and 2, 3, ... for the other claps. key_pressed() reads the keys 1 to 6.

**Make it yours**

- Change TEMPO. A bigger number is faster.
- Start with another tala: change choose(0) in setup() to choose(2).
- Change the colour of the glow, f.fill(255, 200, 80, 90), or its size, 64.
- Print the bols when a tala is chosen: add print(info.bols) to the end of choose().
- Change the radius 150 of the circle. It is used for both x and y in draw().

</details>

Source: [`examples/gallery/music/05_tala.py`](../../examples/gallery/music/05_tala.py)

### Music: see your voice

![Music: see your voice](images/music-06_see_your_voice.png)

Sing, hum or talk to the microphone and watch three views of the same sound. The top one is the wave, the middle one is the spectrum, and the bottom one is the note you sing, scrolling across. Nothing is recorded or played back. With no microphone, the sketch still runs and shows quiet. *(Uses real time, so the picture varies from run to run.)*

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- sound.microphone() makes the microphone, and mic.start() in setup() begins listening.
- sound.draw_wave(mic, x, y, w, h) draws the wave: how the air moves over the last half second.
- sound.draw_spectrum(mic, x, y, w, h, bands=40) draws a bar for each range of pitch, low on the left and high on the right.
- sound.draw_pitch_line(mic, x, y, w, h, seconds=6, low="C3", high="C6") draws the note you sing, scrolling across. It leaves a gap when you are quiet.
- These functions draw with the current fill and stroke. So the code sets f.fill() and f.stroke() before each one, to give each view its own colour.
- label() is a small helper that writes a title above each view. The small bar at the top right shows how loud the microphone hears you, in decibels (loudness()), even for a quiet microphone.

**Make it yours**

- Change bands=40 to 80 for finer bars, or to 12 for fat ones.
- Change seconds=6 to 12 to see a longer stretch of your voice.
- Change low="C3" and high="C6" to "C2" and "C5" for a deep voice.
- Change the colours in the f.fill() and f.stroke() lines.
- Make the window taller with f.size(), and give each view more height. Change the -70 and 50 in loudness() if the bar moves too much or too little.

</details>

Source: [`examples/gallery/music/06_see_your_voice.py`](../../examples/gallery/music/06_see_your_voice.py)

### Music: a song's fingerprint

![Music: a song's fingerprint](images/music-07_a_songs_fingerprint.png)

A short song is turned into a picture. Time goes across, pitch goes up, and the louder a pitch is, the brighter it is. Each note is a bright dash, and the low bass notes run along the bottom. Click to play the song, and a line shows where it is. The picture is also saved as fingerprint.png. With no sound device, the song plays silently.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- sound.melody() makes the tune, and makes the bass again with wave="sine" and volume=0.35. sound.mix() adds the two into one song. The bass is quiet, so the sum does not clip.
- sound.spectrogram(song, WIDTH, HEIGHT) turns the whole sound into a picture. Its brightest colour is the fill colour at that moment, so setup() calls f.fill() first.
- fingerprint.save("fingerprint.png") writes the picture, and f.image() draws it.
- The picture runs from 40 Hz to 16,000 Hz. pitch_height() uses a log to find where a note name sits, so the side labels C3, C4, C5 and C6 are in the right place.
- mouse_pressed() calls song.play(). While song.is_playing(), the line sits at song.current_time() / song.duration() of the way across.

**Make it yours**

- Change the notes in LEAD or BASS.
- Change TEMPO. A faster song makes a shorter, tighter picture.
- Change f.fill(255, 150, 60) to another colour. The whole picture changes colour.
- Change wave="sine" to wave="square" in the bass. Square waves have many more lines above each note.
- Make the picture bigger: raise WIDTH and HEIGHT, and the size in f.size().

</details>

Source: [`examples/gallery/music/07_a_songs_fingerprint.py`](../../examples/gallery/music/07_a_songs_fingerprint.py)

### Music: draw a wave and hear it

![Music: draw a wave and hear it](images/music-08_draw_a_wave.png)

Every sound is a wave, and the shape of the wave decides how it sounds. Drag the mouse inside the left box to draw one repeat of a wave, and let go to hear it. The right box is the spectrum: a bar for each pitch. A smooth wave has one tall bar, and a jagged wave has many. Four buttons give you a sine, a square, a saw and a soft wave to start from. *(Uses real time, so the picture varies from run to run.)*

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- shape is a list of N=48 heights, from -1 to 1. mouse_pressed(), mouse_dragged() and mouse_released() change them. paint() moves the point nearest the mouse. The drag code fills the points the mouse jumped over, so a fast drag leaves no gaps.
- rebuild() makes one second of sound from the shape. For each of the 44,100 numbers, it works out where that moment falls in the shape and blends two neighbouring points. PITCH = 220 repeats a second is the note A3.
- sound.create(numbers) turns the list into a sound, and wave_sound.loop() plays it. The sketch removes the average first, so the wave does not sit above zero.
- sound.draw_spectrum(sound, ...) draws the bars on the right.
- f.create_button() makes the four buttons. button.clicked() is true on the frame it is pressed, and preset() builds the shape.
- f.begin_shape(), f.vertex() and f.end_shape() draw the shape, and the same shape again four times at the bottom. That repeated wave is what the speaker follows.

**Make it yours**

- Change PITCH to 330 or 440 for a higher note.
- Change set_volume(0.8) in rebuild() to play it quieter.
- Add a triangle wave. In preset(), before the else, add elif name == "triangle": and out.append(4 * abs(p - 0.5) - 1). Then add "triangle" to the list of names in setup().
- Change the colours: "deepskyblue" and "orange".
- Draw a wave with sharp corners and compare its spectrum with a smooth one.

</details>

Source: [`examples/gallery/music/08_draw_a_wave.py`](../../examples/gallery/music/08_draw_a_wave.py)

### Music: compose and save

![Music: compose and save](images/music-09_compose_and_save.png)

Click the squares to write a tune. Time goes across, with 16 beats. Pitch goes up. The rows are the five notes of a pentatonic scale, which always sounds right. Tick "sargam" to use the swaras S R G m P D N S' instead. The tune loops on its own, and a white line sweeps along it. "save WAV" writes my_tune.wav, and "save poster" writes a PDF of the grid. *(Uses real time, so the picture varies from run to run.)*

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- cells[row][beat] is a grid of True and False. mouse_pressed() turns a mouse position into a row and a beat, and flips that square.
- rebuild() turns the grid into text for sound.melody(): "-" for an empty beat, and a chord such as "[C4 E4]" for squares in the same column. In sargam mode, it adds sa=SA, tuning="just". Sa is the home note, and a swara is a note named from it.
- A soft low pulse on every fourth beat comes from sound.tone() and sound.sequence(). sound.mix() adds the pulse to the notes. room() adds a little reverb, then folds its tail back onto the start, so the loop has no gap.
- A tune is made again 30 frames after your last click, so quick clicking does not rebuild it every time.
- f.create_button() and f.create_checkbox() make the controls. tune.is_playing() and tune.current_time() / STEP find the beat that is sounding.
- tune.save("my_tune.wav") writes the sound. f.save("grid_poster.pdf") writes the picture, after drawing the grid again on white.

**Make it yours**

- Change STEP. A smaller number is a faster tune.
- Change PENTATONIC to another scale. Try ["A3", "C4", "D4", "E4", "G4", "A4", "C5", "D5"].
- Change SA to "D4" and tick "sargam" to hear the swaras on a new Sa.
- Change START to write a different starting tune. Each pair is (beat, row).
- Change beat % 4 to beat % 2 for a faster pulse.

</details>

Source: [`examples/gallery/music/09_compose_and_save.py`](../../examples/gallery/music/09_compose_and_save.py)

### Music: ear training

![Music: ear training](images/music-10_ear_training.png)

The sketch plays two notes. The first is your starting note. The second is a mystery, higher than the first. Say how far up it is: click a button, press a key, or sing the second note. In "swara" mode the starting note is Sa and you name the swara. In "interval" mode the starting note changes, and you name the gap, like a minor 3rd. Space plays the notes again, and Enter or N asks the next question.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- Sa is the home note, and a swara is a note named from it. SWARAS lists them by steps above Sa: S r R g G m M P d D n N. A small letter is komal (flat), and a capital M is tivra (sharp).
- new_question() uses f.random_choice() to pick a step, never the same one twice in a row, and builds the question. play_question() plays it with sound.melody(), such as "S:2 G:3 -:1", and reverb(0.15).
- mouse_pressed() checks the button rectangles. key_pressed() reads the swara letters, the arrow keys and Enter. Each calls answer(), which scores it.
- Singing is read with mic.pitch(). sung_steps() turns the pitch into steps above the start and folds it into one octave with % 12. listen() takes the middle of the last five readings, and HOLD steady frames count as an answer.
- The microphone waits until the notes have finished (f.millis() and quiet_until), so it does not hear the question. The small bar at the bottom left shows how loud the microphone hears you, in decibels (loudness()), so you can see it hears you even if it is quiet.
- f.create_slider() picks the mode. The ladder on the right shows the right answer.

**Make it yours**

- Change HOLD to 10 to make singing an answer quicker.
- Change SA to "C4". Sa moves, and so do both notes.
- Add notes to STARTS, such as "A3" and "B3", for more starting notes in interval mode.
- Make it easier: in new_question(), change range(low, low + 12) to range(low, low + 8).
- Change tempo=90 in play_question() to slow the notes down. Change the -70 and 50 in loudness() if the bar moves too much or too little.

</details>

Source: [`examples/gallery/music/10_ear_training.py`](../../examples/gallery/music/10_ear_training.py)

### Music: a piano roll of a tune you wrote

![Music: a piano roll of a tune you wrote](images/music-11_piano_roll.png)

The tune is a string of notes, shown at the top. The sketch reads the string itself and draws each note as a bar. Time goes across, and higher notes sit higher up. The roll scrolls past a fixed line as the tune plays, and each note lights up while it sounds. Tick the box to draw the pitch that the sound itself gives, on top. *(Uses real time, so the picture varies from run to run.)*

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- MELODY is text. parse() reads it with a regular expression into notes: the token, the start beat, how many beats, and the pitches. A - is a rest, [ ] is a chord, and :2 is two beats.
- pitch_number() uses sound.note_to_frequency() to turn a note name into a semitone number, where 69 is A4. The roll's top and bottom come from the lowest and highest note.
- The same MELODY goes to sound.melody() to make the sound, so the roll and the sound always agree. That works because the notes were written in code. A roll from a recording would need machine learning.
- now = tune.current_time() is the clock. Each bar's x is HEAD + (start * BEAT - now) * PPS, so the bars slide left past the line at HEAD. The bars are drawn twice, so the start of the next time round is in view.
- f.create_checkbox() makes the box. When it is ticked, sound.draw_pitch_line(tune, ...) draws the one note that tune.pitch() hears. A chord has no single pitch, so it leaves a gap.

**Make it yours**

- Change the notes in MELODY. The roll resizes to fit them.
- Change TEMPO to play it faster.
- Change PPS to 120 to zoom in, or to 50 to see more of the tune.
- Change the colours "gold" and "#6c8cff" for the bars.
- Start with the pitch line off: change True to False in f.create_checkbox().

</details>

Source: [`examples/gallery/music/11_piano_roll.py`](../../examples/gallery/music/11_piano_roll.py)

## Projects

### Event poster series

![Event poster series](images/projects-01_event_posters.png)

A poster designer. Flip through the events with the buttons or the arrow keys, and type to change the headline. Sliders change the colours, the sun and its rays. Tick boxes to hide the background, the art or the words. Buttons save the posters as PDF and SVG files, with real text.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- EVENTS is a list of dictionaries: words, an emoji, a colour theme and the style settings. The controls change the dictionary of the current event, so what you see is also what is saved.
- Three functions draw the three layers: background_layer(), art_layer() and words_layer(). Each runs inside with f.layer("..."), and a layer keeps what it was given. So a layer is drawn again only when something it shows changes, and draw() stays quick. The three tick boxes call f.hide_layer() and f.show_layer().
- burst() makes a star with f.path().polygon(). art_layer() joins and cuts paths with | (union) and
- (difference), and fills them with f.linear_gradient(). The "shuffle art" button changes the seed for the confetti, and f.random_seed() makes the same seed give the same confetti.
- f.FormattedString() mixes bold, italic and colour in one headline. f.text_box() wraps the details. The Hindi line and the emoji use the built-in fallback fonts. key_typed() adds letters to the headline, and key_pressed() handles Backspace and the arrows. The caret blinks as time passes.
- A poster in an animated sketch is one page, and f.new_page() belongs to scripts. So "save PDF" draws each event in turn, one per frame, and calls f.save("events_1.pdf"), f.save("events_2.pdf") and so on. The saved files keep the layers and real text. "save SVG" writes poster.svg with live text. "save final SVG" writes poster_final.svg with text="shapes": every letter is a shape, for handing over.

**Make it yours**

- Add an event to EVENTS: copy a dictionary, change the words and the four theme colours.
- Change "sun" or "points" in an event to start with a bigger sun or more rays.
- Change the Hindi line in an event to a line in your own language.
- Move the bite out of the sun: change the numbers in circle(...) in art_layer().
- Change MAX_TITLE to allow a longer headline, or CONFETTI for more or less confetti.

</details>

Source: [`examples/gallery/projects/01_event_posters.py`](../../examples/gallery/projects/01_event_posters.py)

### Rangoli and mandala generator

![Rangoli and mandala generator](images/projects-02_rangoli.png)

A pattern that is the same all the way round, made from one petal that is turned again and again. The rings turn slowly. Use the controls under the canvas to change the petals, rings and palette, or press "new design". "save" (or the S key) writes rangoli.svg and rangoli.pdf for printing.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- A petal is a lens: two overlapped f.path().circle() shapes joined with & (intersection). Only the part inside both circles is left.
- A smaller lens is cut out of the petal with - (difference), so each petal has a hole. The centre rosette is circles turned with .rotate() and joined with | (union).
- Each ring is a loop. f.push(), f.rotate(), f.translate() and f.pop() put the same petal at each angle around the middle.
- The spin comes from f.frame_count. Rings next to each other turn in opposite directions, and outer rings turn at a different speed.
- f.color_mode("hsb", 360, 100, 100) lets each palette hold simple hue, saturation and brightness numbers.
- f.random_seed(), f.random() and f.random_choice() pick the shapes, so one seed always gives the same design. f.text_to_points() finds dots along the words at the bottom.

**Make it yours**

- Change the 0.25 in draw_pattern(f.frame_count * 0.25): a bigger number spins faster, and 0 holds it still.
- Add your own palette to PALETTES, and raise the palette slider's top value from 4 to 5.
- Put your name in f.text_to_points(), in place of "Shubh Rangoli".
- Change the hole: use a different size in lens(length * 0.6, width * 0.5), or cut out f.path().circle() instead of a lens.
- Draw only outlines: use f.no_fill() and f.stroke() in draw_petal_ring(), press save, and look at rangoli.svg.

</details>

Source: [`examples/gallery/projects/02_rangoli.py`](../../examples/gallery/projects/02_rangoli.py)

### Raga explorer

![Raga explorer](images/projects-03_raga_explorer.png)

Pick a raga with the slider or the left and right keys. The page shows its thaat (parent scale), its vadi and samvadi (its two most important swaras) and the time of day it belongs to. "listen" plays its aroha (the way up) and avaroha (the way down) over a drone, lighting each swara. "sing" lets you sing it, and then shows which ragas fit your notes best.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- The program is five small parts. Data comes from sangeet.ragas() and sangeet.raga(). Sounds come from make_drone() and make_tune(). Singing is read by listen_to_voice(). Results come from work_out_the_singing(). The drawing is in draw(), show_notes() and show_results().
- A variable called mode (idle, listen, sing, thinking or result) says what the page is doing. update() reads the buttons and the slider and changes the mode. draw() paints what the mode says.
- make_tune() joins raga.aroha and raga.avaroha, with a rest between. A meend, a glide, runs into the last note, written with ~. sound.melody(..., sa=SA, tuning="just") plays it. Sa is the home note.
- make_drone() uses sound.drone(). A drone is the steady tanpura note under the singer. A raga with no Pa gets Ni on the first string. Each sound is made once and kept in a dictionary.
- The ladder has a row for each swara. A row is dark if the raga leaves that swara out. The vadi and samvadi have a coloured border. The lit row follows tune.current_time().
- When you sing, mic.pitch() is folded into one octave and smoothed. A row turns red for a swara the raga does not use. While you sing, a small bar at the bottom shows how loud the microphone hears you, in decibels (loudness()), so you can see it hears you. On "stop", mic.capture(seconds).swara_histogram(SA) counts the swaras, and sangeet.match_ragas(shares)[:3] gives the closest three ragas. It compares notes only. A raga is also its way of moving between them.

**Make it yours**

- Change TEMPO to make the aroha and avaroha slower or faster.
- Remove the glide. In make_tune(), use tokens = up + ["-"] + down + ["-", "-"].
- Change GATE if your room is noisy or quiet. A bigger number needs a louder voice. The 0.001 is very quiet (-60 dB), because laptop microphones are. Try 0.005 in a noisy room.
- Change the ladder colours, such as "#7a4fa0" for the swaras that the raga uses.
- Change the matches that show. Change [:3] in work_out_the_singing() to [:2] to show two ragas.

</details>

Source: [`examples/gallery/projects/03_raga_explorer.py`](../../examples/gallery/projects/03_raga_explorer.py)

### Voice-controlled game

![Voice-controlled game](images/projects-04_voice_game.png)

A little bird flies through gates, and your voice is the control. First comes a "set up your voice" screen. It measures the quiet of your room, shows a live bar of how loud you are, and lets you move two marks on it: where the bird starts to lift, and where it reaches full height. A practice bird on the right shows the result, so you can test before you play. Then say "aaah" and the bird goes up. The louder you are, the higher it goes. Fly through the gap in each gate to score. Touch a gate and the game is over. With no microphone, press the space bar to hop the bird up.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- The game has four states: "setup", "ready", "play" and "over". update() moves the game on, and draw() paints it. draw_setup(), draw_scene(), draw_gate(), draw_bird() and draw_meter() do the painting.
- listen() turns the microphone into one number from 0 to 1. Microphones differ a lot, so the game measures loudness in decibels (db()) and compares it with the room. For the first CALIBRATE frames (a second), it listens to the quiet room and keeps the middle reading, the median, as the floor. After that, it smooths mic.level() and measures how many decibels you are above the floor.
- settings() gives the two marks, "starts at" and "full at", from the sliders that f.create_slider() made. Below "starts at" the result is 0, and at "full at" it is 1. f.constrain() keeps it between. The arrow keys move the sliders too, and key_pressed() reads them. update() shows the sliders on the setup screen only: .visible() hides them while you play, and they keep their values.
- The setup screen draws a tall bar of your loudness, the two marks, and a practice bird that eases toward the height your voice gives. The small "mic" bar shows the raw decibels in every state. Loudness controls the bird, not pitch, because mic.pitch() gives nothing for breath or noise.
- The bird eases toward a target height, set by voice. Gates are dictionaries in a list. They slide left, and score goes up when one passes. hits() finds the nearest point of each gate box to the bird. The sounds come from sound.pluck(), sound.note() and sound.tone(), and play() plays them.

**Make it yours**

- Change GAP from 150 to 200 for an easier game, or to 120 for a harder one.
- Change QUIET_DB = 15 and RANGE_DB = 30. They are where the two sliders start, in decibels above the room. A quieter voice needs a smaller QUIET_DB.
- Change SPACING for gates closer together or further apart. Change the 3 in speed = 3 + ... to change the speed.
- Add a third slider in setup(), for how quickly the bird falls: change the 0.14 in update().
- Change the colours of the bird, such as f.fill(255, 200, 40) for the body, or the sounds: try "C6" in sound_point.

</details>

Source: [`examples/gallery/projects/04_voice_game.py`](../../examples/gallery/projects/04_voice_game.py)

### Typographic portrait

![Typographic portrait](images/projects-05_typographic_portrait.png)

A picture redrawn from letters. The picture is cut into a grid, and each cell gets one letter. A bright cell gets a big letter and a dark cell gets a small one, so the letters draw the picture. Use the controls under the canvas to change the size of the cells, the letters, the colours and the order of light and dark. Press P (or "save PDF") to write portrait.pdf for a big print.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.load_image() reads the photo that comes with the gallery. A copy is shrunk with picture.resize() to one pixel for each cell. picture.load_pixels() then gives the red, green and blue of every cell in picture.pixels.
- brightness() turns those three numbers into one number from 0 to 1. The letter's size is that number times the size of the cell. The cell size slider changes how many cells there are.
- The letters come from LETTER_SETS. Cell number n gets piece n of the word, round and round, so "funground" runs along each row. The Devanagari set works because the built-in fonts cover it.
- Nothing changes while you leave the sliders alone, so draw() only paints again when something has changed. The picture is kept on the canvas in between, and that keeps the sketch quick.
- f.save("portrait.pdf") writes every letter as live text in a vector file, which stays sharp at any size. "save SVG" does the same for portrait.svg. A note layer says where the file went.

**Make it yours**

- Change the 1.5 in letter_size() to make the biggest letters bigger or smaller.
- Add your own word to LETTER_SETS. Use short pieces, such as your name split in two or three.
- Put in a different picture: change the name in f.load_image(), and set SIZE to match its shape.
- Make the letters turn with the picture: in paint(), call f.rotate() with a number that depends on the brightness.
- Draw the biggest letters in bold: call f.text_style("bold") when the brightness is above 0.8.

</details>

Source: [`examples/gallery/projects/05_typographic_portrait.py`](../../examples/gallery/projects/05_typographic_portrait.py)

### Kinetic type

![Kinetic type](images/projects-06_kinetic_type.png)

A word made of dots. Move the mouse over it and the dots scatter, then spring back to their places. Press Enter, type a new word, and press Enter again. Two sliders set how hard the mouse pushes and how tight the springs are. Press G (or click "record GIF") to record three seconds as kinetic.gif.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.text_to_points() gives a list of points along the letters. Each point becomes a dot: a home place and a position, both f.Vector objects, and a speed (also a Vector).
- Every frame each dot feels two forces. The mouse pushes it away, more strongly the closer the mouse is. A spring pulls it home, harder the further it has gone. The speed is then slowed a little, so the dot settles and does not swing for ever.
- f.noise() moves each home a tiny way as time passes, so the word is never quite still. Dots near each other move alike, because noise gives nearby numbers nearby answers.
- A dot's colour comes from how fast it is moving. f.lerp_color() mixes calm blue with hot orange.
- f.save_gif("kinetic.gif", 3) records the next three seconds. While it records, a ghost mouse sweeps across the word, so the GIF shows a scatter even if your mouse is elsewhere.

**Make it yours**

- Change DAMPING from 0.86 to 0.95 for a bouncier word, or to 0.7 for a stiff one.
- Change REACH, how far from the mouse the dots feel it, from 110 to 200.
- Change the spacing in f.text_to_points(): a smaller number gives more, smaller dots.
- Colour the dots by where they are: use f.hsb() with the x place of the home for the hue.
- Pull the dots toward the mouse and not away: change the sign in push().

</details>

Source: [`examples/gallery/projects/06_kinetic_type.py`](../../examples/gallery/projects/06_kinetic_type.py)

### Scratch-card reveal game

![Scratch-card reveal game](images/projects-07_scratch_card.png)

A silver foil hides three symbols. Hold the mouse button down and scratch the foil away. When most of the foil over a symbol is gone, the symbol counts as found, a soft chime plays, and the counter goes up. Find three that match and you win. Press N for a new card. Every card number always hides the same symbols, so card 1 is the same each time. With no sound device the game is simply silent.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- The foil is a layer: `with f.layer("foil"):`. A layer keeps its drawing from frame to frame, so the foil is painted once for each card, and the scratches stay.
- To scratch, the sketch calls f.erase() inside the foil layer and then draws circles along the mouse's path. Drawing now removes the foil and does not paint it, so the card under it shows through. f.no_erase() is not needed: every `with` block starts with painting again.
- The symbols are on the canvas under the layer. f.random_seed(card) and f.random_choice() pick the same three symbols for the same card number. Stars, hearts, moons and diamonds are drawn with f.polygon() and with paths joined by | and -.
- A layer cannot be read back, so the sketch keeps its own list of sample points inside each symbol. A point is cleared when a scratch passes close to it (f.distance()). At 60% cleared, the symbol is found.
- sound.pluck() makes the chime, and the sound's play() plays it. Three notes rise as you find them. sound.melody() plays a little tune for a win.
- f.mouse_x, f.mouse_y and f.is_mouse_pressed give the scratch. f.key reads N in key_pressed().

**Make it yours**

- Change BRUSH from 17 to 30 for a coin-sized scratch, or to 10 for a pin.
- Change the 0.6 in FOUND_AT. A smaller number finds symbols sooner.
- Change WIN_CHANCE for easier or harder cards. 1 means every card wins.
- Add a fifth symbol: write a function like draw_heart() and add its name to KINDS and to draw_symbol().
- Change the notes in CHIMES, or the tune in win_tune.

</details>

Source: [`examples/gallery/projects/07_scratch_card.py`](../../examples/gallery/projects/07_scratch_card.py)

### Flow-field print

![Flow-field print](images/projects-08_flow_field_print.png)

Hundreds of tiny walkers cross the page, and each one leaves a thin line. A hidden map of noise tells every walker which way to turn, so the lines flow side by side like wind, water or grain in wood. Overlapping lines mix their colours. Use the sliders under the canvas to change the swirl, the number of lines and the colours. Press R for a new pattern. Press P (or the "save PDF" button) to write flow_field.pdf: a print for an A3 sheet, made of lines and not of dots, so it stays sharp at any size.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- A noise field gives an angle at every point: f.noise(x * scale, y * scale) is a number from 0 to 1, and times 720 it becomes a direction. A small scale makes wide, slow swirls. A big scale makes tight ones.
- Each walker holds its place in an f.Vector. Every step, f.Vector.from_angle() makes a short arrow that points the way the field says, and .add() moves the walker along it.
- Each walker draws its short step as a line on the "trails" layer, using `with f.layer("trails"):`. The layer keeps what was drawn, so each frame only adds the new steps, and the canvas under it holds the paper and the frame.
- f.blend_mode("screen") or f.blend_mode("multiply") makes overlapping lines mix their colours. Light lines on dark paper use "screen". Dark lines on light paper use "multiply".
- Every walker also keeps its list of points. To print, the sketch makes a picture the size of an A3 page (f.page_size("A3", landscape=True)) and draws each walker once, as one line made with begin_shape() and vertex(). Joining the steps into one line keeps the PDF small: about one line for each walker, and not one for every step.
- f.noise_seed() and f.random_seed() make each pattern repeatable, and R adds one to the seed.

**Make it yours**

- Change the 720 in angle_at(): 360 makes gentler curves, 1440 makes busier ones.
- Add a palette to PALETTES: a name, a paper colour, three line colours and "screen" or "multiply". Then raise the palette slider's top value.
- Change STEP (the length of each step) and LENGTHS (how many steps a walker takes) for long, smooth lines or short, sharp ones.
- Change the line colour's last number, the 90 in PALETTES, to make the lines fainter or stronger.
- Make walkers start in a circle and not all over the page: use f.Vector.from_angle() in new_walkers().

</details>

Source: [`examples/gallery/projects/08_flow_field_print.py`](../../examples/gallery/projects/08_flow_field_print.py)

### Blow the words away

![Blow the words away](images/projects-09_blow_the_words_away.png)

A cloud of words hangs in front of a mouth like fog, and breath blows it away. Make a take with the photo booth first: it saves take.gif and take.wav. This sketch plays the take over and over, and the words fly exactly where the sound in it was loud: when you blew. Click to put the cloud on the mouth. Press G to save one loop with the words as blow.gif. With no take it uses the live camera and microphone (hold Space to blow without one).

> **Since 0.2.** In Play now; on your computer with funground 0.2.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- camera.load_clip("take.gif") and sound.load("take.wav") read the take. Each frame of the clip is drawn in turn with clip.frame(i), and the sound plays alongside, starting again with the clip so the two stay together.
- Before it starts, the sketch works out how loud the sound is during each frame of the clip, from take_audio.samples(), and turns it into a breath from 0 to 1. Frame i always gets breath i, so the words move at exactly the right moments, every loop.
- Each word is an object of class Word with its home in the cloud, its speed and how much of it is left. A breath pushes the words near the mouth away; then they fade and drift back. f.noise() makes the fog come and go.
- f.save_gif() keeps one whole loop, from its first frame, as blow.gif.

**Make it yours**

- Change TEXT to your own sentence, or a poem.
- Change SPREAD for a wider or tighter cloud, and BLOW: a bigger number blows the words further.
- Give each word its own colour with f.random_choice() in Word.__init__.
- Use another take: any GIF and WAV of the same length work, such as a clap or a song.
- Make the words fall like leaves: add a small downward pull in Word.move().

</details>

Source: [`examples/gallery/projects/09_blow_the_words_away.py`](../../examples/gallery/projects/09_blow_the_words_away.py)

### Finger-jointed box

![Finger-jointed box](images/projects-10_finger_box.png)

Six flat faces that fit together into a box, drawn at their real size for a laser cutter. Each side has teeth (fingers) that slot into the gaps of the face it meets, so the box holds together with a dab of glue or none. Use the sliders to set the box's width, depth and height and the thickness of your sheet, in millimetres. "save" writes box.pdf, box.svg and box.dxf: open the PDF in the laser cutter's program. Red lines are cut; blue is engraved. Guide: docs/guide/projects/12_print_a_box.md.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- funground's box library does the work: `from funground import box`. box.size() and box.material() say what the box is, and the library works out the six faces, cuts the fingers and lays the faces out on an A3 sheet.
- The faces have letters, as the views of a technical drawing do: A front, B top, C left, D right, E bottom, F back.
- draw() tells the library the sliders' values on every frame, so the sheet follows them as you drag.
- box.face("A") is the front. You draw on it in millimetres from its top-left corner, in one of three modes: face.cut() cuts a closed shape out (a hole) or cuts along a line, face.add() makes a closed shape part of the face (a tab out past a free edge), and face.engrave() burns it into the surface: that is how the name gets on the front.
- box.show() fits the sheet into the window. box.save() draws it again at its real size, without the plywood colour and the brown letters, because a cutter would treat a filled rectangle as one more shape to engrave.
- A laser burns away a thin line, about KERF wide, so a piece comes out a little smaller than its line. The library makes every outline bigger by half of that. Guide project 12 shows how fingers and the kerf work, by hand.

**Make it yours**

- Put your own name in NAME, or make it bigger with face.text_size().
- Measure your sheet with a ruler or callipers and set the thickness slider to it: the fingers must be as long as the sheet is thick, or they stick out or fall short.
- Ask what kerf your laser cutter burns, and change KERF. If the joints are loose, make it bigger; if they will not go together, make it smaller. Cut one corner first to test it.
- Cut a hole in the top: in draw(), face = box.face("B"), then face.cut() and face.circle(50, 40, 15) is a hole 30 mm across.
- Set LID to False for an open tray.

</details>

Source: [`examples/gallery/projects/10_finger_box.py`](../../examples/gallery/projects/10_finger_box.py)

### Lemon or orange? You against two machines

![Lemon or orange? You against two machines](images/projects-11_you_against_two_machines.png)

A mystery fruit appears as a plain round blob. You see its size and its colour, and nothing else. Is it a lemon or an orange? You answer, and two machines answer at the same moment. Then the fruit is shown, and all three get a point or not. There are three sets of ten fruits. Both machines start by tossing a coin, because they know nothing. Watch their scores from set 1 to set 3. Keys: L or the left arrow for lemon, O or the right arrow for orange, the space bar for the next fruit. The buttons on the screen do the same with a click or a tap.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- You and the machines get the same two numbers: the size in centimetres, and a colour score from 0 (pure yellow) to 10 (deep orange). Nobody sees the shape or the skin. That keeps the game fair. new_fruit() makes each fruit. It picks one of the twenty fruits of BASKET and moves its size and its colour a little, by JITTER. So some lemons are big and some oranges are pale, and nobody can get every fruit right.
- The memory machine keeps every fruit it has been shown, in the list stored. memory_says() finds the NEAREST (3) stored fruits closest to the mystery fruit and takes a vote. There is no training. The chart in the middle is its memory, and it fills up as you play.
- The neuron machine keeps no fruit. It keeps three numbers, the knobs: a weight for size, a weight for colour and a cutoff. confidence() multiplies, adds, and squeezes the result into a number from 0 to 1: how sure the neuron is that the fruit is an orange. Above a half it says orange. On the chart on the right, the three knobs make one straight line, with orange on one side and lemon on the other. The neuron measures size and colour from the middle of the chart (MIDDLE is 5), so a fruit can count as "smaller than the middle" or "paler than the middle". Change MIDDLE to 0 to see why: the neuron then gets stuck, and stays at about half right. The faded fruits on the neuron's chart are for your eyes only. The neuron does not keep them.
- neuron_learns() runs after every fruit. The miss is the confidence minus the right answer, and the error is the miss times itself. The function finds the slope of the error for each knob, by nudging the knob by TINY, and moves each knob by STEP_SIZE times its slope, downhill. A big miss turns the knobs a lot. A small miss hardly turns them.
- The game moves in steps after your answer. since() gives the milliseconds since you answered: the fruit is shown at once, the memory machine's answer after SHOW_MEMORY, and the neuron's after SHOW_NEURON. bank() adds each point to the score at that moment. choose() and go_on() are the only two things a player can do. The keys and the buttons call them. A push button on a board could call them too.
- WIDE chooses the layout. True (the start) is wide, for a computer. False is tall and narrow, for a phone held upright: try it on a computer to see the same game in a narrow window. Every position is in the two blocks under WIDE, so the drawing code is the same for both.

**Make it yours**

- Change JITTER from 1.1 to 0.5 for an easy game, or to 1.8 for a hard one. Watch what a hard game does to each machine.
- Change NEAREST from 3 to 1, then to 7. Which memory machine scores best in set 1? In set 3?
- Change STEP_SIZE from 0.5 to 0.05, then to 5. Too small and the neuron learns slowly. Too big and its line jumps about.
- Change PER_SET from 10 to 5 to see the first few fruits more closely. That is when the machines learn most.
- Add a fourth player: a machine that always says "orange". What does it score? It is the score to beat.

</details>

Source: [`examples/gallery/projects/11_you_against_two_machines.py`](../../examples/gallery/projects/11_you_against_two_machines.py)

### One clue

![One clue](images/projects-12_one_clue.png)

Three of the twelve words on the board are yours. One word is a trap. Type one clue word and press Enter. A machine then picks the three board words it thinks are closest to your clue. You score a point for each of your words it picks. If it picks the trap, the round is lost. Letters make your clue, Backspace deletes and Enter sends. After a round, press R to try the same board again, or N, Space or the Next button for a new board. You can also click the buttons. The word numbers are from ConceptNet Numberbatch 19.08, by Luminoso Technologies, Inc. (CC BY-SA 4.0); they are downloaded once, then kept in data/. The typed-clue dictionary was chosen with FrequencyWords by Hermit Dave (CC BY-SA 4.0).

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- A model made the numbers ahead of time: ConceptNet Numberbatch, word vectors (a list of numbers for each word) learnt from a large web of word meanings and text. It knows about 22,000 everyday words you can type as a clue. The sketch never runs a model. The first time you play, the numbers are downloaded and kept in the data folder. After that the game works offline.
- The sketch does only plain Python: the dot products (the same sum as the neuron's in Lemon or orange: multiply in pairs and add up), the sorting and the scoring.
- The closeness of your clue to a board word is that dot product of the two lists of numbers, each scaled to length 1.
- A clue is refused, and costs nothing, if it is not one word, if the machine does not know it, or if it is, holds or shares a stem with a board word.
- The boards were made ahead of time. Each has a clue that gets all three words, shown after the round. The boards were checked against the clues a player is likely to type: most of them win, and none picks the trap. Some words are never shown as a neighbour, such as a rude second meaning, so the sketch says "some words are left out" when it hides one.

**Make it yours**

- Change PICKS to 2 or 4 to change how many words the machine picks.
- Add a board to data/clue_boards.json: three targets, a trap and eight others.
- Change the words in REFUSAL to say the refusals your way.
- Stop a clue from being used twice by keeping a list of used clues.

</details>

Source: [`examples/gallery/projects/12_one_clue.py`](../../examples/gallery/projects/12_one_clue.py)

### Odd one out

![Odd one out](images/projects-13_odd_one_out.png)

Four words sit on four cards. One does not belong with the other three. Click the card, or press 1, 2, 3 or 4, to choose it. Then the machine plays the same puzzle and shows the numbers it used. You score a point when you and the machine pick the same word, and a run of the same picks is your streak. Press Space or Enter, or click Next, for the next puzzle. There are 40, and they start again, shuffled, when they run out. The word numbers are from ConceptNet Numberbatch 19.08, by Luminoso Technologies, Inc. (CC BY-SA 4.0); they are downloaded once, then kept in data/.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- A model made the word vectors ahead of time. A vector is a long list of numbers that stands for one word. This sketch uses ConceptNet Numberbatch (word vectors built from ConceptNet, a network of everyday facts about words, and from GloVe and word2vec). The numbers are kept in the data folder next to the sketch, so the sketch needs no model while it runs. The first time you play they are downloaded once. After that the game works offline.
- The sketch does only plain Python: the dot products, the sorting and the scoring. closeness() in meaning.py multiplies two vectors in pairs and adds up, the same sum as the neuron's in Lemon or orange. The result is the closeness: how alike two words are in meaning, from 0 to 1.
- averages() gives each word its average closeness to the other three words: three dot products, added up and divided by 3. The word with the lowest average is the machine's pick. The bars on the screen draw exactly these numbers.
- The puzzles are in data/odd_rounds.json. A "clear" puzzle has one right answer. A "two-meaning" puzzle has a word that means two things, such as bat, so a person and the machine can fairly disagree.
- The game keeps its state in a few module variables: the four words, the picks, the score, the streak, and the numbers it drew (shown_averages). draw() paints that state. choose() and next_round() change it.

**Make it yours**

- Add your own puzzles to data/odd_rounds.json. Use words from data/words.txt, because only those have numbers.
- Change ACCENT to another colour, such as (30, 120, 90), to change the look.
- Make the bars show closeness from 0.2 to 0.6 instead of 0 to 1: change BAR_LOW and BAR_HIGH.
- Move the Next button: change NEXT_BUTTON. Or make the cards bigger or smaller with CARD_W and CARD_H.

</details>

Source: [`examples/gallery/projects/13_odd_one_out.py`](../../examples/gallery/projects/13_odd_one_out.py)

### Meaning dials

![Meaning dials](images/projects-14_meaning_dials.png)

A word appears, such as "kettle". Where does it sit on the chart? Left to right goes from cold to hot, bottom to top from safe to dangerous. Move your marker and place it: with the mouse (click), the arrow keys (Space or Enter to place), or the two knobs and the button of an Arduino Uno. Then the machine places the same word. An arrow goes from the machine's place to yours, and the number on it is how far apart they are. Nearer is better. The words already played stay on the chart: the machine's grey dot, your dot in your colour, and the arrow between them. A round is 10 words; your score is the total distance, so a low score is a good one. Two players: press 2 before a round starts (or set PLAYERS = 2). Each player places the word in turn, then the machine shows its place, and at the end of the round you compare your totals. The word numbers are from ConceptNet Numberbatch 19.08, by Luminoso Technologies, Inc. (CC BY-SA 4.0); they are downloaded once, then kept in data/.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- A model made the word vectors ahead of time. A vector is a long list of numbers that stands for one word. This sketch uses ConceptNet Numberbatch (word vectors built from ConceptNet, a network of everyday facts about words, and from GloVe and word2vec). The numbers are kept in the data folder next to the sketch, so the sketch needs no model while it runs. The first time you play they are downloaded once. After that the game works offline.
- A scale has two ends, each a few words: cold, cool, chilly at one end, hot, warm, heat at the other. Each word's vector is scaled to length 1 and the vectors of each end are averaged. The scale is the direction from the cold end to the hot end.
- A word's place on a scale is the dot product of its vector with that direction: multiply in pairs and add up, the same sum as the neuron's in Lemon or orange. Then the places of all the words in the game are stretched to fill 0 to 100. places() does this, in plain Python.
- The machine only knows how words are used in writing. Its places are its opinion, not facts about the world.
- The words come from data/dial_words.json: each scale was checked with 20 words, and only the words the machine put in a sensible order are dealt. A word from the danger list was never checked on the temperature scale, so its place there is the machine's untested guess.
- With an Arduino Uno and pyserial, the knobs on A0 and A1 move the marker and the button on pin 2 places it. Without them, the game plays with the mouse and the keys.

**Make it yours**

- Change X_SCALE and Y_SCALE to "speed", "hardness" or "loudness".
- Add a scale of your own to SCALES, such as "slow to fast" or "quiet to loud", with end words from data/words.txt. A scale that was not tested has no word list in data/dial_words.json, so put words to place in EXTRA_WORDS.
- Change WORDS_A_ROUND from 10 to 5 for a short round.
- With a board: set PORT to your Uno's port (desktop) and turn the knobs on A0 and A1; the button on pin 2 places.

</details>

Source: [`examples/gallery/projects/14_meaning_dials.py`](../../examples/gallery/projects/14_meaning_dials.py)

### Meaning steps: get from one word to another, one step at a time.

![Meaning steps: get from one word to another, one step at a time.](images/projects-15_meaning_steps.png)

You start on a word and you must reach the target word. The machine shows the five words closest in meaning to the word you stand on, each with its closeness (how alike two words are in meaning, from 0 to 1). Click one, or press 1 to 5, to stand on it. Go on until the target is one of the five, then pick it. You have the shortest route's steps and 3 more; the header counts them. B or the Back button goes one step back (that counts as a step). At the end the sketch says how you did and shows a shortest route. Space or N gives a new pair of words. The word numbers are from ConceptNet Numberbatch 19.08, by Luminoso Technologies, Inc. (CC BY-SA 4.0); they are downloaded once, then kept in data/.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- A model made the vectors ahead of time: ConceptNet Numberbatch. Each word is a list of numbers, kept in the data folder. The first time you play they are downloaded once. After that the game works offline.
- This sketch does only plain Python: the dot products (the same sum as the neuron's in Lemon or orange: multiply in pairs and add up), the sorting and the scoring. Meanings.closest() finds the five closest words, closest first, and leaves out near-copies of the word, such as its plural.
- The five are worked out once for each word you stand on, and kept.
- data/bridge_pairs.json holds the pairs with their shortest route, found by trying every step from the start word. A route is made of the machine's own steps, so the pairs belong to this model.
- At the end the sketch shows your steps next to the shortest, and one shortest route, so you can check the machine. Some words are never shown as a neighbour, such as a rude second meaning, and then the sketch says "Some words are left out."

**Make it yours**

- Change BUTTONS to 3 or 8 and see how the puzzle gets harder or easier. The routes in the file were found for 5, so a pair may then be unfair.
- Change SPARE_STEPS to 0 for a hard game, or to None to play with no limit.
- Change the accent colour ACCENT.
- Let the learner type a word instead of clicking.

</details>

Source: [`examples/gallery/projects/15_meaning_steps.py`](../../examples/gallery/projects/15_meaning_steps.py)

## Studios

### Placement: one mark in nine places (studio 1)

![Placement: one mark in nine places (studio 1)](images/studios-01_placement.png)

Where a shape sits in its frame changes how it feels: tucked into a corner, resting on the floor, or floating in the middle. Nine frames on an A5 page hold the same small drawing, each one placed at a different point of its frame. The same picture is written without the studio words in examples/studios/01_placement_before.py.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.size("A5", margin=f.mm(12)) makes a canvas the size of an A5 page, with a 12 mm margin. f.ground.content is the area inside the margin.
- f.grid(3, 3, gutter=f.mm(6)) divides that area into nine cells. Each cell knows its col and row.
- with f.mark() as pebble: records the drawing once, around its own (0, 0), and draws nothing yet.
- cell.inset() gives a smaller area inside the cell. pebble.place() draws the pebble at a point of it, and anchor= says which point of the pebble lands there: "top-left", "center", and so on.
- grid.show() draws thin guide lines in the window only. They are not in saved files.

**Make it yours**

- Change the pebble: draw a different shape inside the with f.mark() block.
- Change f.mm(4) in cell.inset() to f.mm(0), so the pebble touches the frame.
- Use rotate=30 or scale=1.5 in pebble.place(). The anchor point stays where it is.
- Try f.size("A4", landscape=True, margin=f.mm(12)): the grid follows the page.

</details>

Source: [`examples/gallery/studios/01_placement.py`](../../examples/gallery/studios/01_placement.py)

### Proximity: 36 dots, four groupings (studio 2)

![Proximity: 36 dots, four groupings (studio 2)](images/studios-02_proximity.png)

Things that are close together look as if they belong together. Each panel holds the same 36 dots of the same size. Only the spaces between them change, and the eye reads an even field, rows, columns or clusters. The same picture is written without the studio words in examples/studios/02_proximity_before.py.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.size(f.inch(8), f.inch(8), margin=f.inch(0.5)) makes an 8 inch square page with a half-inch margin. f.inch() turns inches into funground's units, 72 to the inch.
- f.grid(2, 2, gutter=f.inch(0.4)) makes the four panels. Each panel is an area, and panel.inset(bottom=28) keeps a strip under it for the caption.
- Grids nest: area.grid() divides the panel into groups, and each group into the dots' cells. The gutter of the outer grid is the space that separates the groups.
- The loops are ordinary Python. Each dot is an f.circle() at the centre of its cell, cell.cx and cell.cy.

**Make it yours**

- Change DOT to 18 or 6. When do the groups stop reading as groups?
- Change GAP, the space between groups, to f.inch(0.1).
- Add a fifth grouping to GROUPINGS, such as (2, 3, 3, 2), and make the page grid 3 by 2.
- Colour one group differently: use group.index inside the loop.

</details>

Source: [`examples/gallery/studios/02_proximity.py`](../../examples/gallery/studios/02_proximity.py)

### Rhythm: five ways to repeat one beat (studio 3)

![Rhythm: five ways to repeat one beat (studio 3)](images/studios-03_rhythm.png)

A rhythm is a repeat with a pattern in its spacing or its size. Each row repeats the same beat, a stem with a round head: evenly, faster and faster, long and short, with an accent on every fourth, and in groups of three and two. The same picture is written without the studio words in examples/studios/03_rhythm_before.py.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.size("A4", landscape=True, margin=f.mm(15)) makes a landscape A4 page with a margin.
- f.grid(1, 5, gutter=f.mm(4)) gives five rows. row.inset(left=LABEL) leaves room for the name.
- with f.mark() as beat: records the beat once. Its head is at its own (0, 0) and its stem hangs down from it.
- beat.place(x, y, anchor="bottom", scale=s) stands the beat on the line at y: the bottom of the stem lands there, and scaling grows it upwards from that point.
- The rhythms themselves are lists of gaps and sizes, made by small Python functions.

**Make it yours**

- Change the gaps in long_short() to 70 and 14. When does it stop sounding even?
- Add an accent to grouped(): make the first beat of each group bigger.
- Draw the beat differently, for example a diamond head, inside the with f.mark() block.
- Turn every beat with rotate=10 in beat.place().

</details>

Source: [`examples/gallery/studios/03_rhythm.py`](../../examples/gallery/studios/03_rhythm.py)

### Boolean shapes: two shapes, four new ones (studio 4)

![Boolean shapes: two shapes, four new ones (studio 4)](images/studios-04_boolean_shapes.png)

A circle and a square overlap. Joined, cut and crossed, they make four new shapes: the union, the intersection, the difference and the xor. The top row shows the pair; the row below shows the four results at the same size and in the same place, so they can be compared. The same picture is written without the studio words in examples/studios/04_boolean_shapes_before.py.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.path().circle() and f.path().rect() make the two shapes as paths, around (0, 0).
- The operators | & - and ^ are union, intersection, difference and xor. Each gives a new path.
- f.mark(path, fill=..., stroke=None) turns a path into a mark: a shape with its own colour.
- f.grid(4, 2) divides the page. grid.span(0, 0, cols=4) is one area over the whole top row, and grid.cell(i, 1) is one cell of the second row.
- pair.place(..., anchor="center", height=...) fits the pair into the top row. The results are placed by their (0, 0) with one shared scale, worked out from union.width.

**Make it yours**

- Move the square: change -25 in f.path().rect() and watch all four results change.
- Swap the difference: square - circle is not circle - square.
- Use a third shape, such as a smaller circle, and cut it out of every result.
- Place the results with anchor="center" instead, and see what is lost.

</details>

Source: [`examples/gallery/studios/04_boolean_shapes.py`](../../examples/gallery/studios/04_boolean_shapes.py)

### Text as geometry: one word, three ways (studio 5)

![Text as geometry: one word, three ways (studio 5)](images/studios-05_text_as_geometry.png)

Letters are shapes. Turned into a path, a word can be cut into stripes, traced with dots and crossed with a circle, like any other shape. Each version is fitted to the width of the page. The same picture is written without the studio words in examples/studios/05_text_as_geometry_before.py.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- f.text_path("FUN", 0, 0) gives the outlines of the word as a path, in the current font and size.
- word - stripes cuts bands out of it, and word ^ ring swaps inside and outside where a circle crosses it. Both are path booleans.
- f.text_to_points() gives points along the outlines. The dots are drawn inside with f.mark(), so they become one drawing with one size.
- f.grid(1, 3) makes three rows. mark.place(row.cx, row.cy, anchor="center", width=..., height=...) makes each version as large as fits in its row, and centres it there.

**Make it yours**

- Change "FUN" to your own word, or f.text_style("bold") to "normal".
- Change the stripes: more of them, or thicker, in the loop that builds them.
- Change the spacing in f.text_to_points() from 4 to 2 or 8.
- Fit with width= only, and see which versions grow out of their rows.

</details>

Source: [`examples/gallery/studios/05_text_as_geometry.py`](../../examples/gallery/studios/05_text_as_geometry.py)

### A poster series: four events, one design (studio 6)

![A poster series: four events, one design (studio 6)](images/studios-06_poster_series.png)

One function draws a poster for any event, so the posters look like a family. f.variations() draws all four side by side on one sheet, to compare them. Press K to keep the sheet: a numbered picture, a copy of this file and a record of the seed go into a folder called studio. The same picture is written without the studio words in examples/studios/06_poster_series_before.py.

<details>
<summary>How it works, and how to make it yours</summary>

**How it works**

- poster(event) draws one poster on the whole A4 page, as if it were alone: a grid of spots, the title, and the date on a band. f.grid(4, 6) and grid.span() give its cells and its text areas.
- The band runs to the edges of the page, past the margin: f.area() makes it from f.ground, the whole page.
- spot(colour) is a function that returns a mark, so every event gets its own colour of spot. place(..., anchor="center", width=...) sizes each spot to its cell.
- f.variations(poster, columns=2, event=[...]) calls poster() once for each event and shrinks each poster into a labelled cell. Every cell starts from the same random seed, so the spots fall in the same cells on every poster.
- f.random_seed(2026) fixes that seed, so the sheet is the same every time.
- f.keep() saves the sheet with a note and the settings given, in the studio folder.

**Make it yours**

- Add a fifth event to EVENTS. The sheet makes room for it.
- Change 0.55 in poster() to make the spots thicker or thinner on the ground.
- Change the seed in f.random_seed() to scatter the spots differently.
- Change the second argument of f.grid() in poster() and see the whole series change.

</details>

Source: [`examples/gallery/studios/06_poster_series.py`](../../examples/gallery/studios/06_poster_series.py)
