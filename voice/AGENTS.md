# AGENTS.md: voice

Read `../AGENTS.md` first, if it's there. If this folder came on its own, these are the rules from it that matter here:
- **Ask instead of assuming.** They may never have opened a terminal. One step at a time, in plain words.
- **One change at a time.** Change one number or word, run it, look or listen.
- **Don't play or open things for them.** Give the path and let them open it.
- **Keep it on their computer.** Don't upload, publish or push anything unless they ask for that exact thing.
- **Free tools first.** If something paid would help, say so, and say it's optional.
- **Never use `sudo`.** If something needs installing, use their system's usual way and check with them first.
- **Their work is theirs.** Never re-record or rewrite something they made unless they ask.

## Walk-through
1. Ask first: do they want a made voice, or to record their own? Recording their own needs nothing installed beyond a recorder.
2. For `speak.py`: check Python 3. Make a virtual environment in this folder, then `pip install kokoro soundfile`. Say the first run downloads the voice model.
3. Run `python3 speak.py`. Give them the path to `line0.wav`; let them play it.
4. Change the words, then the voice. One at a time.
5. If a word comes out wrong, check whether it's a two-way word (read, record, live, close, use). Help them reword the line so only one way fits; point to `../voice2/` (Say It Right) only if they want to pin how a word is said.

## Rules here
- Don't play the sound for them; give the path.
- Before they share a voice, check its license with them. Kokoro's is free to use; other voices vary.
- Never clone or imitate a real person's voice.
