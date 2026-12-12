---
name: your-drawing-on-stage
description: Stand the person's own drawing on the 3D stage as a paper cut-out. Use when they say "help me set my drawing on the stage".
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Your drawing on the stage

1. **Whose drawing is it?** If they didn't draw it themselves (including one a helper or a website made), check it first, every time: `python3 check-svg.py their.svg`. Never work around a refusal.
2. It needs a `viewBox` and `data-ground="x,y"` (between the feet) on its `<svg>` line. Offer to add it, and show them the line.
3. `python3 embed.py NAME their.svg`, then a `{ skin: "NAME", ... }` line in `CHARACTERS` in `stage.js`. Capture, look.
4. Code stays in the .js files; characters go in through `embed.py` only. Don't redraw their art.
