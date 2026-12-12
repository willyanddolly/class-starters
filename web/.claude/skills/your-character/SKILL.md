---
name: your-character
description: Put the person's own drawing on the page and make its parts move (antennae, blinks, a hop). Use when they say "help me write a render(t) page for my character" or want their own drawing instead of the doodle-bug.
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Your character on the page

1. **Ask about the character first:** which parts move, and where each one bends. Don't guess pivots.
2. **Whose drawing is it?** If they didn't draw it themselves (including one a helper or a website made), check it first, every time: `python3 check-svg.py yours.svg`. Never work around a refusal. The page is set up not to run code from inside it; that's one layer of care, not the check, and they're in charge of their own computer.
3. Paste the SVG into the `mine` box in `hop.html`; set `CHARACTER = "mine"` in `hop.js`. Try `"ghost"` first if they want to see a swap work.
4. Parts need `<g id="..." data-pivot="x,y">` (the names this page moves: `antenna-left`, `antenna-right`, `tail` (they trail behind the hop) and `eye-left`, `eye-right` (they blink); any part you leave out stays still); the `<svg>` line needs `data-ground="x,y"` (between the feet).
5. **Code goes in the .js file, never in the .html.** No `<script src>` from outside the folder, no CDN links, nothing fetched from the internet.
6. When a helper changes the numbers for them (higher hop, a later start), read back what changed and what it said it couldn't check, then capture and look. Our real helper's answer moved the hop only 0.1 s sooner and said so, and gave the other way too.
