---
name: keep-it-the-same
description: Check that the same score makes the same sound, run to run, with compare.py. Use after changes, or when someone says "it sounded different last time".
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Keep it the same

1. Copy `out/page.wav` to `out/first.wav`, run `capture.py page.html --sound` again, then `python3 compare.py out/first.wav out/page.wav`: it says `same`, or where they part.
2. A browser can round a very few samples one step differently (1 in 32768, far too small to hear); `compare.py` allows for that.
3. Change one time in `score.js`, run, compare: it tells you where the change is.
