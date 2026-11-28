# capture.py: turn a page that defines window.render(t) into a video.
# For each frame it calls render(i/fps), takes a picture of the #stage element, then ffmpeg joins them.
# Run:  .venv/bin/python capture.py hop.html --seconds 4 --fps 30            -> out/hop.mp4
#       .venv/bin/python capture.py hop.html --audio song.mp3                (adds sound)
# Needs: Python 3, the playwright package, a Chromium, and ffmpeg (see README.md).
import argparse, pathlib, shutil, subprocess, time
from urllib.parse import unquote, urlsplit
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("page")
ap.add_argument("--seconds", type=float, default=4)
ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--audio", help="optional sound file to add")
ap.add_argument("--chromium", help="path to a system Chromium, if Playwright's own isn't installed")
a = ap.parse_args()

here = pathlib.Path(__file__).resolve().parent      # build/ and out/ always live next to this script
page_path = pathlib.Path(a.page).resolve()
name = page_path.stem
frames = here / "build" / "frames"
shutil.rmtree(frames, ignore_errors=True)      # start clean so old frames never sneak in
frames.mkdir(parents=True)
(here / "out").mkdir(exist_ok=True)
total = round(a.seconds * a.fps)

# Only this computer's own things may load: data: and blob:, and file: paths inside the page's own folder.
# Everything else is stopped, in every tab and popup. (The URL is taken apart first, so a trick like
# http://127.0.0.1:1@evil.example can't sneak through, and file:///elsewhere/evil.js is stopped too.)
page_dir = page_path.parent
def only_local(route):
    u = route.request.url
    try:
        p = urlsplit(u)
        ok = p.scheme in ("data", "blob")
        if p.scheme == "file":
            f = pathlib.Path(unquote(p.path)).resolve()
            ok = f == page_dir or page_dir in f.parents
    except ValueError:
        ok = False
    if ok: route.continue_()
    else: print("blocked:", u[:80]); route.abort()

start = time.time()
with sync_playwright() as p:
    opts = {"executable_path": a.chromium} if a.chromium else {}
    opts["chromium_sandbox"] = True                    # keep Chromium's safety sandbox ON (Playwright turns it off by default)
    browser = p.chromium.launch(**opts)
    # scale factor 1: one page pixel = one picture pixel, so the stage comes out 1920x1080
    ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
    ctx.route("**/*", only_local)                       # the whole browser context, so popups are covered too
    tab = ctx.new_page()
    tab.goto(page_path.as_uri() + "?capture=1")          # ?capture=1 turns off the live preview loop
    tab.evaluate("document.fonts.ready")
    stage = tab.locator("#stage")
    for i in range(total):
        tab.evaluate("t => window.render(t)", i / a.fps)
        stage.screenshot(path=str(frames / f"f{i:05d}.png"))
    browser.close()
shot = time.time() - start

cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", str(frames / "f%05d.png")]
if a.audio:
    cmd += ["-i", a.audio, "-shortest", "-c:a", "aac"]
cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(a.fps), str(here / "out" / f"{name}.mp4")]
subprocess.run(cmd, check=True)
print(f"{total} frames, {a.seconds}s of video, {shot:.1f}s capturing ({total/shot:.1f} frames/s), "
      f"{time.time()-start:.1f}s total -> out/{name}.mp4")
