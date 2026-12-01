# sound: Sound Is Numbers Too

A sound is numbers: how fast something wiggles (the note) and how big the wiggle is (how loud). `tone.html` makes one note with a few lines your browser already understands.

## What's here
| File | What it is |
|---|---|
| `tone.html` | A page with one Play button. It plays a short note that fades out: a plop. |

## Run it
Nothing to install for the page. Open `tone.html` in a web browser and click **Play**.

## Try it
1. Change `440` to `220`. Lower note (half the wiggles a second).
2. Change both `0.6`s to `2`. A longer fade.
3. Change `linearRampToValueAtTime(1,` to `linearRampToValueAtTime(0.2,`. Quieter.
4. Go to strudel.cc, type three notes, and press Ctrl+Enter to play.

## A real recording, shaped by numbers
Numbers can make a sound, and they can also reshape one you recorded: a clap, a door, a cough into your elbow. These lines use ffmpeg (free). Keep your speakers low.

0. **A sound to start with.** Record your own (a phone works; save it as `yours.wav`), or make a test plop with no microphone:
   `ffmpeg -f lavfi -i "sine=frequency=660:duration=0.5" -af "afade=t=out:st=0.1:d=0.4" yours.wav`
1. **One known speed first:** `ffmpeg -i yours.wav -ar 48000 clip.wav` (48,000 numbers a second, so the next line knows what it's changing).
2. **Bigger, like slowing a tape:** `ffmpeg -i clip.wav -af "asetrate=48000*0.7,aresample=48000" big.wav`. Lower *and* slower together, the way a slowed record sounds. Try `0.5` for a giant, `1.5` for a mouse.
3. **Slower, same note:** `ffmpeg -i clip.wav -af "atempo=0.7" slow.wav`. Only the speed changes. Play it next to `big.wav`: that's the difference between "tape" and "tempo".
4. **Muffled, as if behind a door or caught in an elbow:** `ffmpeg -i clip.wav -af "lowpass=f=600" muffled.wav`. The filter lets the low part through and turns the bright part down. A smaller number muffles more; `3000` is just a little softer.
5. **How loud is it?** `ffmpeg -i big.wav -af volumedetect -f null -` prints `max_volume`. At `0 dB` or close to it, it may crackle; turn it down with `-af "volume=0.5"`.

**Where did the sound come from?** A sound you recorded yourself is yours. One you downloaded has a license, and it's on the page where it was first uploaded, not on a site that copied it there later, so follow it back. On Freesound (https://freesound.org), CC0 means use it almost any way you like; CC-BY means use it and name the person who made it; "NonCommercial" (NC) means not in anything that earns money, like a video with ads. Some free sounds are now made by AI, and some sites say so in the tags; decide if that matters to you.

## Tools
**We used:** a web browser (its built-in Web Audio); for shaping a recording, ffmpeg.
**Others that do the same job (free):** for shaping a recording, Audacity (its Effect menu changes speed, tempo and pitch, and has a low-pass filter) or SoX; Freesound and OpenGameArt for free sounds (check each one's license). For music: Strudel (music in your browser), Sonic Pi (music from code), LMMS (make music), Audacity (record and edit), ffmpeg (mix, measure, convert).

## Make it count
*Rough is fine. Make it with care.* Listen all the way through before you share. Keep your speakers low the first time you try a new number.
