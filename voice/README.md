# voice: Give Your Short a Voice

A few lines of Python turn written words into speech, on your own computer. Change the words, try another voice, run it again.

## What's here
| File | What it is |
|---|---|
| `speak.py` | Says one line in a chosen voice and saves it as `line0.wav`. |

## Run it
Needs Python 3 and two free packages. The first run downloads the voice model (a few hundred MB), so it needs the internet once.

```
python3 -m venv .venv && . .venv/bin/activate
pip install kokoro soundfile
python3 speak.py
```

Then open `line0.wav`.

## Try it
1. Change the words in `say = "..."`.
2. Change `voice = "am_puck"` to `af_heart`, `bf_lily` or `am_michael`.
3. **Listen for two-way words.** Some words are spelled one way and said two ways: *read* (reed or red), *record*, *live*, *close*, *use*. The voice has to guess which one you mean, and sometimes it guesses wrong. If it does, change the words so only one way fits ("I'll read it" can become "I'll go through it"). To tell the voice exactly how to say a word instead, see the Say It Right class (the `voice2/` folder).
4. Read your whole script out loud yourself in one go, then cut it at the full stops in a free editor like Audacity. A phone recorder works too.

## Tools
**We used:** Kokoro (free to use, Apache-2.0).
**Others that do the same job (free):** your own voice and a recorder (Audacity, or a phone); Piper (free engine; each voice has its own license, so check the one you pick).

## Make it count
*Rough is fine. Make it with care.* A voice of your own is something only you can add. Check a voice's license before you share what it says.
