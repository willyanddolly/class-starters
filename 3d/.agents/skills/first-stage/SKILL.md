---
name: first-stage
description: Set up the 3D paper-stage kit and make the person's first video: the doodle-bug on a little stage as the camera swings round. Use at the start.
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# First stage

1. `../web/.venv` must exist (`../web/README.md`, pinned `playwright==1.65.2`). Ask whether they have their own Chromium (`--chromium /usr/bin/chromium`). Never `sudo`.
2. Say it takes a minute or so, then `../web/.venv/bin/python capture.py stage.html --seconds 6 --fps 30` → `out/stage.mp4`. Give the path; let them open it.
3. No usable graphics chip: add `--flag=--use-angle=swiftshader --flag=--enable-unsafe-swiftshader` (only those two switches, only with the kit's own pages).
4. Frames matched run to run on our machine; another graphics chip may differ by a pixel. Say so rather than promising identical files.
