# AGENTS.md: web

Read `../AGENTS.md` first, if it's there. If this folder came on its own, these are the rules from it that matter here:
- **Ask instead of assuming.** They may never have opened a terminal. One step at a time, in plain words.
- **Don't play or open things for them.** Give the path and let them open it.
- **Keep it on their computer.** Don't upload, publish or push anything unless they ask for that exact thing.
- **Free tools first.** If something paid would help, say so, and say it's optional.
- **Never use `sudo`,** and never turn the browser's sandbox off. Install only the README's setup lines, at the versions shown.
- **Nothing from the internet goes into a page.** No `<script src>` outside this folder, no CDN links.
- **SVG from outside is a program until checked.** Run `python3 check-svg.py FILE` on any SVG they didn't draw themselves, every time; it's one layer of care, not a promise.
- **Their work is theirs.** Never redraw something they made unless they ask.

## Skills (one per step, in `.agents/skills/`)
Helpers find them by themselves: `.agents/skills/` (Codex, Gemini CLI, OpenCode, Copilot, Cursor, Pi) and `.claude/skills/` (Claude Code, the same files). Folders that start with a dot are hidden: in a terminal `ls -a`, in a file manager Ctrl+H (Linux) or Cmd+Shift+. (Mac). Change a skill in `.agents/skills/`, then run `python3 ../tools/sync-skills.py` so both copies match.
`first-capture` · `your-character` · `ease-the-move` · `land-on-the-beat` · `check-the-page` · `into-your-video`. Each is a short SKILL.md any helper can read; the walk-through below is the same steps in order.

## Walk-through
1. Check `python3` and `ffmpeg` (`command -v ...`). Help them set up the `.venv` from the README; the Chromium download is large, so say so first, and offer `--chromium` if they already have one.
2. Run `capture.py hop.html`, give them the path to `out/hop.mp4`, and let them open it.
3. One try-it at a time (README): a number at the top of `hop.js`, capture twice and compare, their own SVG, their own beat times.
4. Install only the README's setup lines (`playwright==1.65.2`, pinned). Never use `sudo`; if Playwright asks for `install-deps`, use `--chromium` with the browser they already have.

## Help me write a render(t) page for my character
- Ask about their character first: which parts move, and where each one bends. Don't guess pivots.
- The pages keep their code in `hop.js` / `beat.js` next to them, with the settings at the top; the .html has only the stage, the drawings and the `mine` box. The page is set up not to run inline scripts, so never put code in the .html. That is one layer of care, not the check: check any outside SVG first, every time, and remind them they are responsible for their own computer.
- Start from `hop.html`. Paste their SVG into the `mine` box in `hop.html` and set `CHARACTER = "mine"` in `hop.js`. If you didn't draw it yourself, including one a helper or a website made, check it first, every time: `python3 check-svg.py yours.svg`.
- Parts need `<g id="..." data-pivot="x,y">`; the `<svg>` line needs `data-ground="x,y"` (between the feet). The names this page moves: `antenna-left`, `antenna-right`, `tail` (they trail behind the hop) and `eye-left`, `eye-right` (they blink); any part you leave out stays still.
- The one rule: `render(t)` depends only on `t`. No `requestAnimationFrame`, `Date.now()`, `Math.random()` or CSS transitions inside it. Check by capturing twice and comparing frames.

## Rules here
- **If capture stops with "No usable sandbox":** use the system Chromium (`--chromium /usr/bin/chromium`). Never turn the sandbox off, and never change system settings with `sudo` to get past it.
- **Never add a `<script src>` outside this folder (`hop.js` and `beat.js` are the pages' own), CDN links or any file fetched from the internet. Keep everything in the folder. Don't run commands that download code beyond the README's setup lines. Never use `sudo`.**
- `out/`, `build/`, `jingle.wav` and `.venv/` are outputs or setup; they are not committed.
- `beats.json` and the `BEATS` list at the top of `beat.js` must match. `make_jingle.py` rewrites `beats.json`.
- Don't play the video for them; give the path.
