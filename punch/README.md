# punch: Punch It Up

How the doodle-bug went from a marker sketch to a finished character, one request at a time, and the same six moves for yours.

## What's here
| File | What it is |
|---|---|
| `punch-list.md` | **Start here.** The six moves, with what to ask yourself and what to say to a helper. |
| `before.svg` | The doodle-bug before the punch-up: from a marker sketch, whiskers and paddle feet. |
| `after.svg` | After: an ant's body, a mantis's arms, tiny feet, one green, one line. (The same file as `act2/doodlebug.svg`.) |
| `after-front.svg`, `after-back.svg` | The same character from the front and from behind. |
| `turnaround.py` | Check every side in one picture: every view you have, plus each one filled black. |

## Run it
Needs Python 3 and nothing else. To look at the result, any browser or picture viewer opens `.svg`.

```
python3 turnaround.py
```

Then open `turnaround.svg`. Set `NAME = "before"` at the top and run it again: the before has only one side, because nobody drew the others. That's what the punch-up checked.

## Make it yours
1. Put your character here as `yours.svg`. Draw its front and back as `yours-front.svg` and `yours-back.svg`, or ask a helper to.
2. Set `NAME = "yours"` in `turnaround.py` and run it.
3. Pick the one thing that bugs you most, and go down `punch-list.md`.

## Try it
1. Run `turnaround.py` on `after`. Which view reads worst in black?
2. Open `before.svg` and `after.svg` side by side. Name three changes, in plain words.
3. Take one thing away from your character and run it again. Better or worse?

## Tools
**We used:** Python and an AI helper; the polish was done one request at a time. The arms were redrawn from photos of a real mantis.
**Others that do the same job (free):** Inkscape (draw and edit SVG by hand, with layers for each view); Krita (paint your turnaround sheet); a pencil and paper (draw the three views first, then trace them).

## Make it count
*Rough is fine. Make it with care.* Watch it all the way through before you share it. Fix one thing you noticed.
