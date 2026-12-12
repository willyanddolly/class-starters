---
name: sound-effects
description: Make the person's own sound effects from numbers (jsfxr presets with a seed). Use when they want a new zap, coin, jump or tone in their score.
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Sound effects from numbers

1. New effects go in `PRESETS` in `sfx.js`: a kind (`pickupCoin`, `jump`, `tone`, ...), a seed, and any numbers to change (`p_base_freq`, ...).
2. Add it to the score: `[3.0, "sfx", "zap"]`.
3. **Keep `SEED` fixed**, so it sounds the same every time (`MISTAKE = "noseed"` shows the opposite).
4. Ask before adding a recording or a sample: whose is it, may they use it? Never fetch sample packs or sounds from the internet.
5. No AudioWorklet effects (`BitCrusher` and the like): they fail on a page opened as a file.
