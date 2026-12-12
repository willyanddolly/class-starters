---
name: your-own-version
description: Make the person's own version of the "One More on the Wall" video: their character on the stage, a pop-up page, tally marks on the song's counts, all on one clock. Use when they want a whole music-video piece, or just one part of it (a pop for a title).
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Your own version of the video

- `onemore.html` runs everything from one clock; the song's times are in `song.js`. Their own song: ask for its file, then help them write its times into `song.js` (by ear, or from Whisper word times; the lyric video kit's `time-lyrics` skill shows how).
- **Their character as the star:** `python3 cookie.py their.svg`, then `STAR = makeCookie` in `onemore.js`.
- **One still first** (`--still 16`), then the whole thing with `--audio` (2:43 took about 11 minutes on our computer: say so before starting).
- **Just a piece:** `--start`, `--seconds` and `--name` (so it doesn't replace their whole video).
- Change one thing at a time: `STAR`, the colors, the camera stops in `SHOTS`, the counts in `COUNTS`.
- Ask before recording anything long, give paths, and don't play it for them.
