# blink.py: 30 pages of the pumpkin blinking, then a video
# The eye is always the same commands: M, Q, Q, Q, Z. Only the numbers change.
import os, shutil
OPEN = [-14, 9, -7, -2, 0, -14, 7, -2, 14, 9, 0, 9]   # the eye in pumpkin.svg
SHUT = [-15, 2, -8, 0, 0, 0, 8, 0, 15, 2, 0, 3]       # the same eye, closed to one line

def eye(k):                                            # three curves, back to where it started
    k = [round(v, 2) for v in k]
    return "M{0:g},{1:g} Q{2:g},{3:g} {4:g},{5:g} Q{6:g},{7:g} {8:g},{9:g} Q{10:g},{11:g} {0:g},{1:g} Z".format(*k)

def page(svg):                                        # the pumpkin, big, on a cream page
    inner = svg.split(">", 1)[1].rsplit("</svg>", 1)[0]
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="-168 -172 336 189">'
            '<rect x="-168" y="-172" width="336" height="189" fill="#fff8e7"/>' + inner + '</svg>')

pumpkin = open("pumpkin.svg").read()
assert eye(OPEN) in pumpkin, "blink.py can't find the eye in pumpkin.svg"
shutil.rmtree("blink", ignore_errors=True); os.makedirs("blink")
for n in range(30):                                   # 30 pages: 1 second at 30 a second
    lid = {10: 0.25, 11: 0.6, 12: 0.9, 13: 1, 14: 1, 15: 0.8, 16: 0.5, 17: 0.2}.get(n, 0)   # 0 open, 1 shut
    k = [a + (b - a) * lid for a, b in zip(OPEN, SHUT)]
    open(f"blink/f{n:04d}.svg", "w").write(page(pumpkin.replace(eye(OPEN), eye(k))))
# then in a terminal:
#   for f in blink/*.svg; do rsvg-convert "$f" -o "${f%.svg}.png"; done
#   ffmpeg -framerate 30 -i blink/f%04d.png -pix_fmt yuv420p blink.mp4
