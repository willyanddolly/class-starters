# pencil: Pencil from 3D, and Two Worlds

You'll render a small 3D scene (a table, a mug, a sheet of paper and a resting hand, with a camera that drifts in slowly) so it looks hand-drawn in pencil on paper: a wobbling graphite line, diagonal hatching in the shadows, and a paper texture. You get a still picture in about two seconds and a 10-second video in about a minute. Then you change one number (a thicker line, a rougher wobble, a different paper) and draw it again.

## What this kit can touch
- It reads nothing outside this folder, except Blender itself.
- It writes only into `out/` (your pictures and video) and `build/` (the frames Blender draws on the way).
- It runs Blender, Python and ffmpeg on your own computer. It downloads nothing, uses no accounts and never uploads anything.
- You're in charge of your computer: check what you paste, run only what you trust, and keep your system updated. This kit is set up with care (small files, nothing fetched), which is one more layer of care, not a guarantee.

## What's here
| File | What it is |
|---|---|
| `settings.py` | Every knob in one place, each with a plain comment. Start here. |
| `scene.py` | Blender builds the table, mug, paper, hand and camera and draws one pass of it (`lines` or `shade`). `render.py` runs it for you. |
| `render.py` | The one command you run. Runs Blender, then the pencil post, and prints where each file landed and how long it took. |
| `post.py` | The pencil: paper, then hatching, then the boiled graphite line. Written to be read. |
| `mix.py` | Class 2, "Two Worlds": the clean look, the masks, the eraser, the color that stays and the split. |
| `check.py` | A tiny flicker check for your video, plus a one-frame-per-second contact sheet. |
| `AGENTS.md` | For a helper (an AI assistant) working in this folder: ask first, one small still first, never play anything for you. |

