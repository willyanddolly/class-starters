---
name: your-drawing-in-3d
description: Turn the person's own SVG drawing into a thick 3D "cookie" character. Use when they say "make my drawing 3D" or want their own character in the kit's videos.
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Your drawing in 3D

1. **Whose drawing is it?** If they didn't draw it themselves (a helper, a website, a friend made it), it's a small program until it's checked. `cookie.py` runs `check-svg.py` first and stops if it refuses. **Never work around a refusal.** Say it's one layer of care, not a guarantee, and that they should only use files they trust.
2. `python3 cookie.py their-drawing.svg` → `mine.json` (numbers and colors only; `cookie3d.js` reads only this, never the SVG).
3. **Read what it skipped** (arcs, text, gradients) and tell them; let them decide whether to redraw. Never redraw their art for them.
4. One still of `cookie.html`, then a video if they like it.
5. The first filled shape is the body; later shapes are thin pieces on the front (a face); unfilled lines become tubes. `THICK` in `cookie.js` sets how thick.
