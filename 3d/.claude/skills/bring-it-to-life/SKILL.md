---
name: bring-it-to-life
description: Change the camera, the light and the wobble to make the stage feel alive, one setting at a time. Use when the stage looks flat or stiff.
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Bring it to life

- One setting at a time in the `SETTINGS` block of `stage.js`, then capture and look:
  - `CAMERA_ORBIT`: 0 is flat; 50 swings round and shows the depth.
  - `LIGHT_ANGLE`: 35 against -35, the shadow switches sides.
  - `WOBBLE`: 0 a statue, 2.5 cardboard charm, 10 a boat in a storm.
- `../web/.venv/bin/python stills.py` writes one picture per value to `build/settings/`, to compare side by side: pictures first, video after.
