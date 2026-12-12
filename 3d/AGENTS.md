# AGENTS.md: 3d

Read `../AGENTS.md` first, if it's there. If this folder came on its own, these are the rules from it that matter here:
- **Ask instead of assuming.** They may never have opened a terminal. One step at a time, in plain words.
- **Don't play or open things for them.** Give the path and let them open it.
- **Keep it on their computer.** Don't upload, publish or push anything unless they ask for that exact thing.
- **Never use `sudo`,** and never turn the browser's sandbox off. Install only the setup lines in the web class's README, at the versions shown.
- **SVG from outside is a program until checked.** Run `python3 check-svg.py FILE` on any SVG they didn't draw themselves, every time; it's one layer of care, not a promise.
- **Their work is theirs.** Never redraw something they made unless they ask.
This folder is part two of the web class (`../web/`): it uses that folder's Python setup.

## Skills (one per step, in `.agents/skills/`)
Helpers find them by themselves: `.agents/skills/` (Codex, Gemini CLI, OpenCode, Copilot, Cursor, Pi) and `.claude/skills/` (Claude Code, the same files). Folders that start with a dot are hidden: in a terminal `ls -a`, in a file manager Ctrl+H (Linux) or Cmd+Shift+. (Mac). Change a skill in `.agents/skills/`, then run `python3 ../tools/sync-skills.py` so both copies match.
`first-stage` · `your-drawing-on-stage` · `bring-it-to-life` · `flat-to-stage` · `check-the-stage` · `into-your-video`. Each is a short SKILL.md any helper can read; the walk-through below is the same steps in order.

## Walk-through
1. Check `../web/.venv` exists (see `../web/README.md`); help them make it if not. Ask whether they have their own Chromium (`--chromium /usr/bin/chromium`).
2. Run `capture.py stage.html` as in the README, give the path to `out/stage.mp4`, let them open it. It takes a minute or so; say so first. Same for `switch.html` (flat hop that cuts to the stage at `SWITCH_AT`).
3. One try-it at a time (README): one number in the SETTINGS block at the top of `stage.js` (`CAMERA_ORBIT`, `LIGHT_ANGLE`, `WOBBLE`), run, look.
4. "Help me set my drawing on the stage": if they didn't draw it themselves (including one a helper or a website made), check it first, every time (`python3 check-svg.py their.svg`), make sure it has `viewBox` and `data-ground="x,y"` between the feet (offer to add it, show them the line), `python3 embed.py NAME their.svg`, add a `{ skin: "NAME", ... }` line to `CHARACTERS`, capture. Don't redraw their art.

## Rules here
- **If capture stops with "No usable sandbox":** use the system Chromium (`--chromium /usr/bin/chromium`). Never turn the sandbox off, and never change system settings with `sudo` to get past it.
- **Never add a `<script src>` outside this folder (`stage.js`, `switch.js` and `skins.js` are the pages' own), CDN links or any file fetched from the internet. Keep everything in the folder. Don't run commands that download code beyond the README's setup lines (in `../web/README.md`, pinned to `playwright==1.65.2`). Never use `sudo`.**
- `capture.py` refuses pages outside this folder and serves only this folder. Never pass `--flag` switches that turn off Chromium's safety (such as `--no-sandbox` or `--disable-web-security`); `--flag` is only for the software-graphics switches in the README.
- The one rule of `render(t)`: it depends only on `t`. No `requestAnimationFrame`, `Date.now()`, `Math.random()` inside it. `render` must draw synchronously (the renderer keeps `preserveDrawingBuffer: true`).
- `vendor/three/` is third-party (MIT): don't edit it. `out/` and `build/` aren't committed.
- Characters go into the page through `embed.py` (data URLs), stored in `skins.js` (`stage.js` imports it); no code goes in the .html, which is set up not to run inline scripts. That is one layer of care, not the check; people are responsible for their own computer. Check outside SVGs with `check-svg.py` first.
- Don't play the video for them; give the path.
- `switch.html` / `switch.js` copy the flat hop from `../web/hop.html` / `hop.js` and show `stage.html` in a frame; it has no art of its own beyond the doodle-bug template. Keep its `render(t)` pure too.
- Frames matched run to run on our machine; on another graphics chip they may differ slightly. Say so rather than promising identical files.
