---
name: into-your-video
description: Use the page's sound and picture in the person's own video, or make sound for a video they already have. Use when the score is done.
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Into your video

- `capture.py page.html --sound` gives `out/page.mp4` (picture and sound) and `out/page.wav` (sound only). Drop either into any editor: free ones include Kdenlive, Shotcut and OpenShot.
- Sound for their own video: write the moments they want sounds at into `SCORE` (a door at 2.4 s, a coin at 5.0 s), capture with `--sound`, and put the `.wav` under their video in the editor.
- A clip placed in a longer video has to cover its spot plus any crossfade.
- Only sounds they made or have permission for; if any part is AI-made (a song from a music tool), help them label it where they post it.
