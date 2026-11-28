# AGENTS.md: move

Read `../AGENTS.md` first.

## Walk-through
1. Check they have `python3`, `rsvg-convert` and `ffmpeg` (`command -v ...`). If not, help them install with their system's package manager.
2. Run `python3 flip.py`. Show them `frames/`: 60 small SVG files. Open the first and the last as pictures.
3. Run the `rsvg-convert` loop: each page becomes a PNG.
4. Run the `ffmpeg` line. Give them the path to `flip.mp4`; let them open it.
5. Change one number in `flip.py`, then run all three steps again.

## Rules here
- `frames/` and `flip.mp4` are outputs. It's fine to delete them and run again.
- Don't play the video for them; give the path.
