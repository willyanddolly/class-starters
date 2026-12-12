---
name: check-the-sound
description: The checks that caught real mistakes in this kit, its MISTAKE switches, and keeping it kind to ears. Use after any change to the score, the effects or the volume.
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Check the sound

| Look or listen for | Why | Fix | See it on purpose |
|---|---|---|---|
| The picture drifts ahead of the sound | Two clocks | One list of times, read by both | `MISTAKE = "twoclocks"` |
| The tune runs together | Every gap filled | Leave rests | `"nogaps"` |
| It sounds different every time | No saved seed | Keep `SEED` | `"noseed"` |
| Too loud | `VOLUME` turned up | Read the peak line: below about -3 dB; above -1 dB it warns | (no switch: read the peak) |
| A whole line of code silently not running | A note at the end of a code line commented out the rest | Notes on their own line | |

- Kind to ears: test with speakers or headphones low; the limiter is one layer of care, not a guarantee (fast hits can get past it).
- Set `MISTAKE` back to `""` after. Give paths; don't play the sound for them. Never say "safe" or "secure".
