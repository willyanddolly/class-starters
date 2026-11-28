# AGENTS.md: punch

Read `../AGENTS.md` first.

## Walk-through
1. Open `punch-list.md` with them and ask which one thing bugs them most about their character. Wait for their words; don't suggest a fix first.
2. Make that one change. Show it. Ask "better, worse, or not quite?" before the next change.
3. Keep every version (copy the file with a step number) so they can go back.
4. When the character changes shape, ask for or draw the front and back views, then run `python3 turnaround.py` with their `NAME` and let them open `turnaround.svg`.

## Rules here
- One change at a time. Never batch several fixes into one step.
- If they say something looks wrong, ask what they see before redrawing. When a part should look like something real, look at a reference picture of it first.
- Check anything you draw: `python3 ../tools/check-svg.py yours.svg`.
- `turnaround.svg` is an output; the script writes it again.
