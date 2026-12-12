---
name: check-the-page
description: The checks that caught real mistakes in this kit, and its MISTAKE switches that show each one on purpose. Use after any change to a page and before a long capture.
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Check the page

| Look for | Why | Fix | See it on purpose |
|---|---|---|---|
| Two captures come out different, steps skipped | The page follows the real clock | `render(t)` depends only on `t`: no `requestAnimationFrame`, `Date.now()`, `Math.random()` or CSS transitions inside it (randomness: a fixed formula of `t`) | `MISTAKE = "record"` in `hop.js` |
| Antennae stiff, eyes never blink | The drawing's parts have no names, so the page can't find them | `<g id="...">` with `data-pivot` on each moving part | `"unnamed"` |
| A move that starts and stops dead | No easing | `EASE = true` | `"even"` |
| Bounces drifting off the beat | A tempo guessed by ear | A list of real times in `BEATS` | `"byear"` in `beat.js` |
| The live preview cuts a later hop short | `LOOP_SECONDS` only sets the preview's length | Keep it longer than the hop | |
| A whole line of code silently not running | A note at the end of a code line commented out the rest | Notes on their own line | |

- Set `MISTAKE` back to `""` after.
- Compare decoded pictures, not file bytes (PNG files carry timestamps).
- Give paths; don't play the video for them.
