# wave.py: 90 pages of the pumpkin waving its right arm, then a video
# The arm turns round a pivot. 0,0 is the shoulder. Try PIVOT = (45, 2): the leaf.
import math, os, shutil
PIVOT = (0, 0)
REST, UP = 40, -55                                    # arm angles, in degrees

def page(svg):                                        # the pumpkin, big, on a cream page
    inner = svg.split(">", 1)[1].rsplit("</svg>", 1)[0]
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="-168 -172 336 189">'
            '<rect x="-168" y="-172" width="336" height="189" fill="#fff8e7"/>' + inner + '</svg>')

pumpkin = open("pumpkin.svg").read()
arm = 'transform="translate(66,-60) rotate(40)"'      # the right arm in pumpkin.svg
assert arm in pumpkin, "wave.py can't find the right arm in pumpkin.svg"
shutil.rmtree("wave", ignore_errors=True); os.makedirs("wave")
for n in range(90):                                   # 90 pages: 3 seconds
    if n < 15:   a = REST + (UP - REST) * n / 15                       # raise it
    elif n < 75: a = UP + 20 * math.sin((n - 15) / 20 * 2 * math.pi)  # three waves
    else:        a = UP + (REST - UP) * (n - 75) / 15                  # put it down
    turn = f'transform="translate(66,-60) rotate({a:.1f} {PIVOT[0]} {PIVOT[1]})"'
    open(f"wave/f{n:04d}.svg", "w").write(page(pumpkin.replace(arm, turn)))
# then in a terminal:
#   for f in wave/*.svg; do rsvg-convert "$f" -o "${f%.svg}.png"; done
#   ffmpeg -framerate 30 -i wave/f%04d.png -pix_fmt yuv420p wave.mp4
