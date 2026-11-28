#!/usr/bin/env python3
"""cookie.py: turn your own flat drawing (an SVG file) into points the 3D page can use, like a cookie cut from dough.

Usage (from the flat3d folder):
    python3 cookie.py ../svg/yours.svg           -> mine.json, then open cookie.html (see README.md)

What it does, in order:
  1. Runs the kit's SVG checker (../tools/check-svg.py) on your file. If the checker refuses it, this stops.
     An SVG from somewhere else is a small program until it's checked. That's one layer of care, not a guarantee.
  2. Reads the shapes: path, circle, ellipse, rect, polygon. Filled shapes become cookies; lines with no fill
     (like a stem or a rib line) become thin tubes.
  3. Writes mine.json: just numbers and colors. The 3D page reads that, never the SVG itself.

What it can't read (it tells you and skips them): arcs inside paths (the A command), text, gradients.
Standard library only.
"""
import json
import math
import pathlib
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

STEPS = 16
here = pathlib.Path(__file__).resolve().parent

if len(sys.argv) != 2:
    sys.exit("Usage: python3 cookie.py YOUR-DRAWING.svg")
src = pathlib.Path(sys.argv[1])

# 1. the checker first, every time
check = subprocess.run([sys.executable, str(here.parent / "tools" / "check-svg.py"), str(src)])
if check.returncode != 0:
    sys.exit("The SVG checker refused this file (see above), so cookie.py stopped. Nothing was written.")

# ---------------------------------------------------------------- transforms (translate, scale, rotate, matrix)
def mul(a, b):
    return (a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1], a[0] * b[2] + a[2] * b[3],
            a[1] * b[2] + a[3] * b[3], a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5])


ID = (1, 0, 0, 1, 0, 0)


