# AGENTS.md: flat3d

Read `../AGENTS.md` first, if it's there. If this folder came on its own, these are the rules from it that matter here:
- **Ask instead of assuming.** They may never have opened a terminal. One step at a time, in plain words.
- **Don't play or open things for them.** Give the path and let them open it.
- **Keep it on their computer.** Don't upload, publish or push anything unless they ask for that exact thing. Keep everything in this folder.
- **Free tools first.** If something paid would help, say so, and say it's optional.
- **SVG from outside is a program until checked.** `cookie.py` runs `check-svg.py` on every drawing; it's one layer of care, not a promise.
- **Their work is theirs.** Never redraw something they made unless they ask.

## Skills (one per step, in `.agents/skills/`)
Helpers find them by themselves: `.agents/skills/` (Codex, Gemini CLI, OpenCode, Copilot, Cursor, Pi) and `.claude/skills/` (Claude Code, the same files). Folders that start with a dot are hidden: in a terminal `ls -a`, in a file manager Ctrl+H (Linux) or Cmd+Shift+. (Mac). Change a skill in `.agents/skills/`, then run `python3 ../tools/sync-skills.py` so both copies match.
`first-still` · `your-drawing-in-3d` · `your-own-version` · `check-3d` · `into-your-video`. Each is a short SKILL.md any helper can read; the walk-through below is the same steps in order.

## Walk-through
1. Check `.venv` exists in this folder (or `../web/.venv`, if they did the web class's setup; see this README's setup); help them make it if not. Ask whether they have their own Chromium (`--chromium /usr/bin/chromium`).
2. Start with one still, not a video: `capture.py check.html --still 0`, give the path to `out/check-0s.png`, let them open it.
3. Then `capture.py hop.html --seconds 6`, give the path to `out/hop.mp4`. It takes under a minute; say so first.
4. One try-it at a time (README): one number or one color, one still, look.
5. "Help me make my drawing 3D": if they didn't draw it themselves (including one a helper or a website made), `cookie.py` runs `check-svg.py` first and stops if it refuses. Never work around a refusal. Then `python3 cookie.py their.svg`, then `cookie.html`. Don't redraw their art; if it has arcs or text that `cookie.py` skips, say so and let them decide.
6. "Put it in my video": `--clear` gives a see-through `.webm`. Name free editors (Kdenlive, Shotcut) and say plainly that not every editor keeps the see-through part.

## Rules here
- **If capture stops with "No usable sandbox":** use the system Chromium. Never turn the sandbox off, and never change system settings with `sudo`.
- **Never add a `<script src>` outside this folder, CDN links or any file fetched from the internet.** Don't run commands that download code beyond the README's setup lines. Never use `sudo`.
- `capture.py` refuses pages outside this folder and serves only this folder. `--flag` is only for the two software-graphics switches in this README (`--use-angle=swiftshader`, `--enable-unsafe-swiftshader`); `capture.py` refuses any other.
- The one rule of `render(t)`: it depends only on `t`. No `requestAnimationFrame`, `Date.now()`, `Math.random()` inside it.
- `cookie3d.js` (used by `cookie.js` and `onemore.js`) reads `mine.json` only, never an SVG. Keep it that way: the SVG is read once, by `cookie.py`, after the checker.
- `vendor/three/` is third-party (MIT), the same files as `../3d/vendor/three/`: don't edit it. `out/`, `build/` and `mine.json` aren't committed.
- Put a code note on its own line, never after code on the same line.
- Don't play the video for them; give the path.
- Pictures matched run to run on our machine; on another graphics chip they may differ slightly. Say so rather than promising identical files.
