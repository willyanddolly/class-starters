# Changelog

What changed in each release, newest first. Dates are when it was released.

## 1.0.0 (first release)
- **One folder per class:** `start/` (new to the terminal? begin here), `svg/`, `sound/`, `move/`, `voice/`, `voice2/`, `act/`, `punch/`, `act2/`, `web/`, `music/`, `3d/`, `flat3d/`, `showit/`, `blender/`, `pencil/` and `hunt/`. Each has a README (what to install, what to run, one thing to try) and an `AGENTS.md` for your helper.
- **Every folder stands alone:** each has the rules and the files it needs, so you can copy just the one you want. Where a folder takes drawings, it has its own copy of the SVG checker.
- **The terminal treasure hunt** (`hunt/`): rooms are folders and things are files; `check.sh` says when you've found the pencil, `reset.sh` puts it back, `build-your-own/` helps you make one for somebody else, and `play/play.html` is a practice terminal that opens from the folder (no network, no storage).
- **Helpers find the skills by themselves:** in `music/`, `web/`, `3d/` and `flat3d/`, the steps are skills in `.agents/skills/` (Codex, Gemini CLI, OpenCode, Copilot, Cursor, Pi), with the same files in `.claude/skills/` (Claude Code). Real folders, not links, so they work on Windows too. Change a skill in `.agents/skills/`, then run `python3 tools/sync-skills.py`.
- **Checks you can run:** `tools/clean-copy-test.sh` runs every folder the way its README says, in a fresh copy; `tools/check-svg.py` checks an SVG from outside before you open it.
- **Checking your download, in plain words** (optional): the README explains the fingerprint (checksum) and the seal (signature), with Linux, Mac and Windows commands, what to do if something doesn't match, and a line to ask your helper.
- **Releases:** a signed zip with a `SHA256SUMS` file you can check (`tools/release.sh`), with a secret scanner on the files and the published history, pictures checked for a location, and every name and email in the history listed first. One more layer of care, not a guarantee.
