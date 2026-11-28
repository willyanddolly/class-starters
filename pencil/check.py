#!/usr/bin/env python3
"""check.py: a tiny flicker check for the video you made. Needs Python 3, numpy and ffmpeg.

  python3 check.py                 checks out/pencil.mp4, prints the 10 most suspicious moments,
                                   and writes out/check-sheet.png (before | suspect | after, one row each)
  python3 check.py sheet           one frame per second, tiled into out/sheet.png
  python3 check.py FILE.mp4        check another video (also: python3 check.py sheet FILE.mp4)

How it works: the picture is cut into a grid of blocks. For every NEW drawing (on twos, held frames are
skipped) we measure how much each block changed since the drawing before. Pencil boil changes every block
a little, every time, so that is normal. A flicker is a block that changes much more than the drawings
on either side of it: something jumped, then settled. The score is that ratio. A high score is a place
to LOOK, not proof of a mistake. Watch the video there yourself.
"""
import os, subprocess, sys
# No numpy installed? Run this same script inside Blender, which ships its own Python with numpy (so the kit needs only
# Python's standard library plus free tools). KIT_IN_BLENDER=1 tries that path on purpose.
try:
    if os.environ.get("KIT_IN_BLENDER") == "1" and "bpy" not in sys.modules and "--" not in sys.argv: raise ImportError
    import numpy  # noqa: F401
except ImportError:
    os.execvp(os.environ.get("BLENDER", "blender"), [os.environ.get("BLENDER", "blender"), "-b", "--factory-startup", "--python-exit-code", "1", "-P", os.path.abspath(__file__), "--"] + sys.argv[1:])
if "--" in sys.argv: sys.argv = [sys.argv[0]] + sys.argv[sys.argv.index("--") + 1:]
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
W, H = 320, 180            # we look at a small copy: quicker, and it ignores single-pixel noise
BX, BY = 8, 6              # the grid of blocks


def decode(path):
    """All frames as small RGB pictures: (frames, H, W, 3) numbers 0..255."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)

def fps_of(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                        "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
    a, b = r.split("/"); return float(a) / float(b)

def write_png(path, img):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    h, w = img.shape[:2]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-", "-frames:v", "1", path],
                   input=np.ascontiguousarray(img, np.uint8).tobytes(), check=True)

def blocks(a):
    """Average a (H, W) picture into a BY x BX grid."""
    bh, bw = H // BY, W // BX
    return a[:BY * bh, :BX * bw].reshape(BY, bh, BX, bw).mean(axis=(1, 3))


def flicker(path, top=10):
    F = decode(path); fps = fps_of(path)
    G = F.mean(axis=3)                                   # grey
    uniq = [0]                                           # indexes of frames that are a NEW drawing
    for i in range(1, len(G)):
        if np.abs(G[i] - G[uniq[-1]]).mean() > 0.2: uniq.append(i)
    print(f"{len(F)} frames, {len(uniq)} different drawings ({'on twos' if len(uniq) < 0.7 * len(F) else 'on ones'})")
    C = np.array([blocks(np.abs(G[b] - G[a])) for a, b in zip(uniq, uniq[1:])])   # C[k]: change INTO drawing k+1
    found = []
    for k in range(1, len(C) - 1):
        near = np.maximum(C[k - 1], C[k + 1]) + 0.5      # how much its neighbours changed
        score = C[k] / near
        score[C[k] < 1.5] = 0                            # ignore tiny changes
        by, bx = np.unravel_index(score.argmax(), score.shape)
        found.append((float(score[by, bx]), uniq[k + 1], bx, by))
    found.sort(reverse=True); found = found[:top]
    print("score  time   frame  block(x,y)   (look at the video there; a score under about 3 is normal)")
    for sc, f, bx, by in found:
        print(f"{sc:5.1f}  {f / fps:5.2f}s  {f + 1:4d}   ({bx},{by})")
    rows = []
    for sc, f, bx, by in sorted(found, key=lambda r: r[1]):
        i = uniq.index(f)
        rows.append(np.hstack([F[uniq[max(0, i - 1)]], F[f], F[uniq[min(len(uniq) - 1, i + 1)]]]))
    if rows:
        write_png(os.path.join(OUT, "check-sheet.png"), np.vstack(rows))
        print(f"Wrote {os.path.join(OUT, 'check-sheet.png')}  (rows in time order: before | suspect | after)")

def sheet(path):
    """One frame per second, 5 across, into out/sheet.png."""
    n = int(len(decode(path)) / fps_of(path) + 0.5)
    dest = os.path.join(OUT, "sheet.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", f"fps=1,scale=384:-2,tile=5x{(n + 4) // 5}", "-frames:v", "1", dest], check=True)
    print(f"Wrote {dest}  ({n} frames, one per second, left to right)")


if __name__ == "__main__":
    a = sys.argv[1:]
    mode = "sheet" if a and a[0] == "sheet" else "flicker"
    if mode == "sheet": a = a[1:]
    video = a[0] if a else os.path.join(OUT, "pencil.mp4")
    if not os.path.exists(video): sys.exit(f"No video at {video}. Run python3 render.py first.")
    sheet(video) if mode == "sheet" else flicker(video)
