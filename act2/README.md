# act2: Make It Act, Part Two (make it yours)

Part One's pumpkin had its whole act inside each script. In this folder every script draws **whatever character `look.py` names**, in your colors, and moves it by its parts. Swap the character and every lesson works on yours.

## What's here
| File | What it is |
|---|---|
| `look.py` | **Start here.** Your character, your colors, your size. Every script reads it. |
| `doodlebug.svg` | Our star (sketch: a human). Each moving part is a `<g>` with an `id` and a `data-pivot`, the point it turns on. |
| `ghost.svg` | A hump and two dots. It has no arms or head, and every script still runs. |
| `rig.py` | The helper the scripts share: it reads the character, swaps your colors in, turns or moves any part by its id. You don't need to change it. |
| `sheet.py` | Writes your model sheet (`sheet.svg`) and a blank one to print and draw on (`sheet-blank.svg`). |
| `ease.py` | Lesson 1: slow in, slow out, and an arc. The dots show where it was on every page. |
| `stage.py` | Lesson 2: the silhouette test. Fill it black; if you can still read the pose, it's staged. |
| `lag.py` | Lesson 3: the body moves first; antennae, whiskers or a tail follow a few pages late. |
| `push.py` | Lesson 4: one pose at 1×, 1.5× and 2×. Which reads from the back row? |
| `appeal.py` | Lesson 5: three versions, only eye spacing and a tilt changed. Keep the one you like. |
| `straight.py` | Bonus: pose to pose, or straight ahead. |

## Run it
Needs Python 3, `rsvg-convert` (from librsvg) and `ffmpeg`, all free. The videos use the same two commands as Part One; only the name changes.

```
python3 ease.py
for f in ease/*.svg; do rsvg-convert "$f" -o "${f%.svg}.png"; done
ffmpeg -framerate 30 -i ease/f%04d.png -pix_fmt yuv420p ease.mp4
```

Put `lag` or `straight` where it says `ease` for the other two videos. `sheet.py`, `stage.py`, `push.py` and `appeal.py` each write one picture: run them, then open the `.svg`.

## Make it yours
1. **Your colors.** In `look.py`, change the right-hand side of `COLORS` (try `"#86B83A": "#8E5BD9"`). Run `sheet.py` and `ease.py` again: everything follows.
2. **Another character.** Set `CHARACTER = "ghost.svg"` and run every script. The parts it doesn't have are skipped.
3. **Your sheet.** Print `sheet-blank.svg` and draw your character in every box, one row per lesson. Rough is fine.
4. **Can't draw, or no printer? Don't be shy.** Our doodle-bug and ghost started as quick marker sketches on grid paper; rough is fine. Or describe your character to an AI helper, in plain words, and ask it to draw it for this kit:

   > Draw my character as an SVG for the act2 kit: a round green frog with long legs and a bow tie. Give every part that moves its own name and a pivot, like doodlebug.svg.

   Look at what it drew. If it isn't quite yours, say what to change, one thing at a time. Run `python3 check-svg.py yours.svg` before anything renders it.
5. **Bring your own.** Draw your character as SVG (by hand in a text editor, in Inkscape, or trace a photo of your drawing; the Shapes That Remember class's `svg/` folder shows how to trace, and the three traps to look for). Then, like `doodlebug.svg`:
   - wrap each moving part in `<g id="...">` with `data-pivot="x,y"` where it bends;
   - put parts that move with the head *inside* `<g id="head">`;
   - add `data-ground="x,y"` (the point between its feet) and `data-scale` to the `<svg>` line;
   - for other faces, add hidden versions of a part named `part@key` (like `mouth@o`, `eye-left@pop`) and ask for them with `keys={"mouth": "o"}`;
   - if it has a neck, give it `data-neck="base x,y,top x,y"`: move the head (`moves={"head": (dx, dy)}`) and the neck stretches to reach it, as in `push.py`.

   Use the ids the scripts know (`head`, `arm-left`, `arm-right`, `eye-left`, `eye-right`, `brow-left`, `brow-right`, `antenna-left`, `antenna-right`, `whiskers`, `tail`, `foot-left`, `foot-right`) and anything you skip is simply left still. Set `CHARACTER = "yours.svg"` and run them all.
6. **Check it like a pro.** If something flies off, its pivot is in the wrong place: put `data-pivot` on the joint.

These names are this kit's standard, not a rule. Other tools call them bones, layers or rigs. Pick what makes sense to you.

## Try it
1. `ease.py`: set `EASE = False`. Watch the dots: even steps, like a robot. Then `ARC = 0`.
2. `lag.py`: set `LAG = 0`. Stiff as a board. Then `LAG = 8`.
3. `stage.py`: take "waving, arm in front" and move the arm until its black version waves too.
4. `push.py`: add `3.0` to `AMOUNTS`. Too much is how you find enough.
5. `appeal.py`: add your own try to `TRIES`.

## Tools
**We used:** Python, `rsvg-convert` and `ffmpeg`; the two characters began as marker sketches on grid paper.
**Others that do the same job (free):** Inkscape (draw SVG and name its groups in the Objects panel); vtracer or potrace (trace a photo into SVG); Krita, Synfig, OpenToonz or Blender (bones and rigs with a timeline instead of a script).

## Make it count
*Rough is fine. Make it with care.* Watch it all the way through before you share it. Fix one thing you noticed.
