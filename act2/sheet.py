# sheet.py (lesson 0): your character's model sheet, drawn from whatever look.py names.
# It writes sheet.svg (filled in) and sheet-blank.svg (the same boxes, empty: print it and draw yours).
# Each row is one lesson. Change look.py, run this again, and the whole sheet follows.
from rig import pose
import look
W, CW, CH, TOP = 1520, 360, 300, 110
ROWS = [
    ("turnaround and faces", [("front", {}), ("turned round", "flip"), ("happy", ({"arm-left": 38, "arm-right": 32, "head": -6}, {"mouth": "grin"})),
                              ("cross", ({"brow-left": 20, "brow-right": -20, "head": 6}, {"mouth": "frown"}))]),
    ("silhouette (lesson 2)", [("hello", {"arm-left": 45}), ("oh no", {"arm-left": 40, "arm-right": 36, "head": 10}),
                               ("a blob", {}), ("", None)]),
    ("bigger (lesson 4)", [("1×", 1.0), ("1.5×", 1.5), ("2×", 2.0), ("", None)]),
    ("arc and spacing (lesson 1)", [("slow in, slow out", "arc")]),
    ("size line-up", [("yours", {}), ("a ghost", "ghost"), ("", None), ("", None)]),
]
SURPRISED = {"arm-left": 20, "arm-right": 16, "brow-left": -12, "brow-right": 12, "head": -4}   # mantis arms: + raises them forward

def cell_art(kind, row):
    if kind is None:
        return ""
    if kind == "flip":
        return f'<g transform="scale(-1,1)">{pose()}</g>'
    if kind == "ghost":
        keep = look.CHARACTER
        look.CHARACTER = "ghost.svg"; g = pose(); look.CHARACTER = keep
        return g
    if kind == "arc":
        from rig import ease
        us = [ease(i / 15) for i in range(16)]           # bunched at both ends: slow out, slow in
        pts = [(-560 + 1120 * u, -180 * 4 * u * (1 - u)) for u in us]
        dots = "".join(f'<circle cx="{x:.0f}" cy="{y - 20:.0f}" r="7" fill="#1E1B18"/>' for x, y in pts)
        return (f'<path d="M-560,-20 Q0,-380 560,-20" fill="none" stroke="#9A9184" stroke-width="4" stroke-dasharray="10 10"/>{dots}'
                f'<g transform="translate(-560,0) scale(0.55)">{pose()}</g><g transform="translate(560,0) scale(0.55)">{pose()}</g>')
    if isinstance(kind, float):
        turns = {p: d * kind for p, d in SURPRISED.items()}
        s = 1 + 0.08 * (kind - 1)
        return pose(turns, sx=1 / s, sy=s)
    if isinstance(kind, tuple):                    # (turns, keys): a pose with a face
        return pose(kind[0], keys=kind[1], ink_only=(row == 1))
    return pose(kind, ink_only=(row == 1))

def sheet(blank):
    out = (f'<text x="{W / 2}" y="60" font-family="sans-serif" font-size="40" font-weight="bold" text-anchor="middle">'
           f'{"Your character: model sheet" if blank else "Model sheet: " + look.CHARACTER.removesuffix(".svg")}</text>')
    for r, (title, cells) in enumerate(ROWS):
        y = TOP + r * (CH + 40)
        out += f'<text x="20" y="{y + 26}" font-family="sans-serif" font-size="24" fill="#9A9184">{title}</text>'
        wide = len(cells) == 1
        for c, (label, kind) in enumerate(cells):
            x, w = (20, W - 40) if wide else (20 + c * (CW + 10), CW)
            out += f'<rect x="{x}" y="{y + 36}" width="{w}" height="{CH}" fill="#fff" stroke="#1E1B18" stroke-width="3"/>'
            if label:
                out += f'<text x="{x + w / 2}" y="{y + 36 + CH - 12}" font-family="sans-serif" font-size="22" text-anchor="middle">{label}</text>'
            if not blank and kind is not None:
                out += f'<g transform="translate({x + w / 2},{y + CH - 6}) scale(0.78)">{cell_art(kind, r)}</g>'
    h = TOP + len(ROWS) * (CH + 40) + 20
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}"><rect width="{W}" height="{h}" fill="{look.PAPER}"/>'
            f'{out}</svg>')

open("sheet.svg", "w").write(sheet(blank=False))
open("sheet-blank.svg", "w").write(sheet(blank=True))
print("sheet.svg and sheet-blank.svg: open them as pictures")
