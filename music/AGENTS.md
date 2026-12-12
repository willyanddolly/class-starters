# AGENTS.md: music

Read `../AGENTS.md` first.

## Skills (one per step, in `.agents/skills/`)
Helpers find them by themselves: `.agents/skills/` (Codex, Gemini CLI, OpenCode, Copilot, Cursor, Pi) and `.claude/skills/` (Claude Code, the same files). Folders that start with a dot are hidden: in a terminal `ls -a`, in a file manager Ctrl+H (Linux) or Cmd+Shift+. (Mac). Change a skill in `.agents/skills/`, then run `python3 ../tools/sync-skills.py` so both copies match.
`listen-first` · `write-the-score` · `sound-effects` · `keep-it-the-same` · `check-the-sound` · `into-your-video`. Each is a short SKILL.md any helper can read; the walk-through below is the same steps in order.

## Walk-through
1. Start without installing anything: have them open `page.html` in a browser and click **Play with sound**. Remind them to keep the volume low.
2. Then `score.js`: change one time (the coin is a good first one) and reload the page.
3. For the video: check `python3` and `ffmpeg` (`command -v ...`), then the README's setup lines. The Chromium download is large, so say so first, and offer `--chromium` if they already have one. Run `capture.py page.html --sound`, read the peak line with them, and give them the path to `out/page.mp4`.
4. One try-it at a time (README).

## Help me with music for my page
- Put every time in `SCORE` in `score.js`. The picture (`page.js`) and the sound (`music.js`) both read it. Never give the sound its own list of times, and don't switch to the Transport: one clock is the point of this kit.
- `render(t)` depends only on `t` and `SCORE`. No `requestAnimationFrame`, `Date.now()`, `Math.random()` or CSS transitions inside it.
- New sound effects go in `PRESETS` in `sfx.js` (a kind, a seed, any `change`). Keep `SEED` fixed.
- Keep volumes low. After any change to `VOLUME`, run `capture.py --sound` and check the peak line; below about -3 dB.
- Ask before adding a recording or a sample: whose is it, and may they use it? Never fetch sample packs or sounds from the internet.

## Rules here
- **Everything stays in this folder.** No `<script src>` outside it, no CDN links, nothing fetched from the internet, no new packages. If they want a newer Tone.js or jsfxr, that's a choice for them to make knowingly: point at `vendor/README.md`.
- The console shows a blocked "worker" (Tone's helper clock; it falls back to a timer) and an AudioContext "not allowed to start" warning before the click. Both are expected. Don't loosen the page's Content-Security-Policy to hide them.
- No AudioWorklet effects (`BitCrusher` and other worklet-based effects): they fail on a page opened as a file.
- **If capture stops with "No usable sandbox":** use the system Chromium (`--chromium /usr/bin/chromium`). Never turn the sandbox off, and never use `sudo`.
- `out/`, `build/` and `.venv/` are outputs or setup; they are not committed.
- Don't play the sound or the video for them; give the path.
- Don't tell them anything is "safe" or "secure". Say what we did as care, and that they're in charge of their own computer.
