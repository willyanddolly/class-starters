# AGENTS.md: act2

Read `../AGENTS.md` first, if it's there. If this folder came on its own, these are the rules from it that matter here:
- **Ask instead of assuming.** They may never have opened a terminal. One step at a time, in plain words.
- **One change at a time.** Change one number or word, run it, look.
- **Don't play or open things for them.** Give the path and let them open it.
- **Keep it on their computer.** Don't upload, publish or push anything unless they ask for that exact thing.
- **Free tools first.** If something paid would help, say so, and say it's optional.
- **Never use `sudo`.** If something needs installing, use their system's usual way and check with them first.
- **SVG from outside is a program until checked.** Run `python3 check-svg.py FILE` on any SVG they didn't draw themselves, every time; it's one layer of care, not a promise.
- **Their work is theirs.** Never redraw something they made unless they ask.

## Walk-through
1. Check they have `python3`, `rsvg-convert` and `ffmpeg` (`command -v ...`). If not, help them install with their system's package manager.
2. Open `look.py` with them. Change one color in `COLORS`, run `sheet.py`, and let them open `sheet.svg`.
3. Then one lesson at a time: `ease.py`, `stage.py`, `lag.py`, `push.py`, `appeal.py`, `straight.py`. Run it (and the two commands from the README for the videos), give them the path, and let them open it.
4. Set `CHARACTER = "ghost.svg"` and run one script again, so they see the swap work.

## Help me name the parts of my drawing
When they bring their own drawing:
- If it's a photo, help them trace it to SVG (vtracer or potrace), then clean it up together. The checker refuses potrace's file as it comes (a `<!DOCTYPE` line and a `<metadata>` block at the top); delete those two, then check it. Watch for the tracing traps: paper-colored parts are holes, closed gaps stay filled, thin lines vanish when it's shrunk.
- Ask which parts should move and where each one bends. Don't guess the pivots: ask, then check by turning each part 30 degrees in a test picture.
- Wrap each part in `<g id="..." data-pivot="x,y">` using the ids listed in the README. Put head parts inside `<g id="head">`.
- Add `data-ground` (between the feet) and `data-scale` (so it's about 260 px tall in a 640×360 page) to the `<svg>` line.
- Run `python3 check-svg.py yours.svg` before anything renders it.

## If they describe a character instead of drawing one
- Draw it as SVG with the kit's part names and pivots (see "Bring your own" in the README), the way `doodlebug.svg` is built.
- Ask before guessing what each part looks like. Show it, then change one thing at a time.
- Encourage them to try a rough sketch too: rough is fine.
- Run `python3 check-svg.py yours.svg` before anything renders it.

## Rules here
- `ease/`, `lag/`, `straight/`, the `.mp4` files, `stage.svg`, `push.svg` and `appeal.svg` are outputs. Each script writes them again.
- `rig.py` finds parts by `<g id="..." data-pivot="x,y">` exactly. If a part won't move, check that line first.
- Don't play the video for them; give the path.
