# web: Video From a Web Page

A video is a stack of pictures. Here every picture is a web page, drawn for one exact moment.

## What you can make with this
For the videos you make (explainers, lyric videos, how-to videos), a little motion helps:
- A character that hops in.
- A bounce on every beat.
- A clip you drop into your video, in any editor.

The kit captures a web page, picture by picture, and joins the pictures into a short video. You don't need to know how to build websites, and you don't need to make your whole video this way.

**How the classes work: mistake, fix, your turn.** Every lesson starts with a mistake: Willy makes it in the comic, then the class shows the fix. Then it's your turn: this kit has the mistakes built in, behind a switch (`MISTAKE`, below), so you can make each one on purpose, see what goes wrong, and fix it.

## The idea
`hop.html` and `beat.html` each define `window.render = (t) => {...}`. Give it a time in seconds and it sets the whole scene for that moment. It reads no clock and has no animation running on its own, so the same `t` always gives the same picture. `capture.py` opens the page in a headless (no window) Chromium, calls `render(0)`, `render(1/30)`, `render(2/30)` ..., takes a picture of the stage each time, and ffmpeg joins them into `out/hop.mp4` (1920x1080, H.264).

Opened in a normal browser, `hop.html` also plays live as a preview. `capture.py` adds `?capture=1` to the address, which turns that preview loop off.

## What's here
| File | What it is |
|---|---|
| `hop.html` + `hop.js` | A character hops: squash, arc, settle. 4 seconds. `hop.html` holds the stage, the drawings and the empty `mine` box; `hop.js` holds the code, and **the settings (`HOP_HEIGHT`, `EASE`, `CHARACTER`, ...) are at the top of `hop.js`**. The doodle-bug (from `../act2/doodlebug.svg`) is big and in the middle. |
| `beat.html` + `beat.js` | The same character bounces on every time listed in `beats.json`. 8 seconds. Settings (`BEATS`, `CHARACTER`) are at the top of `beat.js`. |
| `beats.json` | When the beats land, in seconds. Copied into `beat.js` (see "Beats"). |
| `make_jingle.py` | Writes `jingle.wav`, a made-up 8-second tune, and `beats.json` to match. Original: sine waves and a little noise, no samples. |
| `capture.py` | Turns any page that defines `window.render(t)` into an mp4. **The class path.** |

## Set up (once)
**New to the terminal?** The `start/` folder and its class, "First Steps", show how to open one, find your way to a folder, and run a script.

Needs Python 3 and ffmpeg.
```
python3 -m venv .venv
.venv/bin/pip install playwright==1.65.2
.venv/bin/playwright install chromium
```
The last line downloads a Chromium of about 150 MB. If you already have Chromium or Chrome installed, skip it and add `--chromium /usr/bin/chromium` (your path) to the run commands below.

Type the install lines exactly as written. Never use `sudo` for any of this. The version number is pinned on purpose: it is the one this kit was tested with. If `playwright install` ever says it needs `install-deps` (which wants `sudo`), don't run that; use `--chromium /usr/bin/chromium` with the browser you already have instead. If it stops with "No usable sandbox", use your system's Chromium (`--chromium /usr/bin/chromium`). Never turn the sandbox off, and never change system settings with `sudo` to get past it.

## Run it
```
.venv/bin/python capture.py hop.html --seconds 4 --fps 30
python3 make_jingle.py
.venv/bin/python capture.py beat.html --seconds 8 --fps 30 --audio jingle.wav
```
`capture.py` keeps Chromium's sandbox on and is set up to let the page load only things from its own folder on your computer (it stops the rest, even another folder, and says so when it does). Each run prints the frame count and how long it took (about 15 frames a second here). Open `out/hop.mp4` and `out/beat.mp4`. `--audio` puts any sound file under a video.

