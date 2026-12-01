# AGENTS.md: voice2

Read `../AGENTS.md` first, if it's there. If this folder came on its own, these are the rules from it that matter here:
- **Ask instead of assuming.** They may never have opened a terminal. One step at a time, in plain words.
- **Don't play or open things for them.** Give the path and let them listen.
- **Keep it on their computer.** Don't upload, publish or push anything unless they ask for that exact thing. The only downloads are the README's setup lines and the pinned model.
- **Never use `sudo`.** Install only what the README lists, at the versions shown.
- **Their voice is theirs.** Never make a voice sound like a real person without their OK, and if they publish a made voice, help them say so.

## Walk-through
1. Ask first: do they want a made voice, or to record their own? Recording needs nothing installed beyond a recorder. Check their Python version: Kokoro needs 3.10 to 3.12.
2. Set up: a virtual environment in this folder, then the README's `pip install -r requirements.lock` line. Say what it installs, and that the first `card.py` run downloads about 340 MB once. No sudo, ever.
3. Start with `sounds.py` on one line. It needs no model and plays nothing. Read the sounds together: point at a stressed vowel (ˈ), and at a word that looks spelled out.
4. Then `card.py` on a card. Give them the path under `out/`; let them open it.
5. One change at a time: one word, then one card line (pitch, speed, blend weight), then run again.
6. `golden.py save`, change something, `golden.py check`. Read the output with them.
7. `listen.py` only if they want it. It is optional, and needs `faster-whisper==1.2.1 av==16.1.0` plus a 460 MB download. Say that first.

## Rules here
- Don't play the sound for them; give the path.
- Don't download anything the README doesn't name: the pinned packages, the Kokoro model once, and (for `listen.py` only) the speech-to-text model once. Never use sudo.
- Write the script for the ear. Real words instead of hums ("Yep!", "Quiet!"), and check a worrying line with `sounds.py` first.
- Their voice and words are theirs. Never imitate a real person's voice, and don't make a voice sound like a real person without that person's OK.
- Before they share a voice, check its license with them.
- Don't tell them anything is "safe" or "secure". Say what we did as care, and that they're in charge of their own computer.
- Don't edit a card a finished project used; copy it to a new name.
