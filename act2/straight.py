# straight.py (bonus): the same 40 pages made two ways, then a video.
# POSE_TO_POSE = True: you draw the two key poses and the computer fills the pages between them.
# POSE_TO_POSE = False (straight ahead): every page is the last one plus a little change. Wilder, and it wanders.
import random
from rig import pose, page, shadow, folder, ease
POSE_TO_POSE = True
REST = {"arm-left": 0, "arm-right": 0, "head": 0}
CHEER = {"arm-left": 45, "arm-right": 40, "head": -8}   # mantis arms raised

folder("straight")
now = dict(REST)
rnd = random.Random(7)                    # the same "random" every run
for n in range(40):
    if POSE_TO_POSE:
        u = ease(n / 39)
        now = {p: REST[p] + (CHEER[p] - REST[p]) * u for p in REST}
    else:
        now = {p: v + (CHEER[p] - v) * 0.12 + rnd.uniform(-6, 6) for p, v in now.items()}
    open(f"straight/f{n:04d}.svg", "w").write(page(shadow() + pose(now)))
# then in a terminal:
#   for f in straight/*.svg; do rsvg-convert "$f" -o "${f%.svg}.png"; done
#   ffmpeg -framerate 30 -i straight/f%04d.png -pix_fmt yuv420p straight.mp4
