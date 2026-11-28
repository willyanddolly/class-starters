# capture.py: turn a page that defines window.render(t) into a video, and (with --sound) let the page make its own sound.
# For each frame it calls render(i/fps) and takes a picture of the #stage element; ffmpeg joins them.
# With --sound it first asks the page for its sound (makeSound in music.js), saves out/<name>.wav,
# prints the loudest point, and puts the sound under the video.
# Run:  .venv/bin/python capture.py page.html --sound              -> out/page.wav and out/page.mp4
#       .venv/bin/python capture.py page.html --sound --chromium /usr/bin/chromium   (use the Chromium you have)
# Needs: Python 3, the playwright package, a Chromium, and ffmpeg (see README.md).
import argparse, base64, pathlib, shutil, subprocess, time
from urllib.parse import unquote, urlsplit
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("page")
ap.add_argument("--seconds", type=float, help="how long (default: the page's own SECONDS)")
ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--sound", action="store_true", help="let the page make its sound, and put it under the video")
ap.add_argument("--chromium", help="path to a system Chromium, if Playwright's own isn't installed")
a = ap.parse_args()

here = pathlib.Path(__file__).resolve().parent      # build/ and out/ always live next to this script
page_path = pathlib.Path(a.page).resolve()
name = page_path.stem
frames = here / "build" / "frames"
shutil.rmtree(frames, ignore_errors=True)      # start clean so old frames never sneak in
frames.mkdir(parents=True)
(here / "out").mkdir(exist_ok=True)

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
wav = None
with sync_playwright() as p:
    opts = {"executable_path": a.chromium} if a.chromium else {}
    opts["chromium_sandbox"] = True                    # keep Chromium's safety sandbox ON (Playwright turns it off by default)
    browser = p.chromium.launch(**opts)
    # scale factor 1: one page pixel = one picture pixel, so the stage comes out 1920x1080
    ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
    ctx.route("**/*", only_local)                       # the whole browser context, so popups are covered too
    tab = ctx.new_page()
    errors = []
    tab.on("pageerror", lambda e: errors.append(str(e)))
    tab.goto(page_path.as_uri() + "?capture=1")          # ?capture=1 turns off the live preview and the Play button
    tab.evaluate("document.fonts.ready")
    if errors:
        raise SystemExit("The page has an error: " + errors[0])
    seconds = a.seconds or tab.evaluate("window.SECONDS || 4")
    if a.sound:
        # The page makes its sound once, right after it loads (one sound per page load keeps it the same every time).
        r = tab.evaluate("window.soundForCapture()")
        wav = here / "out" / f"{name}.wav"
        wav.write_bytes(base64.b64decode(r["wav"]))
        peak = r["peak"]
        print(f"sound: out/{name}.wav, loudest point {peak:.1f} dB (0 is the most a file can hold)")
        if peak > 0:
            print("  too loud: the loudest parts were cut off in the file (clipping). Turn VOLUME down in music.js, and keep your speakers low")
        elif peak > -1:
            print("  that's very loud: turn VOLUME down in music.js (try -6 more), and keep your speakers low")
    total = round(seconds * a.fps)
    stage = tab.locator("#stage")
    for i in range(total):
        tab.evaluate("t => window.render(t)", i / a.fps)
        stage.screenshot(path=str(frames / f"f{i:05d}.png"))
    browser.close()
shot = time.time() - start

cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", str(frames / "f%05d.png")]
if wav:
    cmd += ["-i", str(wav), "-shortest", "-c:a", "aac", "-b:a", "192k"]
cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(a.fps), str(here / "out" / f"{name}.mp4")]
subprocess.run(cmd, check=True)
print(f"{total} frames, {seconds}s of video, {shot:.1f}s capturing ({total/shot:.1f} frames/s), "
      f"{time.time()-start:.1f}s total -> out/{name}.mp4")
