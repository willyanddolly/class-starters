#!/usr/bin/env python3
"""render.py: the one command. Draws the scene as pencil on paper, or (class 2) clean, or both.

  python3 render.py --still 2            one picture, 2 seconds in  -> out/still.png
  python3 render.py                      the whole 10-second video  -> out/pencil.mp4
  python3 render.py --look clean --still 2    the clean world       -> out/clean.png
  python3 render.py --look wipe --still 4     an eraser, part way   -> out/wipe.png
  python3 render.py --look keep --still 2     one thing in color    -> out/keep.png
  python3 render.py --look split --still 2    side by side          -> out/split.png
  (add --mask to a wipe, keep or split still to see its mask: out/mask.png)
Add --preview for a half-size, quicker version. Other options:
  --ones          draw every frame (default is "on twos": one drawing held for 2 frames)
  --lines-only    only the pencil line on paper     (with --still: out/lines.png)
  --shade-only    only the hatching on paper        (with --still: out/shade.png)
Steps: 1) Blender draws the lines pass and the shade pass as PNGs in build/  2) post.py makes pencil of them.
Needs: blender, python3 + numpy, ffmpeg on your PATH (or set BLENDER=/path/to/blender).
"""
import argparse, os, shutil, subprocess, sys, time
# No numpy installed? Run this same script inside Blender, which ships its own Python with numpy (so the kit needs only
# Python's standard library plus free tools). KIT_IN_BLENDER=1 tries that path on purpose.
try:
    if os.environ.get("KIT_IN_BLENDER") == "1" and "bpy" not in sys.modules and "--" not in sys.argv: raise ImportError
    import numpy as np
except ImportError:
    os.execvp(os.environ.get("BLENDER", "blender"), [os.environ.get("BLENDER", "blender"), "-b", "--factory-startup", "--python-exit-code", "1", "-P", os.path.abspath(__file__), "--"] + sys.argv[1:])
if "--" in sys.argv: sys.argv = [sys.argv[0]] + sys.argv[sys.argv.index("--") + 1:]
from multiprocessing import get_context
from multiprocessing.pool import ThreadPool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import settings as S
import post, mix

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--still", type=float, metavar="SEC", help="render one picture at this many seconds")
p.add_argument("--look", choices=["pencil", "clean", "wipe", "keep", "split"], default="pencil", help="which world (default: pencil)")
p.add_argument("--mask", action="store_true", help="with --still: the black-and-white mask instead")
p.add_argument("--preview", action="store_true", help="half size, quicker")
p.add_argument("--ones", action="store_true", help="a new drawing every frame")
p.add_argument("--lines-only", action="store_true", help="pencil line only")
p.add_argument("--shade-only", action="store_true", help="hatching only")
args = p.parse_args()

mixed = args.look in ("wipe", "keep", "split")
if args.look != "pencil" and (args.lines_only or args.shade_only): p.error("--lines-only and --shade-only are for the pencil look")
if args.mask and not (mixed and args.still is not None): p.error("--mask needs --look wipe, keep or split, and --still")
thing = S.KEEP if args.look == "keep" else S.WIPE_ONLY if args.look == "wipe" else ""

OUT, BUILD = os.path.join(HERE, "out"), os.path.join(HERE, "build")
W, H = S.PREVIEW_RES if args.preview else S.RES
post.configure(W, H)
# The clean world alone glides: a new picture every frame. Mixed with pencil, both worlds change together
# (pencil on twos over clean on ones shakes when the camera moves).
twos = S.use_twos(args.ones) and args.look != "clean"
needed = [w for w, on in (("lines", not args.shade_only), ("shade", not args.lines_only),
                          ("color", args.look != "pencil"), ("noshadow", args.look != "pencil"), ("thing", bool(thing))) if on]
want_lines = not args.shade_only
want_shade = not args.lines_only

# which frames get drawn (frame 1 is the first). On twos only the odd ones: each is held for 2 frames.
if args.still is not None:
    f = min(S.FRAMES, max(1, int(round(args.still * S.FPS)) + 1))
    if twos: f -= (f - 1) % 2
    frames = [f]
