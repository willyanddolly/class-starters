# blender: Cookie-Cutter 3D

Our flat drawings, given real thickness like a cookie cut from dough, painted on both sides, lit, and then spun on a turntable or made to hop. Two Python files, on your own computer, with no window:

- `turntable.py` imports an SVG, pushes every shape out into a slab, stands it on a floor, lights it, spins it, and writes a video.
- `hop.py` uses everything in `turntable.py` and makes the character **move**: a hop with squash and stretch, antennae that trail a little behind, and a gentle camera drift.

## What's here
| File | What it is |
|---|---|
| `turntable.py` | Import, thickness, painted back, lights, camera, turntable. **Settings are at the top** (`THICKNESS`, `TURN_DEGREES`, `ENGINE`, `SAMPLES`, `SEED`, `RESOLUTION`, `PAINTED_BACK`, `SIDE_COLOR`, `TUBE_ROUNDNESS`). Read the comment block first. |
| `hop.py` | The hop and the float. **Its settings are at the top** (`HOP_HEIGHT`, `SQUASH`, `ANTENNA_LAG`, `ARM_RAISE`, `ARM_WAVE`, `TONGUE`, `CAMERA_MOVE`, `THICKNESS`, `ENGINE`, `SAMPLES`, `SEED`, `RESOLUTION`, `SECONDS`, `FPS`, and a few more). |
| `AGENTS.md` | Rules for an AI helper working with you here. |
| `doodlebug.svg`, `ghost.svg`, `pumpkin.svg` | The three drawings to try. |
| `check-svg.py` | The SVG checker. (In the video they were in the `act`, `act2` and `tools` folders; now they're here, so this folder works on its own.) |

It uses `doodlebug.svg`, `ghost.svg` and `pumpkin.svg` (copies of the ones in the act classes, so this folder works on its own), or any SVG of your own. Your SVG's groups (`<g id="...">`) matter a little: parts called `eye...`, `mouth...` and `brow...` are the "face" (left off the painted back), and parts called `antenna...`, `tail...` or `stem...` trail behind in the hop. Parts called `arm...` swing at the shoulder (the group's `data-pivot`, or its first point).

## Set up (once)
**New to the terminal?** The `start/` folder and its class, "First Steps", show how to open one, find your way to a folder, and run a script.

**A terminal** is the window where you type commands and press Enter. To open one:
- **Linux:** your app menu's "Terminal" (on many desktops, Ctrl+Alt+T).
- **Mac:** Applications → Utilities → Terminal.
- **Windows:** the Start menu, then "Terminal" (or "Windows PowerShell").

Then go into this folder: type `cd ` (with a space) followed by the path to `class-starters/blender`, and press Enter. On most systems you can drag the folder into the terminal window to fill in its path. Every command below is run from there.

Blender is free and open source (GPL). Install it from blender.org or your system's package manager (the software store or installer your system already has). We used Blender 5.2. You also need `ffmpeg` (the same one as the other folders). Check:
```
blender --version
ffmpeg -version
```
Each should print a version. If the terminal says `blender` isn't found (common on Mac and Windows, where Blender is installed as an app), type the full path to the program in its place: on a Mac, `/Applications/Blender.app/Contents/MacOS/Blender`; on Windows, the `blender.exe` inside Blender's folder under Program Files, in quotes. ffmpeg comes from ffmpeg.org, or a package manager: your Linux one, Homebrew on a Mac, winget on Windows.

Nothing else is downloaded. The SVG importer is part of Blender. You're in charge of your computer: install from the official sites or your system's own store, and check what you paste.

## Run it
The turntable:
```
cd blender
blender -b -P turntable.py -- --svg doodlebug.svg --seconds 4 --fps 30 --out out/turntable.mp4
```
The hop (and a float for the ghost, a small hop for the pumpkin):
```
blender -b -P hop.py -- --svg doodlebug.svg --tongue true --out out/hop.mp4
blender -b -P hop.py -- --svg ghost.svg --move float --seconds 3 --res 1280x720 --out out/ghost.mp4
blender -b -P hop.py -- --svg pumpkin.svg --hop-height 0.35 --seconds 3 --res 1280x720 --out out/pumpkin.mp4
```
`-b` means "no window". Everything after the two dashes (`--`) goes to our script, and each option replaces the setting of the same name at the top of the file. The video lands in `out/`; the single frames are in `build/frames/`. Open the video yourself when it's done.

For one quick picture instead of a video (good for trying settings):
```
blender -b -P turntable.py -- --svg ghost.svg --still build/ghost.png --angle 150 --res 960x540
blender -b -P hop.py -- --still build/one.png --at 1.4 --res 960x540
```
`--angle 150` looks at the painted back. `--at 1.4` is 1.4 seconds into the hop.

## How long it takes
On our laptop (16 threads, no graphics card needed), with the default `BLENDER_EEVEE`, 32 samples:

| Shot | Time on our machine |
|---|---|
| Doodle-bug hop, 4 s at 30 fps, 1920x1080 (120 frames) | 232 s, about 58 s of work per second of video (1.9 s a frame) |
| Ghost float, 3 s at 1280x720 (90 frames) | 73 s, about 24 s per second of video |
| Pumpkin hop, 3 s at 1280x720 | 72 s, about 24 s per second of video |
| Turntable, 4 s at 960x540 | 63 s |

