# hop.py: 75 pages of one hop, then a video
# Wind up, stretch, fly, land, go a little past, settle.
# Set WIND_UP = 0 and OVERSHOOT = 0 to see it slide: it moves, but nothing happens.
import os, shutil
WIND_UP = 0.18                     # how far it squashes before it goes (no wind-up, no hop)
OVERSHOOT = 0.08                   # how far past it goes when it lands
HEIGHT = 600 * WIND_UP             # a bigger wind-up makes a bigger hop

def ease(u):                       # start slow, end slow
    return u * u * (3 - 2 * u)

def between(n, keys):              # keys: (page, value); find the value at page n
    for (p0, v0), (p1, v1) in zip(keys, keys[1:]):
        if p0 <= n <= p1:
            return v0 + (v1 - v0) * ease((n - p0) / (p1 - p0))
    return keys[-1][1]

squash = [(0, 0), (12, WIND_UP), (18, -WIND_UP), (30, 0), (42, WIND_UP), (48, -OVERSHOOT), (56, 0), (74, 0)]
inner = open("pumpkin.svg").read().split(">", 1)[1].rsplit("</svg>", 1)[0]
shadow = '<ellipse cx="0" cy="4" rx="74" ry="9" fill="#222" opacity="0.14"/>'
inner = inner.replace(shadow, "")         # the shadow stays on the ground; we draw it below
shutil.rmtree("hop", ignore_errors=True); os.makedirs("hop")
for n in range(75):                # 75 pages: 2.5 seconds
    s = between(n, squash)         # + squashes (wide and short), - stretches (thin and tall)
    u = min(1, max(0, (n - 15) / 27))
    x = -150 + 300 * (min(1, max(0, (n - 12) / 30)))      # it travels between pages 12 and 42
    lift = HEIGHT * 4 * u * (1 - u)                        # up, then down
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="-320 -310 640 360">'
           f'<rect x="-320" y="-310" width="640" height="360" fill="#fff8e7"/>'
           f'<ellipse cx="{x:.1f}" cy="4" rx="{74 * (1 + s) * (1 - lift / 300):.1f}" ry="9" fill="#222" opacity="0.14"/>'
           f'<g transform="translate({x:.1f},{-lift:.1f}) scale({1 + s:.3f},{1 - s:.3f})">{inner}</g></svg>')
    open(f"hop/f{n:04d}.svg", "w").write(svg)
# then in a terminal:
#   for f in hop/*.svg; do rsvg-convert "$f" -o "${f%.svg}.png"; done
#   ffmpeg -framerate 30 -i hop/f%04d.png -pix_fmt yuv420p hop.mp4
