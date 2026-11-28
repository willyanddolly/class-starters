# appeal.py (lesson 5): the same character three ways, as one picture: appeal.svg.
# Only small numbers change: how far apart the eyes are, and a tilt of the head.
# There's no right answer. Keep the one you'd want to see again.
from rig import pose
TRIES = {
    "eyes apart":  {"moves": {"eye-left": (-40, 0), "eye-right": (40, 0)}},
    "as drawn":    {},
    "eyes close, a tilt": {"moves": {"eye-left": (40, 6), "eye-right": (-30, 6)}, "turns": {"head": -9}},
}
cells = ""
for i, (name, t) in enumerate(TRIES.items()):
    x = 160 + i * 320
    cells += f'<g transform="translate({x},560) scale(1.6)">{pose(t.get("turns", {}), t.get("moves", {}))}</g>'   # close up: faces need it
    cells += f'<text x="{x}" y="610" font-family="sans-serif" font-size="26" text-anchor="middle">{name}</text>'
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="640"><rect width="960" height="640" fill="#fff8e7"/>'
       f'{cells}</svg>')
open("appeal.svg", "w").write(svg)
print("appeal.svg: open it as a picture")
