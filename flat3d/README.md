# flat3d: From Flat to 3D

Take a flat drawing and stand it up in 3D. It still looks like your drawing: flat colors and a dark outline. It just has a back now, and a side. Record a few seconds of it, and drop the clip into any video you're making, in any editor.

## What you can make with this
From part one, "From Flat to 3D: Your Character":
- A mascot for your channel that hops onto the screen.
- Your kid's drawing, standing up and turning round.
- A character for your game, or your lyric video.

From part two, "From Flat to 3D: Stage and Song":
- A title that pops up like a pop-up book.
- Your drawing on a stage, counting along with the music.
- A short song video that's all yours.

You don't need to make your whole video this way. A few seconds of 3D drop into the video you're already making, in any editor.

**How the classes work: mistake, fix, your turn.** Every lesson is a mistake we really made. You see it, then the fix, then it's your turn: this kit has the same mistakes built in, behind a switch (`MISTAKE` in `check.js` for part one and in `onemore.js` for part two, below), so you can make each one on purpose, watch it break, and fix it.

This is the kit for both "From Flat to 3D" classes: part one, "Your Character", and part two, "Stage and Song". It builds on The Paper Stage class (paper cut-outs on a stage), but you don't need that one.

## What's here
| File | What it is |
|---|---|
| `chars.js` | The pumpkin, the doodle-bug and the ghost in 3D, built from simple shapes. Start here. |
| `check.html` / `check.js` | Look before anything moves: front, 3/4, side, back, black shapes, and the class's mistakes and fixes, one per second. |
| `hop.html` / `hop.js` | The whole thing, once: a paper-flat drawing turns, puffs up round, and hops. Six seconds. |
| `cookie.py` | Your own drawing (an SVG) into points, like a cookie cut from dough. Checks the SVG first. |
| `cookie3d.js` | Your cookie as a character (`makeCookie`), for `cookie.html` and `onemore.js`. |
| `cookie.html` / `cookie.js` | Your cookie in 3D, turning so you see every side. |
| `onemore.html` / `onemore.js` | Your own version of "One More on the Wall" (part two's last lesson): a pop-up page, a stage, tally marks on the counts, friends hopping in, all on one clock. |
| `song.js` | The song's timing list: when each line and each sung word starts. Using your own song? Put its times here. |
| `capture.py` | Records a page to a video, a see-through clip (`--clear`), or one picture (`--still`). |
| `vendor/three/` | Three.js, the free 3D library the pages use (MIT license). Copied in, so nothing loads from the internet. |

## Set up (once)
**New to the terminal?** The class "First Steps" (the `start/` folder) shows how to open one, find a folder, and run a script.

Needs Python 3 and ffmpeg. In this folder:
```
python3 -m venv .venv
.venv/bin/pip install playwright==1.65.2
.venv/bin/playwright install chromium
```
The last line downloads a Chromium of about 150 MB. If you already have Chromium or Chrome installed, skip it and add `--chromium /usr/bin/chromium` (your path) to the run commands below, as they show. Already did the setup for the web class (`../web/`)? Then skip all three lines and type `../web/.venv/bin/python` wherever this page says `.venv/bin/python`.

**On a Mac:** the same three lines work in Terminal. Install ffmpeg your usual way (for example from ffmpeg.org). Leave out `--chromium` in the run commands unless you know your Chromium's path.

**On Windows:** in PowerShell, the same steps are `python -m venv .venv`, then `.venv\Scripts\pip install playwright==1.65.2`, then `.venv\Scripts\playwright install chromium`. Wherever this page says `.venv/bin/python`, type `.venv\Scripts\python`, and `python` instead of `python3`. Leave out `--chromium`. ffmpeg comes from ffmpeg.org (its Windows builds page). We made and tested this kit on Linux; on a Mac or Windows the steps are the same in spirit, and the First Steps class has more on each.

Type the lines exactly as written, and never use `sudo` for this. If it stops with "No usable sandbox", use your system's Chromium (`--chromium /usr/bin/chromium`). Never turn the sandbox off.

**Why does `capture.py` run its own little server?** A page opened from a file can't load 3D module files; the browser blocks it. So `capture.py` serves this folder on your own computer only (`127.0.0.1`) while it works, then stops.

For a **live preview**, run this **inside the `flat3d` folder only** (never in your home folder or Downloads):
```
python3 -m http.server --bind 127.0.0.1
```
then open `http://127.0.0.1:8000/check.html` (or `hop.html`, `cookie.html`) in a browser. `127.0.0.1` means "this computer only". Stop it with Ctrl+C.

## Run it
```
.venv/bin/python capture.py hop.html --seconds 6 --chromium /usr/bin/chromium            # -> out/hop.mp4
.venv/bin/python capture.py hop.html --seconds 6 --clear --chromium /usr/bin/chromium    # -> out/hop.webm, see-through
.venv/bin/python capture.py check.html --still 2 --chromium /usr/bin/chromium            # -> out/check-2s.png, one picture
```
Leave out `--chromium /usr/bin/chromium` if you installed Playwright's own browser.

**No usable graphics chip?** Add `--flag=--use-angle=swiftshader --flag=--enable-unsafe-swiftshader` to the command. Chromium then draws in software: much slower, same kind of picture. Those two are the only switches `capture.py` accepts; it stops with a message for anything else, and it never turns the sandbox off.

**One picture first.** Checking a color or a pose? Take one still (`--still`). It takes a second or two. Recording a whole video to check one look takes much longer.

## Your own version of the video
`onemore.html` runs everything on one clock, the song's times in `song.js`. Take one still first, then record it with the song:
```
.venv/bin/python capture.py onemore.html --still 16 --chromium /usr/bin/chromium
.venv/bin/python capture.py onemore.html --seconds 162.8 --audio the-song.mp3 --chromium /usr/bin/chromium
```
2 minutes 43 seconds of video took about 11 minutes to record on our computer. Change `STAR`, the colors, the camera stops in `SHOTS`, or the counts in `COUNTS`. Where to get the song file, and the simple rules for using it: the class description (part two). It isn't in the kit.

- **Your own drawing as the star:** run `python3 cookie.py your-drawing.svg`, then set `STAR = makeCookie` in `onemore.js`.
- **Just a piece** (the pop, for a title): `--start` and `--seconds` pick the part, and `--name` keeps it from replacing your whole video:
  `.venv/bin/python capture.py onemore.html --start 13.5 --seconds 6 --audio the-song.mp3 --name pop --chromium /usr/bin/chromium` -> `out/pop.mp4`
- **Part one's mistakes, on purpose:** set `MISTAKE` near the top of `check.js` to `"nolight"` (the black screen), `"soft"` (dark and muddy, no outline) or `"nofill"` (shadows like black holes), and take one still at 0 to 3 seconds: `.venv/bin/python capture.py check.html --still 1 --chromium /usr/bin/chromium`. Set it back to `""` after.
- **Part two's mistakes, on purpose:** set `MISTAKE` near the top of `onemore.js` to one of these, take one still at the time given (`--still 16`, and so on), and see what it looks like: `"wall"` or `"hidden"` at 16, `"leftover"` at 23, `"behind"` at 38, `"sunk"` at 60 (the doodle-bug hops in at 55). Each shows only once its part of the song has started. Set it back to `""` after.

## Your own drawing
1. Draw it as an SVG (Inkscape is free), or use `yours.svg` (in this folder) to try it out.
2. If you didn't draw it yourself (a helper, a website, a friend), it's a small program until it's checked. `cookie.py` runs the kit's checker first and stops if the checker refuses it. That's one layer of care, not a guarantee. Only use files you trust.
3. `python3 cookie.py yours.svg` writes `mine.json`: just numbers and colors.
4. Open `cookie.html` in the live preview, or record it: `.venv/bin/python capture.py cookie.html --seconds 6 --chromium /usr/bin/chromium`.

The first filled shape is the cookie's body. Shapes after it are thin pieces on the front (a face). Lines with no fill become tubes: on the front if they're mostly inside the body (a rib), through the middle if they stick out (a stem). `cookie.py` can't read arcs (the `A` command), text or gradients; it tells you what it skipped.

**Traced from paper?** Anything the color of the paper becomes a hole, and the cookie is cut right through there: you'll see the background through it. Fill those parts in before you trace. A gap you drew closed stays solid, and thin lines vanish when it's shrunk. The Shapes That Remember class (its `svg/` folder) shows how to trace, and how to get the tracer's file past the checker.

## Use it in your own video
Record with `--clear` for a see-through background. You get a `.webm` file. Drop it on a track above your video in a video editor, and slide it to where you want it. Free editors that read it include Kdenlive and Shotcut. (Not every editor keeps the see-through part; if yours shows black, record without `--clear` and use the editor's own keying, or try another editor.)

One honest note: for a single quick title, an editor's own 3D text is faster. This kit is for your own character, looking the same every time.

## Try it
1. In `chars.js`, change the pumpkin's `ORANGE` to another color. Take one still of `check.html`.
2. In `hop.js`, change `WHO = makeDoodlebug` to `makePumpkin`. Record it.
3. In `cookie3d.js`, change `THICK` from `0.45` to `0.15`, then take one still of `cookie.html`. A thin cookie, or a thick one?
4. Run `cookie.py` on your own drawing.

## Tools
**We used:** Three.js in a web browser, Playwright to take the pictures, ffmpeg to join them.
**Others that do the same job (free):** Blender (its own class in this series, Cookie-Cutter 3D), Godot, A-Frame, Babylon.js.

## Make it count
*Rough is fine. Make it with care.* Stand up something only you would draw.
