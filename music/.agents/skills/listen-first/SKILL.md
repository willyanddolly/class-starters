---
name: listen-first
description: Start the music kit with nothing installed: open the page, click Play with sound (volume low), then make its first video with sound. Use at the start.
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Listen first

1. Have them open `page.html` in a browser and click **Play with sound**. Remind them to keep the volume low the first time. (Browsers only play sound after a click.)
2. For the video: check `python3` and `ffmpeg`, then the README's setup lines (the Chromium download is large: say so; offer `--chromium` if they have one). Never `sudo`.
3. `.venv/bin/python capture.py page.html --sound`. **Read the peak line with them** ("loudest point -4.7 dB"): below about -3 dB is comfortable.
4. Give the path to `out/page.mp4`; don't play it for them.
5. The console's blocked "worker" and "AudioContext not allowed to start" messages are expected. Don't loosen the page's rules to hide them.
