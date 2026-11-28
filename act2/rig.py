# rig.py: the little helper every script here uses. You don't need to change it.
# It reads your character, swaps in your colors, and turns or moves any part by its id.
import math, os, re, shutil
import look

def character():
    svg = open(look.CHARACTER).read()
    for old, new in look.COLORS.items():
        svg = svg.replace(old, new)
    gx, gy = (float(v) for v in re.search(r'data-ground="([-\d.]+),([-\d.]+)"', svg).groups())
    scale = float(re.search(r'data-scale="([-\d.]+)"', svg).group(1)) * look.SIZE
    inner = svg.split(">", 1)[1].rsplit("</svg>", 1)[0]
    return inner, (gx, gy), scale

def pose(turns={}, moves={}, x=0, lift=0, sx=1, sy=1, lean=0, flip=False, keys={}, ink_only=False):
    """turns: {part: degrees on its pivot}. moves: {part: (dx, dy)}. Parts it can't find are skipped.
    lean tips the whole character on its feet; flip turns it round.
    keys: {part: key} shows the part's other version, e.g. {"mouth": "o", "eye-left": "pop"}."""
    inner, (gx, gy), scale = character()
    for part, key in keys.items():                 # swap in a part's other version, if the drawing has one
        if f'<g id="{part}@{key}" display="none">' in inner:
            inner = inner.replace(f'<g id="{part}@{key}" display="none">', f'<g id="{part}@{key}">')
            inner = re.sub(rf'<g id="{part}"( data-pivot="[^"]*")?>', lambda m: f'<g id="{part}"{m.group(1) or ""} display="none">', inner, count=1)
    def part(m):
        name, px, py = m.groups()
        dx, dy = moves.get(name, (0, 0))
        return f'<g id="{name}" transform="translate({dx},{dy}) rotate({turns.get(name, 0)} {px} {py})">'
    inner = re.sub(r'<g id="([\w-]+)" data-pivot="([-\d.]+),([-\d.]+)">', part, inner)
    def neck(m):                                   # a moved head pulls the neck along: stretch it from its base
        bx, by, tx, ty = (float(v) for v in m.groups())
        dx, dy = moves.get("head", (0, 0))
        a0, a1 = math.atan2(ty - by, tx - bx), math.atan2(ty + dy - by, tx + dx - bx)
        k = math.hypot(tx + dx - bx, ty + dy - by) / math.hypot(tx - bx, ty - by)
        return (f'<g id="neck" transform="translate({bx},{by}) rotate({math.degrees(a1):.2f}) scale({k:.3f},1) '
                f'rotate({-math.degrees(a0):.2f}) translate({-bx},{-by})">')
    inner = re.sub(r'<g id="neck" data-neck="([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+)">', neck, inner)
    if ink_only:                                   # a silhouette: every color becomes ink
        inner = re.sub(r'(fill|stroke)="#[0-9A-Fa-f]{6}"', r'\1="#1E1B18"', inner)
    return (f'<g transform="translate({x:.1f},{-lift:.1f}) rotate({lean}) scale({-sx * scale if flip else sx * scale:.4f},{sy * scale:.4f}) '
            f'translate({-gx},{-gy})">{inner}</g>')

def page(body, w=640, h=360):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{-w / 2} {40 - h} {w} {h}">'
            f'<rect x="{-w / 2}" y="{40 - h}" width="{w}" height="{h}" fill="{look.PAPER}"/>{body}</svg>')

def shadow(x=0, lift=0):
    return f'<ellipse cx="{x:.1f}" cy="4" rx="{90 * max(0.4, 1 - lift / 300):.1f}" ry="10" fill="#222" opacity="0.14"/>'

def folder(name):                                  # a fresh, empty folder for the pages
    shutil.rmtree(name, ignore_errors=True); os.makedirs(name)

def ease(u):                                       # start slow, end slow
    return u * u * (3 - 2 * u)
