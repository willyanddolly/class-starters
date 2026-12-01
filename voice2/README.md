# voice2: Say It Right

A free voice can say almost anything. This folder helps you make it say things *right*, and say them the same way tomorrow. Everything runs on your own computer.

It builds on the `voice/` folder (get a line talking), but you don't need to have done that one first.

## What's here
| File | What it does |
|---|---|
| `cards/narrator.json`, `cards/small-bird.json` | Two voice cards for two made-up characters. A card is a small file that says how a voice sounds. |
| `card.py` | Says a line in a card's voice and saves it to `out/`. |
| `sounds.py` | Prints the sounds a line is *planned* with, without speaking. The quick check. `--twoway` also flags words said two ways (read, record). |
| `listen.py` | **Optional.** Reads a sound file back to text, with word times. Needs one extra install. |
| `golden.py` | Remembers what one fixed test line sounds like, and later tells you whether it still does. |
| `takes.py` | Remembers every take you kept, exactly, and later tells you which ones changed. |
| `kit.py` | Shared helpers the others use. Read it if you're curious; you don't run it. |
| `requirements.lock` | The exact package versions this folder was tested with. |

## Set up
You need Python 3.10, 3.11 or 3.12 (Kokoro doesn't run on newer ones yet). Make a private folder of packages, then install the pinned versions:

```
python3.11 -m venv .venv && . .venv/bin/activate
pip install -r requirements.lock --extra-index-url https://download.pytorch.org/whl/cpu
```

That installs, among others: `kokoro==0.9.4`, `misaki==0.9.4` (Kokoro's phonemizer, the part that turns words into sounds), `torch==2.15.0` (the CPU build), `numpy==2.4.6` and `soundfile==0.14.0`. No sudo, no graphics card needed. The list also includes the small English language file (`en-core-web-sm`) from its public GitHub release. That's listed in the file, so nothing else is fetched behind your back.

**The one-time model download.** The first time you run `card.py` or `golden.py`, it downloads the voice model: about **340 MB**, from Hugging Face, into `models/` next to the scripts. It is pinned to one exact version (see `MODEL_COMMIT` in `kit.py`), so your voice matches ours. After that, nothing is downloaded; run it with no internet and it still works. `sounds.py` needs no model at all.

To keep models somewhere else, set `VOICE2_MODELS` to that folder first.

## Each script

### `card.py`: say a line
```
python3 card.py cards/narrator.json "Once upon a time, a small bird sat on a very large hat."
```
It writes `out/narrator.wav`. Open it yourself; the script doesn't play anything.

A voice card has these lines:

| Line | What it does |
|---|---|
| `voice` | The main Kokoro voice (`af_heart`, `bm_george`, `am_puck` ...). |
| `speed` | 1.0 is normal. 0.85 is slower. 1.2 is faster. |
| `blend` | *Optional.* A second voice and a `weight`. `0.3` means 70% main voice, 30% second voice. We average the two voices' numbers by that weight. |
| `pitch` | Semitones up (+) or down (-), by the **tape method**. 12 is one octave. |
| `seed` | A number that fixes the randomness, so the same card says the same line the same way. |
| `golden` | A test sentence for `golden.py`. |

**The tape method.** Play a tape faster and everything rises together: pitch, the size of the voice, and speed. Slow it down and it all drops. Many "change the pitch, keep the speed" tools stretch time to keep the speed, and that can leave a warble. The tape method has no stretching. The one catch is that the line comes out shorter or longer, so `card.py` first makes the voice slower by the same amount, then plays it up. Pitch moves, and the speed ends up where the card says. The few lines that do it are `tape_factor` and `tape` in `kit.py`.

### `sounds.py`: look before you listen
```
python3 sounds.py "Open hello dot [py](/pˈiː wˈaɪ/)."
```
It prints the words and, under them, the sounds Kokoro plans. Nothing is spoken and no model is loaded, so it takes a second. A stressed vowel has a mark (ˈ). A word with no stressed vowel, or one that looks spelled out letter by letter, is a word to fix.

A real example from making these classes. A file name, `hello.py`, is easy to read wrong. We wanted "hello dot P Y" (two letters: *pee why*). Here are the planned sounds with a one-word tag, and with a two-word tag: an extra "pee", and the stops dropped.

```
$ python3 sounds.py "To run the script, type python3 hello dot [py](/pˈiː wˈaɪ/). On Windows, it's [py](/pˈiː wˈaɪ/), hello dot [py](/pˈiː wˈaɪ/)."
1. To run the script, type python3 hello dot py. On Windows, it's py, hello dot py.
   tə ɹˈʌn ðə skɹˈɪpt, tˈIp pˈIθˌɑn θɹˈi həlˈO dˈɑt pˈiː wˈaɪ. ˌɔn wˈɪndOz, ɪts pˈiː wˈaɪ, həlˈO dˈɑt pˈiː wˈaɪ.

$ python3 sounds.py "To run the script, type python3 hello dot [P Y](/pˈiː wˈaɪ/). On Windows, it's [P Y](/pˈiː wˈaɪ/), hello dot [P Y](/pˈiː wˈaɪ/)."
1. To run the script, type python3 hello dot P Y. On Windows, it's P Y, hello dot P Y.
   tə ɹˈʌn ðə skɹˈɪpt, tˈIp pˈIθˌɑn θɹˈi həlˈO dˈɑt pˈiː wˈaɪ ˌɔn wˈɪndOz, ɪts pˈi pˈiː wˈaɪ həlˈO dˈɑt pˈi pˈiː wˈaɪ
```

Look at the end of the second one: `ɪts pˈi pˈiː wˈaɪ` and `dˈɑt pˈi pˈiː wˈaɪ`. There is an extra "pee" (`pˈi`) before each tag, so a voice says "pee pee why". And the full stops are gone: nothing after `wˈaɪ` before "On Windows", and none at the end. With the one-word tag `[py]` the sounds are right and the stops stay. The fix is a one-word tag: pin the sounds of `[py]`. (It only shows up when an earlier two-word tag ends a sentence, so a short test line can look fine. Check the long line.)

And the same line as a plain word, with nothing pinned, as a quick check of what happens:
```
$ python3 sounds.py "Hello dot py."
1. Hello dot py.
   həlˈO dˈɑt pˈI.
```
That `pˈI` is "pie". A voice would say "hello dot pie". That's why we pin it.

#### `--twoway`: words spelled the same, said two ways
Some words have two sounds with the same letters: *read* and *read*, *record* and *record*, *use*, *close*, *live*, *tear*. The voice guesses which one from the sentence, and short lines fool it. Speech-to-text can't catch these either, because it writes the same word both ways. `--twoway` lists each one in your line, the sound the voice picked, and the pin for the other:

```
$ python3 sounds.py --twoway "Audacity: record and edit."
1. Audacity: record and edit.
   ɔdˈæsəTi: ɹˈɛkəɹd ænd ˈɛdət.
   two-way: record -> ɹˈɛkəɹd = REC-ord: a thing, like a vinyl record
            meant rih-CORD: to record? pin it: [record](/ɹəkˈɔɹd/)
```

That one is a real mistake from these classes: a short line, and the voice said the noun. A whole sentence often fixes it ("Audacity lets you record and edit." comes out right). If it doesn't, use the pin it prints. The list of words is at the top of `sounds.py`; it isn't every two-way word there is, so add your own the same way. Even an everyday sentence can fool it: "I read books every day." comes out as "red". So check, and listen.

### `listen.py`: let a machine listen (optional)
```
python3 listen.py out/narrator.wav
```
It prints each word it heard and when. If it hears "turntable dot P" where you wrote "turntable dot py", a person might too. It needs one more install and a second download, about 460 MB the first time (a small English model, kept in `models/whisper/`):

```
pip install faster-whisper==1.2.1 av==16.1.0
```

(`av==16.1.0` matters: newer versions of that package break faster-whisper 1.2.1.) You can skip it; the rest of the folder doesn't need it. It's a helper, not a judge: speech-to-text makes mistakes of its own, so listen yourself last.

### `golden.py`: keep it the same
```
python3 golden.py save  cards/narrator.json
python3 golden.py check cards/narrator.json
```
`save` renders the card's `golden` line and saves a small fingerprint to `golden/narrator.json`: how long it is, how loud it is, and how its energy is spread over seven bands from deep to high. `check` renders it again and says **same**, or **different** and what moved and by how much. Tiny differences between computers are allowed. Here's what ours said on the machine that made it:

```
same (length 5.059s, loudness -25.81 dB, all 7 bands within 1.0 dB)
```

The fingerprint is coarse: it catches a changed model, a changed speed or a different voice, and it can miss a small change. It tells you where to look; your ears decide.

### `takes.py`: check every take, exactly
```
python3 takes.py save  out/
python3 takes.py check out/
```
`golden.py` checks one test line, roughly. `takes.py` checks every take you kept, exactly: `save` writes a fingerprint (a SHA-256 checksum) of each `.wav` into `takes.sha256`, and `check` says **same**, **different** or **missing** for each one, then `all match` or how many changed. One changed sample is enough to show up. On our computer, the same card and the same line made the same file twice, byte for byte, so `all match` is what you should see when nothing changed. After an update or on a new computer, a `different` take means the model, a package or the computer changed something: listen to that one before you use it. Keep `takes.sha256` with your project.

**What has to stay fixed for a voice to sound the same tomorrow:**
1. The model files (pinned in `kit.py` to one exact version).
2. The packages (`requirements.lock`).
3. The voice card. Don't edit a card a finished project used; copy it to a new name.
4. A golden line you check after any upgrade or on a new computer, and `takes.py check` for the takes you already kept.

## Write for the ear
The voice reads what you write the way a person reads a script, so write the script for listening.

**Punctuation is phrasing.** Commas and full stops make pauses, and a question mark lifts the end. Compare:
```
$ python3 sounds.py "Wait, what? No. Yes!"
1. Wait, what? No. Yes!
   wˈAt, wˌʌt? nˈO. jˈɛs!
```
Every mark stays in the sounds. A line with no punctuation at the end has no ending mark in its sounds either: it runs on.

**Lean on a small word with `[word](+2)`.** "Who *will* bell the cat?" Small words like "will" are normally light:
```
$ python3 sounds.py "Who will bell the cat?"
   hˌu wɪl bˈɛl ðə kˈæt?
$ python3 sounds.py "Who [will](+2) bell the cat?"
   hˌu wˈɪl bˈɛl ðə kˈæt?
```
"will" now carries the stress mark (ˈ). It does nothing to a word that is already stressed.

**Pin a word's sounds** with `[word](/sounds/)` when it reads wrong. Use `sounds.py` to find the sounds of a word that sounds right, copy them in, and check again.

**Use real words, not hums.** A voice can't read "Mm-hm" or "Shh" the way you hear them in your head:
```
$ python3 sounds.py "Mm-hm. Shh. Yep! Quiet!"
1. Mm-hm. Shh. Yep! Quiet!
   mhm. ˌɛsˌAʧˈAʧ. jˈɛp! kwˈIət!
```
"Mm-hm" became `mhm`, with no vowel to say. "Shh" became `ˌɛsˌAʧˈAʧ`: "ess, aitch, aitch", the letters read out loud. "Yep!" and "Quiet!" came out as real words with stressed vowels. So write the word that does the same job: "Yep!", "That's right.", "Let me see…", "Quiet!"

## Try it
1. Run `card.py` on both cards with the same line. Open both files and compare.
2. In `cards/narrator.json`, change `pitch` from -1 to -4. Run it again.
3. Change the narrator's `blend` weight from `0.25` to `0.5`, then to `0`.
4. Copy a card to a card for a character of your own. Pick its voice, speed and pitch, and give it a `golden` line.
5. Run `sounds.py` on a line with a file name, a number or a short word in it. Fix anything that looks spelled out.
6. Check one line three ways: `sounds.py`, then listen to it, then (if you installed it) `listen.py`.
7. `golden.py save` a card, change its `speed`, then `golden.py check` it, and read what it says.

## Care, not guarantees
- Use your own voice, or a voice you have permission for.
- Never make a voice sound like a real person without their OK.
- Check a voice's license before you share what it says. Kokoro's own license is free to use (Apache-2.0); other voices have their own rules.
- You're in charge of your computer. Check what you paste, only run files you trust, and keep your system updated. The pinned list is one more layer of care, not a promise.

## Tools
**We used:** Kokoro (free; Apache-2.0), its phonemizer misaki (Apache-2.0), and, for the optional `listen.py`, faster-whisper (free; MIT).
**Others that do the same job (free):** Piper (a free speech engine; each voice has its own license, so check the one you pick), espeak-ng (free, very small, and robotic), and your own voice with a recorder (Audacity, or a phone).

## Make it count
*Rough is fine. Make it with care.* Your own voice is something only you can add. Make a lot of takes; share the one you'd stand behind.
