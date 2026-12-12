---
name: first-still
description: Get the 3D kit running and show the person their first picture, then their first short video (the doodle-bug hop). Use at the start, or whenever something has to be checked: one still first, never a whole video to check one look.
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# First still, then first video

1. **Setup:** `.venv` must exist in this folder (see `README.md`, Set up; `../web/.venv` works too, if they did the web class's setup). If it doesn't, help them make it, one line at a time. Ask whether they have their own Chromium (then add `--chromium /usr/bin/chromium`).
2. **One still first:** `.venv/bin/python capture.py check.html --still 0 --chromium /usr/bin/chromium` → `out/check-0s.png`. Give the path; let them open it.
3. **Then a short video:** say it takes under a minute, then `capture.py hop.html --seconds 6` → `out/hop.mp4`. Give the path; don't play it for them.
4. **One change at a time** (README "Try it"): one number or one color, one still, look.

If capture stops with "No usable sandbox": use the system Chromium. Never turn the sandbox off, never `sudo`.