`CYCLES` (more physical light) was far slower in our first test of the turntable: about 13 s a frame at 1920x1080 with 32 samples and denoise on. Yours will differ a lot with a different computer. Lower `SAMPLES`, or use `--res 1280x720`, to go faster, and do a `--still` first: it's one frame.

## Try it
1. **Thicker.** Change `THICKNESS = 0.16` to `0.4` in either file, run a `--still`, and look from the side with `--angle 60` (turntable).
2. **Higher hop.** `HOP_HEIGHT = 0.7` to `1.2`. Does the camera still keep it in the picture?
3. **Squashier.** `SQUASH = 0.28` to `0.5`, then to `0`. At 0 it hops like a stiff board.
4. **Stiff antennae.** `ANTENNA_LAG = 0` makes them stiff; `0.25` makes them trail a lot. `ANTENNA_SWING` is how far they swing.
4a. **Arms.** `ARM_RAISE = 110` is how many degrees the doodle-bug's arms swing up and back at the top of the hop (they pivot at the shoulder, trail a moment late with `ARM_LAG`, and tuck back on landing). Try `ARM_RAISE = 40`, then `0` (arms hang still). `ARM_WAVE = False` removes the small wave at the end. If your own arms swing the wrong way, change `ARM_SIGN` from `1` to `-1`.
4b. **A part the drawing never had.** `TONGUE = True` (or `--tongue true`) makes a small curly green tongue poke out in a quick blep at `TONGUE_AT` seconds. It is built in code, not drawn: in 3D you can add a part the drawing never had. We use it once, not in every move. Look at it from a small turn angle too; we looked from the front and a little to the side on our computer, and we make no promise it suits other drawings.
4c. **Painted edges.** `SIDE_COLOR = "fill"` paints the slab's sides in the shape's own color (a bit darker, `SIDE_SHADE`), and keeps the dark outline as a thin band on the front and back rims, so he reads as all green from any angle. `"dark"` is the old look.
5. **Robot version.** `EASE = False` takes away slow-in, slow-out.
6. **Camera.** `CAMERA_MOVE = 0` locks the camera; `30` is a big swing.
7. **Other engine.** `ENGINE = "CYCLES"` with `SAMPLES = 16` and `RESOLUTION = (960, 540)` (compare the time and the soft shadow).
8. **Same picture twice.** Change `SEED` and look for any difference (Cycles uses it; EEVEE barely).
9. **Plain back.** In `turntable.py` set `PAINTED_BACK = False`: the back goes dark again.
10. **Your own drawing.** `--svg your.svg`; name the groups `antenna-left`, `eye-left` and so on, as in `doodlebug.svg`.

## What to watch for
- **Render time.** More pixels and more `SAMPLES` mean more time. Try small, quick settings first.
- **What carries over from the SVG.** Fills become colored slabs; outlines (strokes) become a dark rim; thin open lines become round tubes (a thick dark stroke with a colored one on top becomes one tube, colored in the middle and dark at the edges). Gradients, opacity and hidden parts (`display="none"`) are not carried over.
- **The back.** It is the same drawing seen from behind, without the face. It is built from thin copies of each shape; from the side you can see the layers as small steps.
- **The hop.** Look for the squash before take-off, the stretch as it leaves, the soft shadow shrinking and returning, the squash on landing and the small wobble, and the antennae swinging a moment late. If the head or antennae touch the top of the picture, lower `HOP_HEIGHT`.
- **Traced from paper?** Anything the color of the paper becomes a hole, and a cookie cutter cuts it right through: you'll see the background through the slab. Fill those parts in before you trace. A gap you drew closed stays solid, and thin lines vanish when it's shrunk. The Shapes That Remember class's `svg/` folder shows how to trace, and how to get the tracer's file past the checker.
- **An SVG from outside is a program until checked.** Before you use one you didn't draw (including one a helper or a website made), run `python3 check-svg.py their-file.svg`. That is one layer of care, not a promise: you are in charge of your computer.
- **Same picture twice?** On our computer, rendering the first 10 frames of the doodle-bug hop twice with EEVEE gave identical decoded frames (10 of 10). In an earlier test of the turntable, EEVEE gave identical pictures in 9 of 10 frames and one frame differed. So videos you make yourself may differ a little from run to run, and from computer to computer; we make no promise.

## Free tools: what we used, and others
We used **Blender** (rendering and the SVG importer) and **ffmpeg** (joining frames into a video). Others that can do the same job:
- 3D: **Blender** is the big free one. **OpenSCAD** (shapes made from code; its `linear_extrude` pushes a flat outline out into a slab) is free too.
- Rendering: **Blender** has two engines (EEVEE, Cycles). **LuxCoreRender** is another free renderer.
- Animation without code: Blender's own timeline and keyframes (this kit sets the pose in code instead, one frame at a time, so a whole move is a few numbers).
- Video: **ffmpeg**, or **Blender's own video output** (set the output format to FFmpeg video).
- Prefer to stay in a browser? The Paper Stage class (the `3d/` folder) does a paper cut-out on a stage with Three.js, and The Page That Draws Itself (`web/`) has the flat 2D version of this hop.
