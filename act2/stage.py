# stage.py (lesson 2): the silhouette test, as one picture: stage.svg.
# Top row: two actions, each staged two ways. Bottom row: the same poses filled black.
# If the black one still says what it's doing, the pose is staged. If it's a blob, turn it or open it up.
from rig import pose
POSES = {   # the same action, staged two ways: one fails in black, one passes
    "waving, arm in front": dict(turns={"arm-left": -40}),             # the arm tucked against the body                                     # the arm vanishes into the body
    "waving, arm out":      dict(turns={"arm-left": 45, "head": -8}, moves={"head": (40, -60)}),
    "surprised, facing us": dict(turns={"arm-left": -30, "arm-right": -30}, keys={"mouth": "o", "eye-left": "pop", "eye-right": "pop"}),                    # everything stacked: a blob
    "surprised, side-on":   dict(turns={"arm-left": 42, "arm-right": 36, "head": -10}, moves={"head": (-60, -110)}, lean=-8, flip=True,
                            keys={"mouth": "o", "eye-left": "pop", "eye-right": "pop"}),
}
cells = ""
for i, (name, kw) in enumerate(POSES.items()):
    x = 150 + i * 300
    cells += f'<g transform="translate({x},320)">{pose(**kw)}</g>'
    cells += f'<g transform="translate({x},720)">{pose(**kw, ink_only=True)}</g>'
    cells += f'<text x="{x}" y="366" font-family="sans-serif" font-size="22" text-anchor="middle">{name}</text>'
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="760"><rect width="1200" height="760" fill="#fff8e7"/>'
       f'{cells}</svg>')
open("stage.svg", "w").write(svg)
print("stage.svg: open it as a picture")
