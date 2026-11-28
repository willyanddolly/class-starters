# stills.py: one picture per setting value, so you can compare them side by side (lesson 3).
# Run from this folder:  ../web/.venv/bin/python stills.py --chromium /usr/bin/chromium      -> build/settings/*.png
# It opens stage.html with one number changed in the page address (stage.html?WOBBLE=10) and photographs one moment.
import argparse, functools, http.server, pathlib, sys, threading
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("--chromium")
ap.add_argument("--flag", action="append", default=[])
a = ap.parse_args()
# Only these extra Chromium switches are accepted (the software-graphics ones in README.md). Anything else stops here.
ALLOWED_FLAGS = {"--use-angle=swiftshader", "--enable-unsafe-swiftshader"}
for fl in a.flag:
    if fl not in ALLOWED_FLAGS:
        sys.exit(f"--flag {fl!r} isn't allowed. This kit only accepts: {', '.join(sorted(ALLOWED_FLAGS))}. "
                 "Switches found elsewhere can turn off Chromium's safety.")

# (setting, value, the moment t in seconds that shows it best)
STILLS = [("CAMERA_ORBIT", 0, 5.6), ("CAMERA_ORBIT", 50, 5.6),
          ("LIGHT_ANGLE", -35, 2.05), ("LIGHT_ANGLE", 0, 2.05), ("LIGHT_ANGLE", 35, 2.05),   # 2.05 s: top of the first hop
          ("WOBBLE", 0, 3.4), ("WOBBLE", 2.5, 3.4), ("WOBBLE", 10, 3.4)]

here = pathlib.Path(__file__).resolve().parent
out = here / "build" / "settings"; out.mkdir(parents=True, exist_ok=True)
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

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(here)))
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as p:
    opts = {"executable_path": a.chromium} if a.chromium else {}
    opts["args"] = a.flag
    opts["chromium_sandbox"] = True                    # keep Chromium's safety sandbox ON
    browser = p.chromium.launch(**opts)
    ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
    ctx.route("**/*", make_only_local(server.server_port))   # the whole browser context, so popups are covered too
    for name, value, t in STILLS:
        tab = ctx.new_page()
        tab.goto(f"http://127.0.0.1:{server.server_port}/stage.html?capture=1&{name}={value}")
        tab.wait_for_function("window.READY === true", timeout=60000)
        tab.evaluate("t => window.render(t)", t)
        tab.locator("#stage").screenshot(path=str(out / f"{name}-{value}.png"))
        tab.close(); print("wrote", f"{name}-{value}.png")
    browser.close()
server.shutdown()
