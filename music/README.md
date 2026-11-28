# music: The Page That Plays Itself

A web page that draws any moment you ask for can also make its own music and sound effects. Here the picture and the sound both come from **one list of times**, so they can't drift apart.

## What you can make with this
Sound for the videos you make (music videos, lyric videos, how-to videos):
- A beat, and a short tune.
- A ding when something pops up on screen, or a coin, or a jump.
- One sound file you drop into any video editor, under your picture.

You don't need to make your video with code. A phone clip, a screen recording, anything works. Your own music is still the best music; this is one more tool, alongside it.

**How the classes work: mistake, fix, your turn.** Every lesson starts with a mistake: Willy makes it in the comic, then the class shows the fix. Then it's your turn: this kit has the mistakes built in, behind a switch (`MISTAKE`, below), so you can make each one on purpose, see what goes wrong, and fix it.

## The idea
`score.js` is a list of times and what happens then: a kick at 0.5 seconds, a note at 1.0, a coin at 4.5. `page.js` draws from that list: `window.render(t)` sets the whole picture for second `t`, and reads no clock, so the same `t` always gives the same picture. `music.js` makes the sound from the same list: `makeSound()` plays every hit, note and sound effect into a recording, faster than real time, without using your speakers. `capture.py` takes the pictures, saves the sound, and joins them into one video.

Change a time in `score.js`, and the picture and the sound move together.

## What's here
| File | What it is |
|---|---|
| `score.js` | **Start here.** The one list of times, plus `SECONDS` (how long) and `SEED` (so random sounds come out the same every time). |
| `page.html` + `page.js` | The page. A note strip with a playhead, a drum that squashes on every kick, a coin that spins on its sound, a drop that lands on its plop. All drawn from `score.js`. |
| `music.js` | The music, with Tone.js: a kick, a hat and a lead, each placed at its exact second from the score. Also `VOLUME`, a limiter, and a small WAV writer (Tone.js has none). |
| `sfx.js` | Sound effects, with jsfxr: `coin`, `jump`, `plop`. Each is a kind of sound, a seed, and any numbers you change. |
| `compare.py` | Are two sound files the same? Says `same`, or where in time they differ. Python only. |
| `capture.py` | Turns the page into `out/page.mp4`. With `--sound` it also saves `out/page.wav` and says how loud its loudest point is. |
| `vendor/` | Tone.js and jsfxr, copied in, with their licenses. Nothing is loaded from the internet. See `vendor/README.md`. |

## Set up (once)
**New to the terminal?** The `start/` folder and its class, "First Steps", show how to open one, find your way to a folder, and run a script.

