# act: Make It Act

Moving isn't acting. These files take one pumpkin and make it blink, wave and hop, by changing numbers in the same picture, page after page.

## What's here
| File | What it is |
|---|---|
| `pumpkin.svg` | Our star. Open it as a picture, then open it as text: every part is a few lines. |
| `blink.py` | An eye that closes to one line and opens again. The eye keeps the same commands; only its numbers change. |
| `wave.py` | An arm on a pivot. `PIVOT` at the top says where it turns. |
| `hop.py` | One hop, with `WIND_UP` and `OVERSHOOT` numbers at the top. |
| `other-sheets.svg` | Ideas for your own model sheet: a full turn, more faces, big poses, a size line-up. Ours is only front, three-quarter, happy, surprised; yours shows what your character will do. |

## Run it
Needs Python 3, `rsvg-convert` (from librsvg) and `ffmpeg`, all free. Same two commands as the move folder; only the name changes.

```
python3 hop.py
for f in hop/*.svg; do rsvg-convert "$f" -o "${f%.svg}.png"; done
ffmpeg -framerate 30 -i hop/f%04d.png -pix_fmt yuv420p hop.mp4
```

Then open `hop.mp4`: a wind-up, a hop, a little extra. For the others, put `blink` or `wave` where it says `hop`.

## Try it
1. In `hop.py`, set `WIND_UP = 0` and run it again. It slides: it moves, but nothing happens.
2. Set `OVERSHOOT = 0`. It lands and stops dead. Then try `0.2`.
3. In `wave.py`, set `PIVOT = (45, 2)`. The arm turns round the leaf instead of the shoulder, and flies off.
4. In `blink.py`, change a number in `SHUT`. The eye closes to a different shape, because the commands still match.
5. In `pumpkin.svg`, change `#F08A24` to another color. All three videos follow it.
6. Open `other-sheets.svg` and pick what your character's sheet needs. Draw that page first.

## Tools
**We used:** Python, `rsvg-convert`, `ffmpeg`, and for the class's pumpkin a pencil sketch traced to SVG.
**Others that do the same job (free):** vtracer or potrace (trace a drawing into SVG; the Shapes That Remember class's `svg/` folder shows how, and the three traps to look for); Inkscape (draw and edit SVG by hand); Krita, Synfig, OpenToonz or Blender (animate with a timeline instead of a script). Remotion makes videos from code too; it's free for individuals but not open source.

## Make it count
*Rough is fine. Make it with care.* Watch it all the way through before you share it. Fix one thing you noticed.
