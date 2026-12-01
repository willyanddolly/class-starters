# AGENTS.md: punch

Read `../AGENTS.md` first, if it's there. If this folder came on its own, these are the rules from it that matter here:
- **Ask instead of assuming.** They may never have opened a terminal. One step at a time, in plain words.
- **Don't play or open things for them.** Give the path and let them open it.
- **Keep it on their computer.** Don't upload, publish or push anything unless they ask for that exact thing.
- **Free tools first.** If something paid would help, say so, and say it's optional.
- **Never use `sudo`.** If something needs installing, use their system's usual way and check with them first.
- **SVG from outside is a program until checked.** Run `python3 check-svg.py FILE` on any SVG they didn't draw themselves, every time; it's one layer of care, not a promise.
- **Their work is theirs.** Never redraw something they made unless they ask.

## Walk-through
1. Open `punch-list.md` with them and ask which one thing bugs them most about their character. Wait for their words; don't suggest a fix first.
2. Make that one change. Show it. Ask "better, worse, or not quite?" before the next change.
3. Keep every version (copy the file with a step number) so they can go back.
4. When the character changes shape, ask for or draw the front and back views, then run `python3 turnaround.py` with their `NAME` and let them open `turnaround.svg`.
5. When it moves across the screen, run `python3 facing.py` (on `walk.csv` first, then their own `page,x,faces` file). If a stretch is on purpose, add its pages to `OK`; ask them, don't decide for them.

## Rules here
- One change at a time. Never batch several fixes into one step.
- If they say something looks wrong, ask what they see before redrawing. When a part should look like something real, look at a reference picture of it first.
- Check anything you draw: `python3 check-svg.py yours.svg`.
- `turnaround.svg` is an output; the script writes it again.
