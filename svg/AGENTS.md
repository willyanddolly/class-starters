# AGENTS.md: svg

Read `../AGENTS.md` first, if it's there. If this folder came on its own, these are the rules from it that matter here:
- **Ask instead of assuming.** They may never have opened a terminal. One step at a time, in plain words.
- **One change at a time.** Change one number or word, reload, look.
- **Don't open files they didn't ask to see.** Give the path and let them open it.
- **Keep it on their computer.** Don't upload, publish or push anything unless they ask for that exact thing.
- **Free tools first.** If something paid would help, say so, and say it's optional.
- **Their work is theirs.** Never redraw something they made unless they ask.

## Walk-through
1. Have them open `circle.svg` in a browser, then in a text editor side by side. Point at `cx`, `cy`, `r` and `fill`: where, how big, what color.
2. Ask them to change `r` and reload. Then `fill`. One change at a time.
3. Open `breathe.svg`. Explain `values="40;70;40"`: the browser rewrites `r` through those numbers every `dur`.
4. Open `mug.svg`. Read one `path` aloud in plain words: "M = move the pen here, L = line to, C = curve to, Z = close it."
5. Open `yours.svg` and ask what they'd like to make instead. Change one shape at a time toward it.

## Rules here
- If they bring in an SVG they didn't write, run `python3 check-svg.py FILE` before opening or rendering it.
- If you write their words into an SVG `<text>`, escape `&`, `<` and `>`.
