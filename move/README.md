# move: Make It Move

A video is a flipbook: pages shown fast. `flip.py` writes 60 pages (SVG pictures), each with the ball a little further along. Two commands turn the pages into a video.

## What's here
| File | What it is |
|---|---|
| `flip.py` | Writes 60 pages into `frames/`. 60 pages at 30 a second is 2 seconds. |

## Run it
Needs Python 3, `rsvg-convert` (from librsvg) and `ffmpeg`, all free.

```
python3 flip.py
for f in frames/*.svg; do rsvg-convert "$f" -o "${f%.svg}.png"; done
ffmpeg -framerate 30 -i frames/f%04d.png -pix_fmt yuv420p flip.mp4
```

Then open `flip.mp4`.

## Try it
1. In the last command (the `ffmpeg` line), change `-framerate 30` to `-framerate 15`. Same pages, slower video.
2. Change `4.5` to `2`. The ball moves less each page.
3. Change `cy="90"` to `cy="{90 + n}"`. Now it drifts down too.
4. Change `range(60)` in `flip.py` and `-framerate 30` in the last command together, and see how long the video is.

## Tools
**We used:** Python, `rsvg-convert`, `ffmpeg`.
**Others that do the same job (free):** Inkscape (can also export SVG to PNG); GStreamer, or a free video editor (Kdenlive, Shotcut, OpenShot, Blender) to put pages into a video.

## Make it count
*Rough is fine. Make it with care.* Watch it all the way through before you share it. Fix one thing you noticed.
