# 3d: Paper Cut-Outs on a 3D Stage

The same idea as `../web/`, one step further: our flat characters become paper cut-outs standing on a small 3D stage. With the camera straight-on it looks flat, like a drawing. Swing the camera and you see the stage has depth, edges and shadows.

## What you can make with this
For the videos you make, a drawing on a little stage can be:
- your title,
- your mascot,
- or the opening of a lyric video.

Your drawing stays flat, like a cardboard cut-out. The camera swings round, and suddenly it has depth. The kit records a short clip you can drop into any video, in any editor. You don't need to make a 3D model, and you don't need to make your whole video this way.

**How the classes work: mistake, fix, your turn.** Every lesson starts with a mistake: Willy makes it in the comic, then the class shows the fix. Then it's your turn: this kit has the mistakes built in, behind a switch (`MISTAKE`, below), so you can make each one on purpose, see what goes wrong, and fix it.

## The idea
`stage.html` defines `window.render(t)`. Give it a time in seconds and it sets the whole scene (camera, light, characters, hop, wobble) and draws it right away. It reads no clock and uses no random numbers, so the same `t` gives the same picture. `capture.py` calls `render(0)`, `render(1/30)` ... and ffmpeg joins the pictures into a video (1920x1080).

## What's here
| File | What it is |
|---|---|
| `stage.html` + `stage.js` | The stage: floor, red curtain, a warm light with soft shadows, a cool fill light, and two paper cut-outs (the doodle-bug and the ghost). **Settings (`CAMERA_ORBIT`, `LIGHT_ANGLE`, `WOBBLE`, ...) are at the top of `stage.js`.** The pictures are in `skins.js`. |
| `switch.html` + `switch.js` | The class 8 flat hop (same look and code as `../web/hop.html`) that CUTS to the 3D stage at `SWITCH_AT` seconds: the flat page becomes a stage. 6 seconds. `SWITCH_AT` is at the top of `switch.js`. |
| `doodlebug.svg`, `ghost.svg` | The two characters, copies of the ones in the Make It Act classes, for `embed.py`. |
| `capture.py` | `../web/capture.py` plus a tiny local web server and a `--flag` option (why below). It only films pages inside this folder, and serves only this folder. |
| `embed.py` | Puts any SVG into `skins.js` as a data URL, so the page needs no other files. |
| `stills.py` | One picture per setting value (`build/settings/`), to compare side by side. |
| `vendor/three/` | Three.js, copied here so nothing is fetched from the internet (where from: see the end). |

## Set up (once)
**New to the terminal?** The `start/` folder and its class, "First Steps", show how to open one, find your way to a folder, and run a script.

Do the setup in `../web/README.md` first: a Python `.venv` with Playwright, and ffmpeg. This folder reuses that `.venv`, so there is nothing to install here.
```
cd ../web
python3 -m venv .venv
.venv/bin/pip install playwright==1.65.2
.venv/bin/playwright install chromium     # skip this if you have Chromium: add --chromium /usr/bin/chromium to the commands below
cd ../3d
```
Type the lines exactly as written, and never use `sudo` for this. If `playwright install` says it needs `install-deps`, don't run that; use `--chromium /usr/bin/chromium` with the browser you already have. If it stops with "No usable sandbox", use your system's Chromium (`--chromium /usr/bin/chromium`). Never turn the sandbox off, and never change system settings with `sudo` to get past it.

**Why does `capture.py` run its own little server?** A page opened from a file can't load 3D module files (`import ... from "three"`); the browser blocks it. So `capture.py` serves this folder on your own computer only (`127.0.0.1`) while it works, then stops. It's set up so nothing leaves your computer.

For a **live preview** instead, run this **inside the `3d` folder only** (never in your home folder or Downloads):
```
python3 -m http.server --bind 127.0.0.1
```
then open `http://127.0.0.1:8000/stage.html` (or `switch.html`) in a browser. It shares that folder with this computer, nobody else (`127.0.0.1` means "this computer only"). Stop it with Ctrl+C.

## Run it
From this folder:
```
../web/.venv/bin/python capture.py stage.html  --seconds 6 --fps 30 --chromium /usr/bin/chromium
../web/.venv/bin/python capture.py switch.html --seconds 6 --fps 30 --chromium /usr/bin/chromium
```
Leave off `--chromium ...` if you ran `playwright install chromium`. The videos are `out/stage.mp4` and `out/switch.mp4`. Each frame is a full 3D picture, so it is slow: **on this machine** a 6-second capture took about 30 to 60 seconds (3 to 6 frames a second). Yours will differ; the capture prints how long it took.

Sound for the switch (optional): `switch.html` is silent. Copy the web kit's tune next to it (`cp ../web/jingle.wav .`, after `python3 ../web/make_jingle.py` if it isn't there yet) and add `--audio jingle.wav` to the command.

**No usable graphics chip?** Add `--flag=--use-angle=swiftshader --flag=--enable-unsafe-swiftshader` to the command. Chromium then draws in software: much slower, same kind of picture. Use this only with the kit's own pages.

**What is `--flag` for?** It passes one switch straight to Chromium, and the only switches this kit needs are the two software-graphics ones above. Don't pass a switch you found somewhere else, and never one that turns off Chromium's safety (anything with `no-sandbox`, `disable-web-security` or `disable-site-isolation` in its name). `capture.py` keeps the sandbox on, accepts only those two switches (it stops with a message for anything else), and blocks every request that leaves your computer.

