"""The one command you run.  python3 make.py ink | fill | still | hop   (add --preview for small, --lit for the colored still)"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path
import settings as S
HERE = Path(__file__).resolve().parent; OUT, BUILD = HERE / "out", HERE / "build"; OUT.mkdir(exist_ok=True); BUILD.mkdir(exist_ok=True)
A = sys.argv[1:]; CMD = A[0] if A else ""; PRE = "--preview" in A; BLENDER = os.environ.get("BLENDER", "blender")
def run(*a):
    r = subprocess.run([str(x) for x in a], capture_output=True, text=True)
    if r.returncode: sys.exit(f"{a[0]} stopped:\n{(r.stderr or r.stdout)[-900:]}")
    return r.stdout
def need(*tools):
    for t in tools:
        if not shutil.which(t): sys.exit(f"'{t}' wasn't found. See Requirements in README.md.")
def photo(name):
    for e in (".jpg", ".jpeg", ".png"):
        p = HERE / "drawings" / (name + e)
        if p.exists(): return p
    sys.exit(f"drawings/{name}.jpg wasn't found.")
def ink(name):
    """photo - very blurry photo = the ink; then keep the bright part, drop specks, trace"""
    need("magick", "potrace"); pbm = BUILD / f"{name}.pbm"; flip = ["-negate"] if S.INK == "dark" else []
    base = ["magick", photo(name), "-auto-orient", "-strip", "-resize", "1600x1600>", "-colorspace", "gray", *flip]
    run(*base, OUT / f"{name}-1-photo.png"); run(*base, "-blur", f"0x{S.BLUR}", OUT / f"{name}-2-blurry.png")
    run("magick", OUT / f"{name}-1-photo.png", OUT / f"{name}-2-blurry.png", "-compose", "minus_src", "-composite", OUT / f"{name}-3-taken-away.png")
    run("magick", OUT / f"{name}-3-taken-away.png", "-threshold", f"{S.THRESHOLD}%", "-morphology", "close", "disk:2", "-define", f"connected-components:area-threshold={S.SPECKS}", "-define", "connected-components:mean-color=true", "-connected-components", "8", "-threshold", "50%", "-trim", "+repage", "-bordercolor", "black", "-border", "60", OUT / f"{name}-4-ink.png")
    run("magick", OUT / f"{name}-4-ink.png", "-negate", pbm); trace(pbm, BUILD / f"{name}-lines.json")
    print("ink:", OUT / f"{name}-4-ink.png")
def trace(pbm, to):
    g = BUILD / "t.geojson"; run("potrace", "-b", "geojson", "--turdsize", "8", "-O", "0.6", "-o", g, pbm); w, h = map(int, run("magick", "identify", "-format", "%w %h", pbm).split())
    to.write_text(json.dumps(dict(w=w, h=h, polys=[f["geometry"]["coordinates"] for f in json.loads(g.read_text())["features"]])))
def fill(name):
    """grow the lines until the gaps close, pour paint outside, what stays dry is the inside, shrink it back"""
    if not (BUILD / f"{name}-lines.json").exists() or newer(name): ink(name)
    i = OUT / f"{name}-4-ink.png"; w, h = map(int, run("magick", "identify", "-format", "%w %h", i).split()); rects = []
    for l, t, r, b in S.WINDOWS: rects += ["-draw", f"rectangle {w*l/100:.0f},{h*t/100:.0f} {w*r/100:.0f},{h*b/100:.0f}"]
    run("magick", i, "-morphology", "dilate", f"disk:{S.GAP}", OUT / f"{name}-5-grown.png")
    run("magick", OUT / f"{name}-5-grown.png", "-fill", "gray50", "-draw", "color 0,0 floodfill", "-fill", "white", "+opaque", "gray50", "-fill", "black", "-opaque", "gray50", "-morphology", "erode", f"disk:{max(1, S.GAP - 2)}", "-fill", "black", *rects, OUT / f"{name}-6-fill.png")
    run("magick", OUT / f"{name}-6-fill.png", "-threshold", "50%", "-negate", BUILD / f"{name}-f.pbm"); trace(BUILD / f"{name}-f.pbm", BUILD / f"{name}-fill.json"); print("fill:", OUT / f"{name}-6-fill.png")
def newer(name): m = (BUILD / f"{name}-lines.json").stat().st_mtime; return max(photo(name).stat().st_mtime, (HERE / "settings.py").stat().st_mtime) > m
def world(mode, *extra):
    need(BLENDER); res = S.PREVIEW_RES if PRE else S.RES; run(BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", HERE / "world.py", "--", mode, *res, *extra)
def glow(raw, to):
    w = int(run("magick", "identify", "-format", "%w", raw)); k = w / 1920
    if not S.GLOW: return shutil.copy(raw, to)
    run("magick", raw, "-alpha", "off", "(", "+clone", "-level", "38%,100%", "-blur", f"0x{7*k}", "-evaluate", "multiply", S.GLOW, ")", "-compose", "screen", "-composite", "(", raw, "-alpha", "off", "-level", "38%,100%", "-blur", f"0x{34*k}", "-evaluate", "multiply", S.GLOW, ")", "-compose", "screen", "-composite", to)
def main():
    t = time.time()
    if CMD == "ink": ink(S.DRAWING)
    elif CMD == "fill": fill(S.DRAWING)
    elif CMD == "still":
        fill(S.DRAWING); world("still", "1" if "--lit" in A else "0"); raw = OUT / "still-plain.png"; shutil.move(BUILD / "still.png", raw); glow(raw, OUT / "still.png"); print("still:", OUT / "still.png")
    elif CMD == "hop":
        need("ffmpeg"); [fill(p) for p in S.POSES]; fr = BUILD / "frames"; shutil.rmtree(fr, ignore_errors=True); fr.mkdir(); world("hop"); raws = sorted(fr.glob("f*.png"))
        for r in raws: glow(r, fr / ("g" + r.name[1:]))
        run("ffmpeg", "-v", "error", "-y", "-framerate", S.FPS / 2, "-i", fr / "g%04d.png", "-r", S.FPS, "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", OUT / "hop.mp4"); print("video:", OUT / "hop.mp4")
    else: sys.exit(__doc__)
    print(f"{time.time() - t:.0f} s")
main()
