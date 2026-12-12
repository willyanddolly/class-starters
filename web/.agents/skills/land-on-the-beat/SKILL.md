---
name: land-on-the-beat
description: Make the character land on the beats of a song or the words of a voice, from a list of times. Use when they want motion that follows their own music.
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Land on the beat

1. `python3 make_jingle.py` makes the kit's test tune and its `beats.json`.
2. `BEATS` at the top of `beat.js` must match `beats.json` (a page opened from a file often can't read other files). Edit one, copy to the other.
3. **Their own song:** tap along and write down the seconds, or use word times from Whisper (the lyric video kit's `time-lyrics` skill shows how). Any list of times works: beats, or when each word starts.
4. `.venv/bin/python capture.py beat.html --seconds 8 --fps 30 --audio their-song.mp3`.
5. A tempo guessed by ear drifts off the beat (`MISTAKE = "byear"` shows it); a list of real times doesn't.
