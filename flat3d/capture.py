# capture.py (flat3d version): turn a page that defines window.render(t) into a video, or into one picture.
# Same as ../3d/capture.py, plus two switches for the class From Flat to 3D:
#   --clear       a see-through background, so the clip lays over your own video in an editor (a .webm file)
#   --still 1.5   one picture at 1.5 seconds, to check a look in a second instead of recording the whole thing
# Like ../web/capture.py, plus two things a 3D page needs:
#   - it serves this folder on a tiny local web server (python's http.server), because a browser won't load
#     ES modules (import ...) from a file:// address. Nothing leaves your computer: the server listens on 127.0.0.1 only.
#   - --flag passes extra switches to Chromium (software WebGL, see README.md).
# Run from the flat3d folder, using the web kit's Python:
#   ../web/.venv/bin/python capture.py hop.html --seconds 6 --chromium /usr/bin/chromium            -> out/hop.mp4
#   ../web/.venv/bin/python capture.py hop.html --seconds 6 --clear --chromium /usr/bin/chromium    -> out/hop.webm
#   ../web/.venv/bin/python capture.py check.html --still 2 --chromium /usr/bin/chromium            -> out/check-2s.png
# For each frame it calls render(i/fps), takes a picture of the #stage element, then ffmpeg joins them.
#   ../web/.venv/bin/python capture.py hop.html --audio song.mp3 ...                                (adds sound)
#   ../web/.venv/bin/python capture.py onemore.html --start 13.5 --seconds 6 --name pop ...          (just a piece: the pop -> out/pop.mp4)
# Needs: Python 3, the playwright package, a Chromium, and ffmpeg (see README.md).
import argparse, functools, http.server, pathlib, shutil, subprocess, sys, threading, time
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("page")
ap.add_argument("--seconds", type=float, default=4)
ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--name", help="what to call the file in out/ (default: the page's name), so a short piece doesn't replace the whole video")
ap.add_argument("--start", type=float, default=0.0, help="start this many seconds in (just the pop, for a title); the song starts there too")
ap.add_argument("--audio", help="optional sound file to add")
ap.add_argument("--clear", action="store_true", help="see-through background; makes a .webm that keeps it")
ap.add_argument("--still", type=float, help="take one picture at this many seconds, instead of a video")
ap.add_argument("--chromium", help="path to a system Chromium, if Playwright's own isn't installed")
ap.add_argument("--flag", action="append", default=[], help="extra Chromium switch, e.g. --flag=--use-angle=swiftshader (repeat for more)")
a = ap.parse_args()
# Only these extra Chromium switches are accepted (the software-graphics ones in README.md). Anything else stops here.
ALLOWED_FLAGS = {"--use-angle=swiftshader", "--enable-unsafe-swiftshader"}
for fl in a.flag:
    if fl not in ALLOWED_FLAGS:
        sys.exit(f"--flag {fl!r} isn't allowed. This kit only accepts: {', '.join(sorted(ALLOWED_FLAGS))}. "
                 "Switches found elsewhere can turn off Chromium's safety.")

here = pathlib.Path(__file__).resolve().parent      # build/ and out/ always live next to this script; only this folder is served
page_path = pathlib.Path(a.page).resolve()
if here not in page_path.parents:
    sys.exit(f"capture.py only works with pages inside the flat3d folder ({here}). Copy your page in there first.")
if not page_path.is_file():
    sys.exit(f"No such page: {page_path}")
name = a.name or page_path.stem
frames = here / "build" / "frames"
shutil.rmtree(frames, ignore_errors=True)      # start clean so old frames never sneak in
frames.mkdir(parents=True)
(here / "out").mkdir(exist_ok=True)
total = round(a.seconds * a.fps)
times = [a.still] if a.still is not None else [a.start + i / a.fps for i in range(total)]


# Only this computer's own pages may load: data:, blob: and http://127.0.0.1 on THIS server's port (no user name in it).
# The URL is taken apart first, so tricks like http://127.0.0.1:1@evil.example or another local port are stopped.
def make_only_local(port):
    def only_local(route):
        u = route.request.url
        try:
            p = urlsplit(u)
            ok = p.scheme in ("data", "blob") or (p.scheme == "http" and p.hostname == "127.0.0.1"
                                                  and p.port == port and p.username is None and p.password is None)
        except ValueError:
            ok = False
        if ok: route.continue_()
        else: print("blocked:", u[:80]); route.abort()
    return only_local

# serve this folder (quietly) on a free local port
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(here)))
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/{page_path.relative_to(here).as_posix()}?capture=1" + ("&clear=1" if a.clear else "")

start = time.time()
with sync_playwright() as p:
    opts = {"executable_path": a.chromium} if a.chromium else {}
    opts["args"] = a.flag
    opts["chromium_sandbox"] = True                    # keep Chromium's safety sandbox ON (Playwright turns it off by default)
    browser = p.chromium.launch(**opts)
    # scale factor 1: one page pixel = one picture pixel, so the stage comes out 1920x1080
    ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
    ctx.route("**/*", make_only_local(server.server_port))   # the whole browser context, so popups are covered too
    tab = ctx.new_page()
    tab.on("console", lambda m: print("page:", m.text) if m.type in ("error", "warning") else None)
    tab.on("pageerror", lambda e: print("page error:", e))
    tab.goto(url)                                        # ?capture=1 turns off the live preview loop
    tab.wait_for_function("window.READY === true", timeout=60000)   # the page says when its pictures are loaded
    stage = tab.locator("#stage")
    # omit_background keeps the see-through parts see-through (the page leaves its background empty with ?clear=1)
    for i, t in enumerate(times):
        tab.evaluate("t => window.render(t)", t)
        stage.screenshot(path=str(frames / f"f{i:05d}.png"), omit_background=a.clear)
    browser.close()
server.shutdown()
shot = time.time() - start

if a.still is not None:
    out = here / "out" / f"{name}-{a.still:g}s.png"
    shutil.copy(frames / "f00000.png", out)
    print(f"one picture at {a.still}s, {shot:.1f}s -> out/{out.name}")
    sys.exit()
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", str(frames / "f%05d.png")]
if a.audio:
    # the sound starts at the same place as the pictures
    cmd += ["-ss", str(a.start), "-i", a.audio, "-shortest"]
if a.clear:
    # VP9 in a .webm keeps the see-through background (an .mp4 can't); free editors such as Kdenlive and Shotcut read it
    out = here / "out" / f"{name}.webm"
    cmd += (["-c:a", "libopus"] if a.audio else []) + ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "30", "-r", str(a.fps), str(out)]
else:
    out = here / "out" / f"{name}.mp4"
    cmd += (["-c:a", "aac"] if a.audio else []) + ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(a.fps), str(out)]
subprocess.run(cmd, check=True)
print(f"{total} frames, {a.seconds}s of video, {shot:.1f}s capturing ({total/shot:.1f} frames/s), "
      f"{time.time()-start:.1f}s total -> out/{out.name}")
