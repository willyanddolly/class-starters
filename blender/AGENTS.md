# AGENTS.md: blender

Read `../AGENTS.md` first, if it's there. If this folder came on its own, these are the rules from it that matter here:
- **Ask instead of assuming.** They may never have opened a terminal. One step at a time, in plain words.
- **Don't play or open things for them.** Give the path and let them open it.
- **Keep it on their computer.** Don't upload, publish or push anything unless they ask for that exact thing. Keep everything in this folder.
- **Free tools first.** If something paid would help, say so, and say it's optional.
- **Never use `sudo`** without asking; install Blender and ffmpeg their system's usual way, with them.
- **SVG from outside is a program until checked.** Run `python3 check-svg.py FILE` on any SVG they didn't draw themselves, every time; it's one layer of care, not a promise.
- **Their work is theirs.** Never redraw something they made unless they ask.

## Walk-through
1. Check they have Blender (`command -v blender`; `blender --version`) and ffmpeg. If not, point them to blender.org or their system's package manager (free). Don't download anything for them.
2. Open `turntable.py` (or `hop.py` for the hop) with them and show the SETTINGS block at the top. Say it renders on their own computer and can take a few minutes; give the time to expect from the README before you start.
3. Run the README's command and give them the path to `out/turntable.mp4` (or `out/hop.mp4`). Let them open it.
4. One try-it at a time (README): change one setting (`THICKNESS`, `TURN_DEGREES`, `ENGINE` in turntable.py; `HOP_HEIGHT`, `SQUASH`, `ANTENNA_LAG`, `CAMERA_MOVE` in hop.py), run, look. For a quick look use `--still build/one.png --res 960x540`.
5. "Use my drawing": if they didn't draw it themselves (including one a helper or a website made), run `python3 check-svg.py their.svg` first, every time, then `--svg their.svg`. Don't redraw their art.

## Rules here
- **Nothing is downloaded.** No add-ons from the internet, no CDN, no fetched code, never `sudo`. The SVG importer is built into Blender; if it's missing, say so and stop.
- **SVG from outside is a program until checked.** The script only reads plain shapes and colors from the SVG, but check it anyway (`check-svg.py`) and say that it's one layer of care, not a promise.
- **Keep it on their computer.** Render to `out/` and `build/` (neither is committed). Don't upload or publish anything.
- **Don't play or open the video for them.** Give the path.
- **Care, not guarantees.** Say how long a render took on our machine, never how long it will take on theirs. If frames differ a little between runs or machines, say that rather than promising identical files.
- Keep the code beginner-readable: settings in CAPS at the top with a comment each, a comment block that says what the file does and how to run it.
- No Willy or Dolly art in this kit; the characters are the doodle-bug, ghost and pumpkin.
- The kit's SVG group ids (`eye*`, `mouth*`, `brow*`, `antenna*`, `tail*`, `stem*`) are read by the scripts; if their drawing's groups have other names the character still renders, it just has no trailing parts and a face on its back is not removed.
