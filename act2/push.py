# push.py (lesson 4): one surprised pose, three times bigger each time, as one picture: push.svg.
# Stand at the back of the room. Which one can you still read?
from rig import pose
AMOUNTS = [1.0, 1.5, 2.0]
SURPRISED = {"arm-left": 20, "arm-right": 16, "brow-left": -12, "brow-right": 12, "head": -4,   # mantis arms: + raises them
             "antenna-left": -10, "antenna-right": 10}
NECK = (90, -150)                                 # at 2x the head rides this far up on its neck

cells = ""
for i, a in enumerate(AMOUNTS):
    turns = {part: max(-165, min(60, deg * a)) for part, deg in SURPRISED.items()}
    up = a - 1                                    # 1x: the pose as is; every step past that pushes further
    head = (NECK[0] * up, NECK[1] * up)
    stretch = 1 + 0.12 * up                       # a bigger surprise stretches it taller, too
    x = 160 + i * 320
    face = {} if up <= 0 else {"mouth": "o", "eye-left": "pop", "eye-right": "pop"}   # past 1x the eyes pop and the mouth makes an O
    cells += f'<g transform="translate({x},440)">{pose(turns, {'head': head}, sx=1 / stretch, sy=stretch, keys=face)}</g>'
    cells += f'<text x="{x}" y="490" font-family="sans-serif" font-size="28" text-anchor="middle">{a}×</text>'
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="520"><rect width="960" height="520" fill="#fff8e7"/>'
       f'{cells}</svg>')
open("push.svg", "w").write(svg)
print("push.svg: open it as a picture")
