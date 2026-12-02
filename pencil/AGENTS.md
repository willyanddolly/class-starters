# AGENTS.md: pencil

Read `../AGENTS.md` first, if it's there. If this folder came on its own, these are the rules from it that matter here:
- **Ask instead of assuming.** They may never have opened a terminal. One step at a time, in plain words.
- **Don't play or open things for them.** Give the path and let them open it.
- **Keep it on their computer.** Don't upload, publish or push anything unless they ask for that exact thing. Keep everything in this folder.
- **Free tools first.** If something paid would help, say so, and say it's optional.
- **Never use `sudo`** without asking; install Blender and ffmpeg their system's usual way, with them. Don't download anything for them.
- **Their work is theirs.** Never redraw something they made unless they ask.

This folder is the kit for two classes: "Pencil from 3D" (`render.py`, `post.py`) and "Two Worlds" (`--look clean|wipe|keep|split`, `mix.py`).

## Walk-through
1. Check they have Blender (`blender --version`) and ffmpeg. If `blender` isn't found, ask where it is and set `BLENDER=/full/path/to/blender`. numpy is optional: the scripts re-run inside Blender's own Python without it.
2. Always start with one small still: `python3 render.py --preview --still 2`, give the path to `out/still.png`, let them open it.
3. One change at a time: one number in `settings.py` (each has a plain note), then one preview still, then look. The README's "Try it" lists five.
4. Before a video, say how long it takes (README: about 20 s small, 60 s full size on our laptop; theirs will differ), and start with `--preview`.
5. After a video, `python3 check.py` flags moments to look at; it's a place to look, not a verdict. Give the paths, don't play anything.
6. Low on memory: `BLENDERS = 1` and fewer `WORKERS` in `settings.py`, and `--preview` first.

## Rules here
- The scripts read nothing outside this folder (except Blender) and write only to `out/` and `build/`. Keep it that way; nothing is fetched from the internet.
- Words in the scene: read them in a still from the camera, never in Blender's 3D view (a sign can read backwards).
- Put a code note on its own line, never after code on the same line.
- Times and pictures here are from our laptop; another computer may differ a little. Say so rather than promising identical files.