## The parts of the page
- **Move a part by name.** `movePart("antenna-left", { rot: 20 })` turns the part named `antenna-left` 20 degrees around its pivot. It also takes `dx`, `dy`, `sx`, `sy`. The page uses it for the antennae (they trail the body by `ANTENNA_LAG` seconds) and for blinks (the eyes squash shut at each time in `BLINKS`). A part the character doesn't have is skipped. These are the same part names as `act2/`.
- **Swap the character.** At the top of `hop.js`, `const CHARACTER = "doodlebug"`. Change it to `"ghost"` (from `../act2/ghost.svg`, a hump and two dots) and run again. For your own, paste your SVG into the empty `mine` box in `hop.html` (your drawing still goes in the .html) and set `CHARACTER = "mine"` in `hop.js`. It needs `data-ground="x,y"` (between its feet) on the `<svg>` line to stand on the floor, and `data-pivot` on parts that move. **If you didn't draw it yourself, including one a helper or a website made, check it first, every time:** `python3 ../tools/check-svg.py yours.svg`. The page also removes anything that isn't a plain shape or text before it uses your drawing, but the check tells you why. The page keeps its own code in a separate .js file and is set up not to run code from inside the page. That's one layer of care, not a guarantee: you're in charge of your computer, so check what you paste (`python3 ../tools/check-svg.py yours.svg`) and only run files you trust. One thing the page can't tell apart: on a file opened from your computer, a `<script src>` pointing at a `.js` file already on your computer would still load; the check refuses any `</template>`, which is how it would get in.
- **Easing.** `const EASE = true;` makes the squash and the slide start slow and end slow. `false` gives even steps, the robot version.
- **Beats.** `BEATS` at the top of `beat.js` is a copy of `beats.json`, because a page opened from a file often can't read other files. Edit the list in either place; the page is what counts.

## Try it
1. In `hop.js`, change `HOP_HEIGHT` from 150 to 300 (or `HOP_DIST` to 400). Run again.
2. Run `capture.py hop.html` twice and compare the two videos (or `md5sum build/frames/*.png` after each run). Same numbers in, same pictures out.
3. Put your own SVG in: check it first (`python3 ../tools/check-svg.py yours.svg`), then paste it into the `mine` box in `hop.html`, set `CHARACTER = "mine"` in `hop.js`, run again. Try `"ghost"` first.
4. Tap your own beat times: write the seconds into `BEATS` in `beat.js` (tap along to any sound and note when). Run `capture.py beat.html --audio your-sound.mp3`.

Also: `EASE = false` (even steps), `ANTENNA_LAG = 0` (stiff antennae), a new time in `BLINKS`.

## The class's mistakes, on purpose
Set `MISTAKE` near the top of the file to one of these, capture, look, then set it back to `""`.

| File | `MISTAKE` | Lesson | What goes wrong |
|---|---|---|---|
| `hop.js` | `"record"` | 2, Jump to each moment | The page follows the real clock instead of jumping to each moment. Capture twice: the two videos come out different, with steps skipped. |
| `hop.js` | `"unnamed"` | 3, Bring your character | The drawing's parts lose their names, so the page can't find them: the antennae stay stiff and the eyes never blink. |
| `hop.js` | `"even"` | 4, Ease it | Even steps, no easing: the hop starts and stops dead, like a robot. |
| `beat.js` | `"byear"` | 5, On the beat | A tempo guessed by ear (a bounce every 0.54 s) instead of the list of times: the bounces drift off the beat. |

## Keep it repeatable
No `requestAnimationFrame`, `Date.now()`, `Math.random()` or CSS transitions inside `render`. They run on their own clock, so frames come out different each time. Need randomness? Use a fixed-seed formula of `t`.

## Tools
**We used:** Python, Playwright (drives a headless Chromium), ffmpeg, and a plain web page. The jingle is Python's `wave` module.

## Other tools that do this job
Free and open source: **Puppeteer** (same screenshot idea, in JavaScript), **HyperFrames**, **Motion Canvas** and **Revideo** (both make video from code). **Remotion** is popular, but its license is not open source (free for some uses, paid for others), so read it before you rely on it. **GSAP** is a free animation library, but it is proprietary, not open source. It can be driven by time too.