else:
    frames = list(range(1, S.FRAMES + 1, 2 if twos else 1))
hold = 2 if twos else 1
# the drawing number: it seeds the wobble. With BOIL_ON_TWOS the wobble changes every 2nd frame even on ones.
boil_hold = 2 if getattr(S, "BOIL_ON_TWOS", True) else hold
idx_of = lambda f: (f - 1) // boil_hold


def say(msg): print(msg, flush=True)

def run_blender(which):
    """Start Blender in the background (no window) for one pass, and wait for it."""
    folder = os.path.join(BUILD, f"{W}x{H}", which)
    shutil.rmtree(folder, ignore_errors=True)
    cmd = [os.environ.get("BLENDER", "blender"), "-b", "-P", os.path.join(HERE, "scene.py"), "--",
           "--pass", which, "--frames", str(frames[0]), str(frames[-1]), "--step", str(hold if len(frames) > 1 else 1),
           "--out", folder, "--res", f"{W}x{H}"]
    if which == "thing": cmd += ["--thing", thing]
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return which, folder, r

def path(folder, f): return os.path.join(folder, f"f{f:04d}.png") if folder else None

def work(f):
    """Make one finished drawing for frame f (runs in a worker process)."""
    at = lambda which: path(folders.get(which), f)
    t, idx = (f - 1) / S.FPS, idx_of(f)
    if args.look == "clean": return mix.make_clean(at("color"), at("lines"), at("shade"), at("noshadow"))
    if args.mask: return np.repeat(mix.make_mask(args.look, t, idx, at("thing"))[..., None], 3, axis=2)
    pencil = post.make_drawing(at("lines"), at("shade"), idx, with_hatch=want_shade, with_lines=want_lines)
    if args.look == "pencil": return pencil
    clean = mix.make_clean(at("color"), at("lines"), at("shade"), at("noshadow"))
    if thing: clean = mix.on_paper(clean, at("thing"), at("lines"))
    return mix.mix(args.look, pencil, clean, mix.make_mask(args.look, t, idx, at("thing")), t)

def work_bytes(f): return post.to_bytes(work(f))


t0 = time.time()
folders = {}
with ThreadPool(max(1, S.BLENDERS)) as pool:
    for which, folder, r in pool.imap(run_blender, needed):
        folders[which] = folder
        if r.returncode != 0 or not os.path.exists(path(folder, frames[-1])):
            sys.exit(f"Blender's {which} pass failed. Its last words:\n" + r.stdout[-1500:])
t1 = time.time()
say(f"Blender passes ({', '.join(folders)}): {len(frames)} frame(s) at {W}x{H} in {t1 - t0:.1f} s")

# paper and grain are made once here, so every worker shares them
post.paper(); post.grain()
os.makedirs(OUT, exist_ok=True)

if args.still is not None:
    name = "lines.png" if args.lines_only else "shade.png" if args.shade_only else "mask.png" if args.mask else "still.png" if args.look == "pencil" else f"{args.look}.png"
    # a missing pass is not read (see make_drawing), so any path is fine for it
    dest = os.path.join(OUT, name)
    post.write_png(dest, work(frames[0]))
    say(f"Wrote {dest}  (frame {frames[0]}, {(frames[0] - 1) / S.FPS:.2f} s)")
else:
    dest = os.path.join(OUT, f"{args.look}.mp4")
    enc = post.encode_video(dest, S.FPS)
    with get_context("fork").Pool(S.WORKERS) as pool:
        for b in pool.imap(work_bytes, frames):
            for _ in range(hold): enc.stdin.write(b)      # hold each drawing for 2 frames on twos
    enc.stdin.close(); enc.wait()
    say(f"Wrote {dest}  ({S.FRAMES} frames, {S.FPS} fps, {'on twos' if twos else 'on ones'}, {len(frames)} drawings)")
say(f"Post: {time.time() - t1:.1f} s    Total: {time.time() - t0:.1f} s")
