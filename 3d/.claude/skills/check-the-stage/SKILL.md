---
name: check-the-stage
description: The checks that caught real mistakes on the paper stage, and its MISTAKE switches. Use after any change and before a long capture.
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Check the stage

| Look for | Why | Fix | See it on purpose |
|---|---|---|---|
| A thin edge of paper | The camera swung to the side of a flat card | Keep the orbit where the card reads as a figure | `MISTAKE = "side"` |
| The hop looks like flying | No shadows | Shadows on | `"noshadow"` |
| Two cut-outs shimmer where they overlap | Both cards in the same plane | Stand one a little behind | |
| A jump at the flat-to-3D cut | The two halves drifted apart | Match the last flat frame and the first 3D frame | |
| A whole line of code silently not running | A note at the end of a code line commented out the rest | Notes on their own line | |

- Set `MISTAKE` back to `""` after (or use `stage.html?MISTAKE="side"`).
- Never pass `--flag` switches that turn off Chromium's safety. Give paths; don't play the video for them.