## Requirements (what we tested with)
- Blender 5.2.2 (free, blender.org or your system's package manager). `blender --version` should print a version. If `blender` isn't found, set `BLENDER=/full/path/to/blender` before the command.
- Python 3 (tested with 3.14.8). numpy is used if you have it (tested 2.5.4); if not, `render.py` and `check.py` quietly re-run themselves inside Blender, which ships its own Python with numpy, so there is nothing extra to install.
- ffmpeg n9.0.2 (ffmpeg.org or your package manager).

Other versions may work; we haven't tried them.

## Run it
Open a terminal in this folder (`cd` to `class-starters/pencil`), then:
```
python3 render.py --preview --still 2     # a quick small picture, 2 seconds in: out/still.png
python3 render.py --still 2               # the same at 1920x1080
python3 render.py --lines-only --still 2  # just the pencil line: out/lines.png
python3 render.py --shade-only --still 2  # just the hatching: out/shade.png
python3 render.py --preview               # the 10-second video, small: out/pencil.mp4
python3 render.py                         # the 10-second video at 1920x1080
python3 render.py --ones                  # draw every frame instead of every 2nd
python3 check.py                          # flicker check: prints the top 10, writes out/check-sheet.png
python3 check.py sheet                    # one frame a second, tiled: out/sheet.png
```
Each command prints where the file landed and how long it took. Open the files yourself when they're ready. Always try a `--preview --still` first: it's one small frame.

On our laptop: a preview still takes about 1 s, the full-size still about 2 s, the preview video about 20 s, the full-size video about 60 s. Yours will differ with your computer.

### Class 2: Two Worlds
```
python3 render.py --preview --look clean --still 2         # the clean world: out/clean.png
python3 render.py --preview --look wipe --still 4          # the eraser, part way: out/wipe.png
python3 render.py --preview --look wipe --still 4 --mask   # its mask, black and white: out/mask.png
python3 render.py --preview --look keep --still 2          # one thing in color: out/keep.png
python3 render.py --preview --look split --still 2         # side by side: out/split.png
python3 render.py --preview --look wipe                    # the 10-second video, small: out/wipe.mp4
```
Leave out `--preview` for full size. On our laptop a preview still takes 2 to 5 s and a full-size still 5 to 8 s; a small preview video takes about a minute (48 to 66 s). We haven't timed these at full size. `clean` glides (a new picture every frame). `wipe`, `keep` and `split` change both worlds on the same frames, so neither shakes against the other.

A **mask** is a black-and-white picture that answers one question for every dot: pencil (black) or clean (white)? The wipe moves the mask's edge. `keep` uses one thing as the mask, and anything in front of that thing cuts it out. `split` uses one side of the picture.

Try: (1) `WIPE_STOP = 0.5`, then `--look wipe --still 8`. Does the edge cut anything in two? (2) `WIPE_ONLY = "mug"`. (3) `KEEP = "paper"`. Which one tells the story? (4) `SPLIT_AT = 0.5`. What happens to the mug? (5) Change the mug in `COLORS`.

## How it works
1. `scene.py` draws two pictures of the scene. The **lines** pass uses Blender's Line Art to find outlines and creases and draw them as black lines on white. The **shade** pass is plain white objects with one sun and shadows.
2. `post.py` puts paper down, adds diagonal strokes wherever the shade pass is darker than the table, then draws the line on top, moved a little (the "boil"), speckled like graphite catching on paper.
3. **On twos:** each drawing is made once and held for 2 frames, and the boil changes with every new drawing. That is how hand-drawn animation gets its wobble, and it halves the work. `--ones` draws every frame.

## What each setting does (`settings.py`)
| Setting | What it does |
|---|---|
| `RES`, `PREVIEW_RES` | Final size and the `--preview` size. Pixel settings scale with the size, so a preview looks like a small final. |
| `FPS`, `SECONDS` | Frames per second and clip length. |
| `ON_TWOS` | `True`: a new drawing every 2nd frame. `False`: every frame. |
| `SHOT_ON_ONES` | `True` draws this shot on ones even if `ON_TWOS` is on. Use it for shots with fast motion. |
| `BOIL_ON_TWOS` | `True` (default): on ones, the wobble still changes only every 2nd frame, so the line breathes at the same speed as shots on twos. `False`: it changes every frame and shimmers twice as fast. |
| `LINE_THICKNESS`, `LINE_CREASE_DEG` | How bold the line is; how sharp an edge must be to get a line. |
| `GRAPHITE`, `LINE_GRAIN`, `LINE_VARY`, `FAR_FADE`, `SMUDGE_*` | Pencil color, speckle, patchy pressure, fading far away, and smear. |
| `BOIL_AMOUNT_PX`, `BOIL_SCALE_PX`, `BOIL_FINE_PX` | How far the line wanders, how big the waves are, and the small tremble. `0` for a steady line. |
| `HATCH_STRENGTH`, `HATCH_ANGLE_DEG`, `HATCH_SPACING_PX`, `HATCH_THRESHOLD`, `HATCH_JITTER_PX` | Hatching: darkness, direction, gap, how dark a shadow must be to get strokes, and how much strokes slide between drawings. |
| `PAPER`, `PAPER_TEXTURE`, `PAPER_SEED` | Paper tone, roughness (`0` flat), and which sheet. |
| `CAMERA_ELEVATION_DEG`, `CAMERA_DISTANCE`, `CAMERA_DRIFT_DEG`, `LENS_MM` | Camera angle, the push-in (start, end), the sideways drift, and the lens. |
| `LIGHT_DIRECTION`, `SHADOW_STRENGTH` | The sun for the shade pass, and how dark its shadows are. |
| `COLORS`, `CLEAN_LINE`, `CLEAN_SHADOW`, `CLEAN_SHADOW_BLUR_PX` | The clean world: a color per thing (by the start of its name in `scene.py`), the outline, and the shadow. |
| `WIPE_START`, `WIPE_SECONDS`, `WIPE_STOP`, `WIPE_ONLY`, `ERASER_*` | When the eraser works and for how long, where its edge stops, whether only one thing turns clean, and how the eraser looks. |
| `KEEP` | The thing that keeps its color. |
| `SPLIT_AT`, `SPLIT_LINE_PX` | Where the split sits, and its line. |
| `BLENDERS` | How many Blenders run at once. |
| `WORKERS` | How many drawings the post makes at once. |

## If your computer runs low on memory
- Close other big programs before a full-size video, and start with `--preview`.
- Set `BLENDERS = 1`.
- Lower `WORKERS` in `settings.py` (4 to 2, for example). It makes fewer drawings at once, so it's slower but uses less memory.
- A bigger scene of your own uses more. Try one `--still` first and watch your system monitor.

## Try it
1. `HATCH_ANGLE_DEG = 52` to `-30`, then `--preview --still 2`. Which way does the shading lean?
2. `BOIL_AMOUNT_PX = 2.6` to `6`, then to `0`, and make a preview video. Look at how alive (or dead) the line feels.
3. `PAPER = (1, 1, 1)` and `PAPER_TEXTURE = 0` for plain white; `PAPER_TEXTURE = 2` for rough paper.
4. `CAMERA_ELEVATION_DEG = 40` to `65`, then to `20`. Does the mug still read?
5. `SHOT_ON_ONES = True`, a preview video, then `python3 check.py`. Compare the look and the render time.

## Common failures
| What you see | Why | Fix |
|---|---|---|
| A thin thing (a sheet, a card) draws two lines per edge | Line Art draws both sides of a thin box | Make it paper-thin: a single flat face, like the paper in `make_paper()` in `scene.py` |
| A small part (a finger, a button) turns into a dark blob | Lots of tiny outlines pile up | Turn that part's outline off (`obj.lineart.usage = 'NO_INTERSECTION'` or `'EXCLUDE'`) and outline the group instead; see the hand in `make_hand()` |
| A surface seen edge-on blinks dark in the hatching | Its shading flips as the camera moves | Leave it out of the shade pass (`obj.hide_render = True`, as for the paper in `main()`); its line still draws |
| A sign or a word reads backwards | It's turned the wrong way in 3D, and the 3D view hides it | Read every word in a still from the camera (`--preview --still`), never in Blender's 3D view |
| "Nothing in the scene has a name starting with…" | `KEEP` or `WIPE_ONLY` names something that isn't there | Use `mug`, `paper`, `forearm` or a name from `scene.py` |
| The wipe stops on something and you see two halves | `WIPE_STOP` sits where a thing is, or where one will cross later | Move it to an empty part of the table |
| Fast, overlapping motion jitters | On twos, each pose is held for 2 frames, so fast things step | Draw that shot on ones: `--ones`, or `SHOT_ON_ONES = True` |

`check.py` helps you find these: it flags moments that change much more than the drawings around them. It's a place to look, not a verdict.

## Name the alternatives
We used **Blender's Line Art** and **Workbench**, **Python with numpy** and **ffmpeg**. Others that do the same job, all free: Blender's **Freestyle** (another way to draw outlines from 3D, in Blender's own renderer) and **Grease Pencil** (draw by hand inside Blender), **Krita** (paint and animate frame by frame) and **OpenToonz** (2D animation).

## License
The code in this folder is MIT licensed: use it, change it, share it, and keep the license notice with it.
