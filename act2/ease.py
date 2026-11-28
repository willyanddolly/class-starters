# ease.py (lesson 1): 60 pages of your character crossing the stage, then a video.
# The dots under it show where it was on every page: bunched up = slow, spread out = fast.
# Set EASE = False: even steps from start to end, like a robot. Set ARC = 0: a dead straight line.
from rig import pose, page, shadow, folder, ease
EASE = True          # start slow, end slow
ARC = 60             # how high the path bows on the way

folder("ease")
xs = []
for n in range(60):                       # 60 pages: 2 seconds
    u = n / 59
    if EASE:
        u = ease(u)
    x = -220 + 440 * u
    lift = ARC * 4 * u * (1 - u)          # up, then down: an arc
    xs.append(x)
    dots = "".join(f'<circle cx="{d:.1f}" cy="26" r="4" fill="#1E1B18" opacity="0.5"/>' for d in xs)
    open(f"ease/f{n:04d}.svg", "w").write(page(dots + shadow(x, lift) + pose(x=x, lift=lift)))
# then in a terminal:
#   for f in ease/*.svg; do rsvg-convert "$f" -o "${f%.svg}.png"; done
#   ffmpeg -framerate 30 -i ease/f%04d.png -pix_fmt yuv420p ease.mp4
