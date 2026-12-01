# AGENTS.md: move

Read `../AGENTS.md` first, if it's there. If this folder came on its own, these are the rules from it that matter here:
- **Ask instead of assuming.** They may never have opened a terminal. One step at a time, in plain words.
- **One change at a time.** Change one number or word, run it, look or listen.
- **Don't play or open things for them.** Give the path and let them open it.
- **Keep it on their computer.** Don't upload, publish or push anything unless they ask for that exact thing.
- **Free tools first.** If something paid would help, say so, and say it's optional.
- **Never use `sudo`.** If something needs installing, use their system's usual way and check with them first.
- **Their work is theirs.** Never re-record or rewrite something they made unless they ask.

## Walk-through
1. Check they have `python3`, `rsvg-convert` and `ffmpeg` (`command -v ...`). If not, help them install with their system's package manager.
2. Run `python3 flip.py`. Show them `frames/`: 60 small SVG files. Open the first and the last as pictures.
3. Run the `rsvg-convert` loop: each page becomes a PNG.
4. Run the `ffmpeg` line. Give them the path to `flip.mp4`; let them open it.
5. Change one number in `flip.py`, then run all three steps again.

## Rules here
- `frames/` and `flip.mp4` are outputs. It's fine to delete them and run again.
- Don't play the video for them; give the path.
