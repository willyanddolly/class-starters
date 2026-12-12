# class-starters

Small files to start from, one folder per class. Each file is short enough to read in a minute, and each one does something the moment you open or run it.

| Folder | Class | What you start with |
|---|---|---|
| `start/` | First Steps | Never used a terminal? Open one, move between folders, change a setting in a script, run it, and read an error you made on purpose |
| `hunt/` | Make a Terminal Treasure Hunt | Play a treasure hunt where rooms are folders, search with grep and find, then build your own hunt and write its check first |
| `svg/` | Shapes That Remember | Pictures written as directions: a circle, a breathing circle, a mug, a pumpkin |
| `sound/` | Sound Is Numbers Too | A web page with one button that plays a note |
| `move/` | Make It Move | A script that draws 60 pages of a flipbook, then two commands that make it a video |
| `voice/` | Give Your Short a Voice | A script that turns a line of text into speech, on your own computer |
| `voice2/` | Say It Right | Two voice cards for two made-up characters, a script that speaks from a card, one that shows the planned sounds first, and a golden line that keeps a voice the same |
| `act/` | Make It Act | One pumpkin, three scripts: it blinks, waves and hops, and you change how |
| `punch/` | Punch It Up | A character before and after a punch-up, the six-move punch list, and a script that checks every side |
| `act2/` | Make It Act, Part Two | Any character you like (start with the doodle-bug), a model sheet that draws itself, and one script per lesson |
| `web/` | Video From a Web Page | A page that draws itself for any moment `t`, a script that photographs it 30 times a second into a video, and a bounce on the beat |
| `music/` | The Page That Plays Itself | One list of times that a page draws from and makes its own music and sound effects from, so picture and sound stay together |
| `3d/` | Paper Cut-Outs on a 3D Stage (spike) | The characters as paper cut-outs on a small 3D stage with a camera that swings around, captured to video the same way |
| `flat3d/` | From Flat to 3D: Your Character | Your flat drawing stood up in 3D, still looking like your drawing (flat colors, an outline), recorded as a clip for any video |
| `blender/` | Cookie-Cutter 3D (spike) | One Python file that gives a flat drawing real thickness, lights it and spins it on a turntable, in Blender (free) |
| `pencil/` | Pencil from 3D, and Two Worlds | A small 3D scene rendered to look hand-drawn in pencil on paper, a still in seconds and a 10-second video in about a minute, and one number to change |
| `showit/` | Show It | Your pen drawing as a glowing neon cut-out in a street made of words, and a hop (a dog in three poses comes with it) |

A `git/` folder comes later, with the Save Points class.

## How to use it
1. Copy this folder somewhere of your own. Nothing in it reaches the internet unless you ask it to.
2. Pick a folder and open its `README.md`. It says what to install (if anything), what to run, and one thing to try.
3. Change one number. Run it again. That's the whole method.

If you work with an AI helper, point it at `AGENTS.md` first. It tells the helper to go one step at a time and to ask before assuming.

## Check your download (optional)
You don't need this to use the kit. It's a one-minute way to be sure the zip arrived exactly as we made it.

**The fingerprint (the checksum).** A long code made from every byte of the file: if anything in the zip changed, even one letter, the code changes. Put the zip and `SHA256SUMS` in one folder, then:
- Linux: `sha256sum -c SHA256SUMS`
- Mac: `shasum -a 256 -c SHA256SUMS`
- Windows (PowerShell): `Get-FileHash class-starters-1.0.0.zip`, then compare the code it prints with the one in `SHA256SUMS` (capital or small letters, it's the same code)

`OK` (or the same code) means it arrived whole. The fingerprint comes from the same place as the zip, so it catches a broken download; the seal below shows it's ours.

**The seal (the signature).** Shows the zip came from us: only we can make it, and anyone can check it. You need [minisign](https://jedisct1.github.io/minisign/) (free, for Linux, Mac and Windows) and our public key from a second place, not from inside the zip: the About page at https://makenotmolt.com/about/#key, or this repo's `minisign.pub` on GitHub. Put the zip and its `.minisig` file in one folder and run:
```
minisign -Vm class-starters-1.0.0.zip -P RWTNyI5hQHua/+/adma7SEFhczD4c0Fg1IKRJY6QsP1uiH8p4VpAAO5M
```
`Signature and comment signature verified` means it's the file we signed.

**If something doesn't match,** don't worry: download it again. Still different? Don't use that copy, and tell us.

**Or ask your helper:** "Check this download for me: compare its SHA-256 with the one in SHA256SUMS, then check its minisign signature with the key on makenotmolt.com/about. Explain each step before you run it."

That's care, not a guarantee: you're in charge of your own computer, so check what you paste, only run files you trust, and keep your system updated.

## Make it count
*Rough is fine. Make it with care.*

- Make a lot. It's how you learn. Share the one you'd stand behind.
- Watch or listen to yours all the way through before you share it.
- Fix one thing you noticed.
- Add something only you could: your words, your voice, your pictures, your story.
- Say what you used.

## A habit worth keeping: check SVG from outside
An SVG file is text, and that text can carry a program. Before you open an SVG someone sent you in a browser or an editor, check it:

```
python3 tools/check-svg.py their-file.svg
```

The folders that take in drawings (`svg/`, `act2/`, `punch/`, `web/`, `3d/`, `flat3d/`, `blender/`) each carry the same checker as `check-svg.py`, so a folder copied on its own still has it: inside one of them, run `python3 check-svg.py their-file.svg`.

It only lets through plain shapes and text (circles, paths, text, gradients and the like). Anything else (scripts, event handlers such as `onclick=`, pictures, frames, entities, links to other sites) is refused with a plain reason ("not safe to paste": the checker is one more layer of care, not a promise). If you didn't draw it yourself, including one a helper or a website made, check it first, every time. If it's refused, ask the sender or skip the file. The files in this kit pass (`python3 tools/check-svg.py svg/*.svg`).

The `web/` and `3d/` pages keep their code in `.js` files next to them (settings at the top of `hop.js`, `beat.js`, `stage.js`, `switch.js`; your own drawing goes into the `mine` box in the .html) and are set up not to run code from inside the page. That's one layer of care, not a guarantee: you're in charge of your computer, so check what you paste, every time, and only run files you trust.

## Free tools only
Everything here uses free tools. Each folder's README names the ones we used and a few others that do the same job.

## License
The kit's own files are under the MIT license (see `LICENSE`): use them, change them, share them. The libraries inside keep their own licenses, in their folders: three.js (MIT) in `3d/vendor/three/` and `flat3d/vendor/three/`, and jsfxr (public domain, the Unlicense) in `music/vendor/jsfxr/`.

