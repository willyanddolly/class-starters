---
name: first-capture
description: Set up the web-page video kit and make the person's first video (the doodle-bug hop), then a second capture to show the pictures come out the same. Use at the start.
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# First capture

1. Check `python3` and `ffmpeg` (`command -v ...`). Set up the `.venv` from the README's lines only (`playwright==1.65.2`, pinned). The Chromium download is large: say so first, and offer `--chromium /usr/bin/chromium` if they already have one. Never `sudo`; if Playwright asks for `install-deps`, use `--chromium`.
2. `.venv/bin/python capture.py hop.html --seconds 4 --fps 30` → `out/hop.mp4`. Give the path; let them open it. Don't play it for them.
3. **Capture it twice and compare** (`md5sum build/frames/*.png` after each run): the same numbers in, the same pictures out. That's the point of jumping to each moment instead of recording the screen.
4. Then one try-it at a time (README "Try it"): one number at the top of `hop.js`, one capture, look.

If capture stops with "No usable sandbox": use the system Chromium. Never turn the sandbox off.