def parse_transform(s):
    m = ID
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", s or ""):
        v = [float(x) for x in re.findall(r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?", args)]
        if name == "translate":
            t = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif name == "scale":
            t = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        elif name == "rotate":
            a = math.radians(v[0])
            t = (math.cos(a), math.sin(a), -math.sin(a), math.cos(a), 0, 0)
            if len(v) == 3:
                t = mul(mul((1, 0, 0, 1, v[1], v[2]), t), (1, 0, 0, 1, -v[1], -v[2]))
        elif name == "matrix" and len(v) == 6:
            t = tuple(v)
        else:
            print(f"  skipped a transform it doesn't know: {name}")
            continue
        m = mul(m, t)
    return m


def apply(m, p):
    return (m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5])

# ---------------------------------------------------------------- path data into lists of points
NUM = r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?"


def path_points(d):
    """Returns a list of (points, closed). Curves become STEPS short straight pieces."""
    toks = re.findall(r"[MmLlHhVvCcSsQqTtZzAa]|" + NUM, d)
    out, pts, i, cmd = [], [], 0, None
    cur = start = (0.0, 0.0)
    last_ctrl = None

    def num():
        nonlocal i
        i += 1
        return float(toks[i - 1])

    def bez(p0, ctrl, p3):
        for k in range(1, STEPS + 1):
            t = k / STEPS
            if len(ctrl) == 1:
                c = ctrl[0]
                pts.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p3[0],
                            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p3[1]))
            else:
                c1, c2 = ctrl
                pts.append(((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * c1[0] + 3 * (1 - t) * t * t * c2[0] + t ** 3 * p3[0],
                            (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * c1[1] + 3 * (1 - t) * t * t * c2[1] + t ** 3 * p3[1]))

    while i < len(toks):
        if re.fullmatch(r"[A-Za-z]", toks[i]):
            cmd = toks[i]
            i += 1
            if cmd in "Zz":
                if pts:
                    out.append((pts, True))
                pts, cur = [], start
                continue
        if cmd is None:
            break
        rel = cmd.islower()
        base = cur if rel else (0.0, 0.0)
        C = cmd.upper()
        if C == "M":
            if pts:
                out.append((pts, False))
            cur = (base[0] + num(), base[1] + num())
            start, pts = cur, [cur]
            cmd = "l" if rel else "L"
        elif C == "L":
            cur = (base[0] + num(), base[1] + num())
            pts.append(cur)
        elif C == "H":
            cur = ((cur[0] if rel else 0) + num(), cur[1])
            pts.append(cur)
        elif C == "V":
            cur = (cur[0], (cur[1] if rel else 0) + num())
            pts.append(cur)
        elif C == "C":
            c1 = (base[0] + num(), base[1] + num())
            c2 = (base[0] + num(), base[1] + num())
            p3 = (base[0] + num(), base[1] + num())
            bez(cur, [c1, c2], p3)
            cur, last_ctrl = p3, c2
            continue
        elif C == "S":
            c1 = (2 * cur[0] - last_ctrl[0], 2 * cur[1] - last_ctrl[1]) if last_ctrl else cur
            c2 = (base[0] + num(), base[1] + num())
            p3 = (base[0] + num(), base[1] + num())
            bez(cur, [c1, c2], p3)
            cur, last_ctrl = p3, c2
            continue
        elif C == "Q":
            c = (base[0] + num(), base[1] + num())
            p3 = (base[0] + num(), base[1] + num())
            bez(cur, [c], p3)
            cur, last_ctrl = p3, c
            continue
        elif C == "T":
            c = (2 * cur[0] - last_ctrl[0], 2 * cur[1] - last_ctrl[1]) if last_ctrl else cur
            p3 = (base[0] + num(), base[1] + num())
            bez(cur, [c], p3)
            cur, last_ctrl = p3, c
            continue
        elif C == "A":
            print("  skipped part of a path: arcs (the A command) aren't read. In Inkscape, Path > Object to Path can help.")
            i += 7
            cur = (base[0] + float(toks[i - 2]), base[1] + float(toks[i - 1]))
            pts.append(cur)
        last_ctrl = None
    if pts:
        out.append((pts, False))
    return out


def ellipse_points(cx, cy, rx, ry, n=48):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]

# ---------------------------------------------------------------- 2. read the shapes
COLOR = re.compile(r"#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?|[a-zA-Z]{3,20}")


def style_of(el, inherited):
    s = dict(inherited)
    for k in ("fill", "stroke", "stroke-width"):
        if el.get(k) is not None:
            s[k] = el.get(k).strip()
    for part in (el.get("style") or "").split(";"):
        if ":" in part:
            k, v = (x.strip() for x in part.split(":", 1))
            if k in ("fill", "stroke", "stroke-width"):
                s[k] = v
    return s


def color(v):
    return v if v and v != "none" and COLOR.fullmatch(v) else None


parts = []
tag = lambda el: el.tag.split("}")[-1]


def walk(el, m, inherited):
    m = mul(m, parse_transform(el.get("transform")))
    st = style_of(el, inherited)
    t = tag(el)
    shapes = []
    num = lambda k, d=0.0: float(re.match(NUM, el.get(k, str(d)) or "0").group())
    if t == "path":
        shapes = path_points(el.get("d", ""))
    elif t in ("circle", "ellipse"):
        rx = num("r") if t == "circle" else num("rx")
        ry = num("r") if t == "circle" else num("ry")
        shapes = [(ellipse_points(num("cx"), num("cy"), rx, ry), True)]
    elif t == "rect":
        x, y, w, h = num("x"), num("y"), num("width"), num("height")
        shapes = [([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], True)]
    elif t in ("polygon", "polyline"):
        v = [float(n) for n in re.findall(NUM, el.get("points", ""))]
        shapes = [(list(zip(v[0::2], v[1::2])), t == "polygon")]
    elif t in ("text", "linearGradient", "radialGradient"):
        print(f"  skipped a <{t}>: cookie.py reads shapes only")
    fill = color(st.get("fill", "black"))
    stroke = color(st.get("stroke"))
    width = float(re.match(NUM, st.get("stroke-width", "1")).group())
    scale = math.sqrt(abs(m[0] * m[3] - m[1] * m[2]))
    for pts, closed in shapes:
        pts = [apply(m, p) for p in pts]
        if fill and len(pts) >= 3:
            parts.append({"kind": "shape", "color": fill, "points": pts})
        elif stroke and len(pts) >= 2:
            parts.append({"kind": "line", "color": stroke, "width": width * scale, "points": pts + ([pts[0]] if closed else [])})
    if t in ("svg", "g"):
        for c in el:
            walk(c, m, st)


root = ET.parse(src).getroot()
walk(root, ID, {})
if not parts:
    sys.exit("No shapes found. cookie.py needs filled shapes (path, circle, ellipse, rect, polygon).")

# Fit it: about 2.2 units tall, centered left to right, standing on the floor (y = 0). SVG's y points down; 3D's points up.
xs = [p[0] for part in parts for p in part["points"]]
ys = [p[1] for part in parts for p in part["points"]]
k = 2.2 / ((max(ys) - min(ys)) or 1)
cx, bottom = (min(xs) + max(xs)) / 2, max(ys)
for part in parts:
    part["points"] = [[round((x - cx) * k, 4), round((bottom - y) * k, 4)] for x, y in part["points"]]
    if "width" in part:
        part["width"] = round(part["width"] * k, 4)

out = here / "mine.json"
out.write_text(json.dumps({"from": src.name, "parts": parts}))
n_shapes = sum(p["kind"] == "shape" for p in parts)
print(f"{n_shapes} filled shapes and {len(parts) - n_shapes} lines from {src.name} -> {out.name}. Now open cookie.html (see README.md).")
