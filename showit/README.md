# showit: Show It

You'll take a drawing you made with a pen and turn it into a glowing neon cut-out, standing in a street made of words. Then you'll make it hop. You get a still picture in a few seconds, and a 4-second video you can drop into your own project.

You don't need to draw well. The kit comes with one drawing (a dog, in three poses), so you can run it before you draw anything.

## What this kit can touch
- It reads `drawings/`, and the program files in this folder.
- It writes only into `out/` (your pictures and video) and `build/` (pieces on the way).
- It runs ImageMagick, potrace, Blender, Python and ffmpeg on your own computer. It downloads nothing, uses no accounts and never uploads anything.
- You're in charge of your computer: check what you paste, run only what you trust, and keep your system updated. This kit is set up with care, which is one more layer of care, not a guarantee.
- A phone photo can carry where and when it was taken. The kit strips that from the pictures it makes; your original in `drawings/` still has it, so look before you share that file.

## What's here
| File | What it is |
|---|---|
| `settings.py` | Every knob in one place, each with a plain comment. Start here. |
| `make.py` | The one command you run. |
| `world.py` | Blender builds the street and stands your drawing up in it. `make.py` runs it for you. |
| `drawings/` | `stand.jpg`, `air.jpg`, `land.jpg`: one dog, three poses. Yours go here. |

## Requirements (what we tested with)
Blender 5.2.2, ImageMagick 7.1.2 (the `magick` command), potrace 1.16, ffmpeg n9.0.2, Python 3.14.8 (nothing extra to install in Python). If `blender` isn't found, set `BLENDER=/full/path/to/blender` first. Other versions may work; we haven't tried them.

## Run it
Open a terminal in this folder (`cd` to `class-starters/showit`), then:
```
python3 make.py ink                     # lesson 1: the ink off the page (out/stand-1 to -4)
python3 make.py fill                    # lesson 2: lines into things (out/stand-5 and -6)
python3 make.py still --preview         # lesson 3: standing in the street, white (out/still.png)
python3 make.py still --preview --lit   # lesson 4: lit up
python3 make.py hop --preview           # lesson 5: the hop, small (out/hop.mp4)
python3 make.py hop                     # the hop at 1920x1080
```
`out/still-plain.png` is the picture before the glow. On our laptop: a still takes 2 to 4 seconds, the small hop about 30 seconds, the full-size hop about 2 minutes. Yours will differ. It runs one Blender at a time on purpose: we ran four once, the memory filled up, and everything got slower.

## Use your own drawing
1. Light pen on plain dark paper, or dark pen on plain light paper. Leave space between drawings. Photograph it straight down and crop out the table.
2. Put the photo in `drawings/`, for example `mine.jpg`. In `settings.py`: `DRAWING = "mine"`, and `INK = "dark"` for a dark pen.
3. `python3 make.py ink`, and look at `out/mine-4-ink.png`.
   - Paper showing? Raise `THRESHOLD`. Dots everywhere? Raise `SPECKS`. Lines breaking? Lower `THRESHOLD`.
   - Lined or grid paper usually shows its lines. Plain paper works best.
4. `python3 make.py fill`, and look at `out/mine-6-fill.png`. Color missing? A line isn't closed: raise `GAP`, or close it with your pen. Corners filling in? Lower `GAP`.
5. For a hop, three photos: `POSES = ("mystand", "myair", "myland")`.

## Other ways to do each step
Tracing: Inkscape (Trace Bitmap). Cleaning ink by hand: GIMP or Krita. A 3D world: three.js or Godot. All free and open source.

## Your way works
If you already have a way of making things that works for you, keep it. We're not here to change your mind. Make, not Molt!

The dog: sketch: a human.
