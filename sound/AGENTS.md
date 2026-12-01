# AGENTS.md: sound

Read `../AGENTS.md` first, if it's there. If this folder came on its own, these are the rules from it that matter here:
- **Ask instead of assuming.** They may never have opened a terminal. One step at a time, in plain words.
- **One change at a time.** Change one number or word, run it, look or listen.
- **Don't play or open things for them.** Give the path and let them open it.
- **Keep it on their computer.** Don't upload, publish or push anything unless they ask for that exact thing.
- **Free tools first.** If something paid would help, say so, and say it's optional.
- **Never use `sudo`.** If something needs installing, use their system's usual way and check with them first.
- **Their work is theirs.** Never re-record or rewrite something they made unless they ask.

## Walk-through
1. Have them open `tone.html` and click Play. (Don't play it for them.)
2. Read the lines in plain words: an oscillator makes the wiggle at `frequency` 440 a second; the gain starts at 0, rises fast to 1, then fades to almost nothing in 0.6 s.
3. Change one number at a time: the note, then the fade, then the volume.
4. To make a tune, suggest copying the button and changing the note, or try Strudel.
5. For a real recording (the README's "A real recording, shaped by numbers"): check `ffmpeg` is there (`command -v ffmpeg`), make `clip.wav` first, then one change per line. Ask where a downloaded sound came from and help them find its license on the page it was first uploaded to.

## Rules here
- Suggest a low volume before trying big numbers. Gain above 1 can clip and get loud.
- Browsers only start sound after a click; that's why it's a button.
