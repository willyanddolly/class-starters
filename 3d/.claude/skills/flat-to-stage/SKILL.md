---
name: flat-to-stage
description: Make the flat hop turn into the 3D stage partway through (switch.html), so a flat drawing "pops" into 3D. Use when they want the moment a page becomes a stage.
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Flat to stage

- `switch.html` shows the flat hop, then cuts to the stage at `SWITCH_AT` (in `switch.js`); try 2, or 4.5.
- The stage starts straight-on, with the character as big and as low as in the flat hop, so the cut reads as the page turning into a stage. Those numbers are the `STAGE` block in `switch.html`.
- **The last flat frame and the first 3D frame must match,** or the cut jumps: take a still just before and just after `SWITCH_AT` and compare them.
- Sound (optional): copy the web kit's tune next to it and add `--audio jingle.wav`.