**Same numbers, same frames.** On our machine, repeated captures gave identical frames (180 of 180 matched). A different graphics chip or driver can differ by a pixel here and there (soft shadow edges, smoothing), so compare your own runs with your own runs.

## Try it
**1. Open the stage.** Run the capture for `stage.html` (or the live preview) and watch: first the camera is straight-on and it looks flat, then it swings round. Find the `SETTINGS` block at the top of `stage.js` and read the comments.

**2. Put a drawing on stage.** The ghost is already there. Swap the doodle-bug for it: `python3 embed.py doodlebug ghost.svg`, then capture again. Now your own: your SVG needs a `viewBox` and `data-ground="x,y"` (the point between the feet) on its `<svg>` line. Traced it from paper? Watch for the tracing traps here most of all: anything the color of the paper is a hole, so on a stage the floor shows through the face (fill those parts in before you trace); a gap you drew closed stays solid; thin lines vanish when it's shrunk. The Shapes That Remember class's `svg/` folder shows how to trace, and how to get the tracer's file past the checker. **If you didn't draw it yourself, including one a helper or a website made, check it first, every time:** `python3 check-svg.py yours.svg`. Then `python3 embed.py mine yours.svg` and change a `skin:` in `CHARACTERS` (in `stage.js`) to `"mine"`. The code is in `.js` files and the page is set up not to run code from inside it. That's one layer of care, not a guarantee: you're in charge of your computer, so check what you paste and only run files you trust. (To get the doodle-bug back: `python3 embed.py doodlebug doodlebug.svg`.)

**3. Bring it to life.** Change one setting at a time, capture, look.
- `CAMERA_ORBIT`: 0 (the camera never moves: flat) against 50 (it swings round and you see the depth). Try -50 or 90.
- `LIGHT_ANGLE`: 35 against -35 (the shadow switches sides). Watch the hop: the shadow pulls away from the feet.
- `WOBBLE`: 0 (a statue), 2.5 (cardboard charm), 10 (a boat in a storm).

For one picture per value to compare side by side: `../web/.venv/bin/python stills.py --chromium /usr/bin/chromium` writes them to `build/settings/`.

**4. Capture, and time it.** Capture `stage.html`, then `switch.html`, and note the seconds each takes. In `switch.js` change `SWITCH_AT` (try 2, or 4.5) and capture again. Run `switch.html` twice and compare: `md5sum build/frames/*.png > a.txt`, run again, `md5sum build/frames/*.png > b.txt`, then `cmp a.txt b.txt` says nothing if they match.

## The class's mistakes, on purpose
Set `MISTAKE` in the `SETTINGS` block of `stage.js` to one of these, capture, look, then set it back to `""`. (Or add it to the address: `stage.html?MISTAKE="side"`.)

| `MISTAKE` | Lesson | What goes wrong |
|---|---|---|
| `"side"` | 2, Paper cut-outs | The camera swings round to the side: the cut-outs turn out to be flat cards, a thin edge of paper. |
| `"noshadow"` | 3, Bring it to life | No shadows: when the doodle-bug hops, it looks like it's flying. |

## How the cut-outs work
Each character is an SVG used as a texture on a flat card. A white paper edge is stamped around the picture in the texture. Behind the card are three paper-colored copies a hair apart, which gives the card thickness. The cards stand on the floor by the `data-ground` point (between the feet), and cast shadows shaped like the picture.

## How the switch works
`switch.html` is the flat hop page with `stage.html` shown in a frame on top of it. Before `SWITCH_AT`, `render(t)` draws the flat hop. From `SWITCH_AT` on it shows the frame and asks the stage to draw its own moment (`t - SWITCH_AT`). The stage starts straight-on, with the doodle-bug about as big and as low in the picture as in the flat hop, so the cut reads as the page turning into a stage; then the camera orbits. The numbers for that framing are the `STAGE` block in `switch.html`.

## Tools we used, and others
| Job | We used | Other free ones |
|---|---|---|
| 3D in the browser | Three.js (MIT license) | Babylon.js (Apache 2.0) |
| A full 3D program, scripted | | Blender (GPL; you can drive it from Python with its `bpy` module) |
| The browser that draws it | Chromium (via Playwright) | Firefox, with the same page opened by hand |
| Joining pictures into video | ffmpeg | any tool that reads numbered PNG files |

## Where the Three.js copy came from
`vendor/three/` holds `three.module.js`, `three.core.js` and `LICENSE` from **Three.js r187 (version 0.187.0)**, MIT license, copyright the three.js authors. We got it with `npm pack three@0.187.0` in a scratch folder and copied `build/three.module.js`, `build/three.core.js` and `LICENSE` out of the package, unchanged. Keep the license file with it. To update, repeat that with a newer version and capture again.

To check your copy is unchanged, compare it with these SHA-256 sums (`sha256sum vendor/three/*` in this folder prints the same list):
```
8b378ebe60e2fe500158cb0ac71cb5e8b7d92953c2abcc63a0eb90499653b5bc  LICENSE
613e370f76638fdef83926642bf256dc9615684922de1ce1f63a8583e5d78578  three.core.js
104f56145899722094556490d787aae0617cc2fc3382f31df02d724ea1aee341  three.module.js
```
To check the sums against Three.js itself (optional; this one step needs Node, the kit doesn't): in an empty scratch folder run `npm pack three@0.187.0`, unpack the `.tgz`, and run `sha256sum package/build/three.module.js package/build/three.core.js package/LICENSE`. The numbers should match.
