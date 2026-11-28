# AGENTS.md: voice

Read `../AGENTS.md` first.

## Walk-through
1. Ask first: do they want a made voice, or to record their own? Recording their own needs nothing installed beyond a recorder.
2. For `speak.py`: check Python 3. Make a virtual environment in this folder, then `pip install kokoro soundfile`. Say the first run downloads the voice model.
3. Run `python3 speak.py`. Give them the path to `line0.wav`; let them play it.
4. Change the words, then the voice. One at a time.

## Rules here
- Don't play the sound for them; give the path.
- Before they share a voice, check its license with them. Kokoro's is free to use; other voices vary.
- Never clone or imitate a real person's voice.
