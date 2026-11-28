# turnaround.py: check every side, in one picture: turnaround.svg.
# It finds the views you have (NAME.svg is the side, NAME-front.svg and NAME-back.svg if you made them),
# adds the side turned round, and draws each one again filled black underneath: does every view still read?
# Try: NAME = "before", then NAME = "after". What did the punch-up change?
import os, re
NAME = "after"          # the drawing to check: after.svg, after-front.svg, after-back.svg
CELL = 300              # how big each view is drawn

def load(path):
    svg = open(path).read()
    box = re.search(r'viewBox="([^"]+)"', svg).group(1)
    inner = svg.split(">", 1)[1].rsplit("</svg>", 1)[0]
    inner = re.sub(r'<!--.*?-->', '', inner, flags=re.S)
    return box, inner

def black(inner):                         # a silhouette: every color becomes ink
    return re.sub(r'(fill|stroke)="#[0-9A-Fa-f]{6}"', r'\1="#1E1B18"', inner)

def view(box, inner, x, y, flip=False):
    vx, vy, vw, vh = (float(v) for v in box.split())
    turn = f' transform="translate({2 * vx + vw},0) scale(-1,1)"' if flip else ""
    return (f'<svg x="{x}" y="{y}" width="{CELL}" height="{CELL * vh / vw:.0f}" viewBox="{box}">'
            f'<g{turn}>{inner}</g></svg>')

views = []
for suffix, label, flip in (("-front", "front", False), ("", "side", False), ("", "turned round", True), ("-back", "back", False)):
    path = f"{NAME}{suffix}.svg"
    if os.path.exists(path):
        views.append((label, *load(path), flip))

h = max(int(CELL * float(b.split()[3]) / float(b.split()[2])) for _, b, _, _ in views)   # the tallest view sets the rows
out = ""
for i, (label, box, inner, flip) in enumerate(views):
    x = 20 + i * (CELL + 20)
    out += view(box, inner, x, 20, flip) + view(box, black(inner), x, h + 40, flip)
    out += f'<text x="{x + CELL / 2}" y="{h + 30}" font-family="sans-serif" font-size="22" text-anchor="middle">{label}</text>'
w, H = 20 + len(views) * (CELL + 20), 2 * h + 80
open("turnaround.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{H}">'
                                  f'<rect width="{w}" height="{H}" fill="#fff8e7"/>{out}</svg>')
print(f"turnaround.svg: {len(views)} views of {NAME}. Open it as a picture.")
