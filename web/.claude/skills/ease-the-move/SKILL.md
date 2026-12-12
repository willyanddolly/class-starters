---
name: ease-the-move
description: Make a move feel like it has weight, with easing (slow in, slow out), and show the robot version for contrast. Use when a hop or slide looks stiff or mechanical.
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Ease the move

- `const EASE = true;` at the top of `hop.js`: the squash and the slide start slow and end slow. `false` gives even steps.
- Show both: capture with easing off, then on, and let them say which feels alive (`MISTAKE = "even"` shows the robot version on purpose; set it back to `""`).
- Other knobs that add life: `ANTENNA_LAG` (parts trailing the body), `BLINKS` (times the eyes shut).
