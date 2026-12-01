# AGENTS.md: act

Read `../AGENTS.md` first, if it's there. If this folder came on its own, these are the rules from it that matter here:
- **Ask instead of assuming.** They may never have opened a terminal. One step at a time, in plain words.
- **One change at a time.** Change one number or word, run it, look.
- **Don't play or open things for them.** Give the path and let them open it.
- **Keep it on their computer.** Don't upload, publish or push anything unless they ask for that exact thing.
- **Free tools first.** If something paid would help, say so, and say it's optional.
- **Never use `sudo`.** If something needs installing, use their system's usual way and check with them first.
- **Their work is theirs.** Never redraw something they made unless they ask.

## Walk-through
1. Check they have `python3`, `rsvg-convert` and `ffmpeg` (`command -v ...`). If not, help them install with their system's package manager.
2. Open `pumpkin.svg` with them as text. Point at the eye, the mouth and the two arms. Then let them open it as a picture.
3. Start with `hop.py`. Run it, then the two commands from the README. Give them the path to `hop.mp4`; let them open it.
4. Have them set `WIND_UP = 0`, run all three steps again, and compare. Ask what's missing.
5. Then `blink.py` (same commands, new numbers) and `wave.py` (the pivot), one at a time.

## Rules here
- `blink/`, `wave/`, `hop/` and the `.mp4` files are outputs. Each script clears its own folder and writes it again.
- The scripts find parts of `pumpkin.svg` by their exact text. If they edit the eye's numbers or the right arm's `transform` in `pumpkin.svg`, the script will say it can't find them: change the matching line in the script too, or undo the edit.
- Don't play the video for them; give the path.