Needs Python 3 and ffmpeg.
```
python3 -m venv .venv
.venv/bin/pip install playwright==1.65.2
.venv/bin/playwright install chromium
```
On Windows, the same lines use `.venv\Scripts\` instead of `.venv/bin/`.

The last line downloads a Chromium of about 150 MB. If you already have Chromium or Chrome installed, skip it and add `--chromium /usr/bin/chromium` (your path) to the run command below. If you already set up the `web/` folder, this is the same setup.

Type the install lines exactly as written. Never use `sudo` for any of this. The version number is pinned on purpose: it is the one this kit was tested with. If `playwright install` ever says it needs `install-deps` (which wants `sudo`), don't run that; use `--chromium` with the browser you already have instead. If it stops with "No usable sandbox", use your system's Chromium. Never turn the sandbox off, and never change system settings with `sudo` to get past it.

## Run it
**Just to look and listen:** open `page.html` in a web browser and click **Play with sound**. Browsers only play sound after a click; that's their rule, not ours. Keep your volume low the first time.

**To make the video:**
```
.venv/bin/python capture.py page.html --sound
```
It prints something like:
```
sound: out/page.wav, loudest point -4.7 dB (0 is the most a file can hold)
240 frames, 8s of video, 18.0s capturing (13.3 frames/s), 18.6s total -> out/page.mp4
```
`capture.py` keeps Chromium's sandbox on and lets the page load only things from its own folder (it stops the rest and says so). Open `out/page.mp4`.

## The parts
- **One list of times.** Each line of `SCORE` is `[seconds, what, extra]`: `[0.5, "kick"]`, `[1.0, "note", "C5"]`, `[4.5, "sfx", "coin"]`. Notes are a letter and an octave; C4 is middle C.
- **Exact seconds, one clock.** `music.js` places every sound at its second from the score. Tone.js also has its own beat clock, the Transport, for music that follows a tempo. This kit doesn't use it, because one list of times is the whole point: two clocks can drift apart.
- **Offline.** `Tone.Offline` renders the sound into memory, faster than real time (8 seconds take well under a second here). Nothing plays while it works.
- **Sound effects from numbers.** A jsfxr sound is a handful of numbers: pitch, how long it lasts, a slide up or down, a wobble, the wave shape. `sfx.js` starts each one from a kind of sound (`pickupCoin`, `jump`, `tone`, ...) and a seed, then changes any numbers you list.
- **The same every time.** Anything random (the hat's noise, a sound effect) uses `SEED`. The page makes its sound once per page load. Same score, same seed: the same sound. A browser's math can round a very few samples one step differently from run to run (one step is 1 in 32768, far too small to hear), so `compare.py` checks two files for you: it says `same`, or where they part ways.

## Try it
1. In `score.js`, move the coin from 4.5 to 2.0. Run again. The coin spins and dings at 2.0.
2. Change the jingle: new notes or new times in the `"note"` lines.
3. Make your own sound effect: in `sfx.js`, copy the `coin` line, call it `zap`, change the seed or `p_base_freq`, and add `[3.0, "sfx", "zap"]` to the score.
4. Keep it the same: copy `out/page.wav` to `out/first.wav`, run `capture.py page.html --sound` again, then `python3 compare.py out/first.wav out/page.wav`. Then change one time in `score.js`, run again, and compare: it tells you where they differ.
5. Turn `VOLUME.all` in `music.js` up to `6`, and run again. The peak line tells you it's too loud. Turn it back.

## The class's mistakes, on purpose
Set `MISTAKE` near the top of `score.js` to one of these, capture with `--sound` (volume low), look and listen, then set it back to `""`.

| `MISTAKE` | Lesson | What goes wrong |
|---|---|---|
| `"twoclocks"` | 1, Write down when each sound happens | The picture keeps its own clock, a little fast: by the end it's a third of a second ahead of the sound. |
| `"nogaps"` | 2, Make a tune and a beat | Every gap in the tune is filled with a note: it runs together, and the tune is gone. |
| `"noseed"` | 3, Make sound effects | No saved seed: the coin and the hats sound different every time. Capture twice and `compare.py` the two files. |

There's no "too loud" switch on purpose: to see the limiter at work, read the loudest point `capture.py` prints.

## Kind to ears
- Keep your speakers or headphones low while you test. Turn up slowly.
- `VOLUME` in `music.js` starts low on purpose, and a limiter sits on the whole mix. A limiter is one layer of care, not a guarantee: fast drum hits can get past it before it reacts. That's why `capture.py` prints the loudest point. Below about -3 dB is comfortable for a file; above -1 dB it warns you.
- Only use sounds you made, or have permission for. This kit makes all of its sounds from numbers; there are no recordings in it.

## Care, not guarantees
- Everything the page uses is in this folder, and the page is set up not to load anything from the internet (`connect-src 'none'` in `page.html`). That's one layer of care, not a promise.
- You're in charge of your computer. Check what you paste, only run files you trust, and keep your system updated.
- If you open the browser's console, you may see two kinds of message: one saying a "worker" was blocked (Tone.js tries to start a helper clock, the page's rules stop it, and Tone uses a plain timer instead), and one saying the sound can't start until you click. Both are expected; nothing is wrong.
- Effects that run on an "AudioWorklet" (for example Tone's `BitCrusher`) don't work when the page is opened as a file: you'll see "Failed to load worklet module script". This kit doesn't use them, so it can stay a plain file with nothing served.

## Tools
**We used:** Tone.js 15.1.22 (MIT) for the music, jsfxr 1.4.1 (public domain) for the sound effects, Python, Playwright (drives a headless Chromium), and ffmpeg.

## Other tools that do this job
Free and open source:
- **Sonic Pi**: a whole music app you code in, with free (CC0) samples. Good on its own, outside a web page.
- **Pure Data**: music by connecting boxes with wires.
- **SuperCollider** and **Csound**: older, very deep music languages.
- **pyo**: music and sound in Python.
- **Strudel**: live-coded music in the browser. Its default sample banks have no license we could find, so check them before you publish.
- **LMMS** and **Ardour**: music apps with a timeline, no code.
- **Audacity**: record and edit sound.
- Plain **Web Audio**, the part of every browser Tone.js is built on: no library at all, just more code (see `sound/`).
