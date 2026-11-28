# lag.py (lesson 3): 60 pages of your character rocking, then a video.
# The body moves first. The antennae and whiskers (or a tail) follow LAG pages later, and keep going after it stops.
# Set LAG = 0: everything moves at once, stiff as a board. Try 8: very floppy.
import math
from rig import pose, page, shadow, folder
LAG = 4              # pages late
SWING = 1.6          # how much further the floppy parts swing than the body

def rock(n):         # the body: a lean that rocks twice, then stops at page 40
    return 12 * math.sin(n / 40 * 4 * math.pi) if n < 40 else 0

folder("lag")
for n in range(60):
    body = rock(n)
    late = rock(n - LAG) * SWING if n >= LAG else 0
    turns = {"head": body, "antenna-left": -late, "antenna-right": -late, "whiskers": -late * 0.8, "tail": -late}
    open(f"lag/f{n:04d}.svg", "w").write(page(shadow() + f'<g transform="rotate({body / 3:.2f} 0 0)">{pose(turns)}</g>'))
# then in a terminal:
#   for f in lag/*.svg; do rsvg-convert "$f" -o "${f%.svg}.png"; done
#   ffmpeg -framerate 30 -i lag/f%04d.png -pix_fmt yuv420p lag.mp4
