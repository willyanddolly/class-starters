---
name: write-the-score
description: Put every sound in one list of times (the score), so the picture and the sound share one clock. Use when they want to change the tune, the beat, or when things happen.
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Write the score

- Every time goes in `SCORE` in `score.js`: `[seconds, what, extra]`, e.g. `[0.5, "kick"]`, `[1.0, "note", "C5"]`, `[4.5, "sfx", "coin"]`. The picture (`page.js`) and the sound (`music.js`) both read it.
- **One clock.** Never give the sound its own list of times, and don't switch to Tone's Transport: two clocks drift apart (`MISTAKE = "twoclocks"` shows it).
- **Leave gaps.** A tune with every gap filled runs together (`"nogaps"`).
- Change one time, reload the page (or capture with `--sound`), listen.
- `render(t)` depends only on `t` and `SCORE`: no `requestAnimationFrame`, `Date.now()`, `Math.random()` or CSS transitions inside it.
