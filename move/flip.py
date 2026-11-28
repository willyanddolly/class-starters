# flip.py: 60 pages, then a video
import os
os.makedirs("frames", exist_ok=True)
for n in range(60):                  # 60 pages: 2 seconds at 30 a second
    x = 20 + n * 4.5                 # each page, the ball moves a little
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="320" height="180">'
           f'<rect width="320" height="180" fill="#fff8e7"/>'
           f'<circle cx="{x}" cy="90" r="20" fill="#d22"/></svg>')
    open(f"frames/f{n:04d}.svg", "w").write(svg)
# then in a terminal:
#   for f in frames/*.svg; do rsvg-convert "$f" -o "${f%.svg}.png"; done
#   ffmpeg -framerate 30 -i frames/f%04d.png -pix_fmt yuv420p flip.mp4
