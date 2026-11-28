# sounds.py: show the sounds a line will be spoken with, without speaking it. Run:
#     python3 sounds.py "Open hello dot [py](/pˈiː wˈaɪ/)."
#     python3 sounds.py --twoway "Audacity: record and edit."
# It prints each chunk of your text and the "phonemes" (the little sound symbols) Kokoro
# planned for it. Nothing is played and no model is loaded, so it's quick and works offline.
#
# How to read it: the symbols are Kokoro's own spelling of sounds. A stressed vowel carries a
# mark: ˈ (main stress) or ˌ (second stress). If a word you expected has no stressed vowel, or
# looks like letters read one by one, it probably won't sound right: fix the word, or pin its sounds.
#
# --twoway also lists every word that's spelled the same but said two ways (read and read,
# record and record): which sound the voice picked, and the pin for the other one. The voice
# guesses from the sentence, and short lines fool it. Speech-to-text can't catch these, because
# it writes the same word either way. So look here, and listen.
#
# Markup Kokoro reads inside your text:
#   [word](+2)           lean on a small word (stress); -2 leans away
#   [word](/phonemes/)   pin the exact sounds of a word
import sys

import kit

# Two-way words: the sounds Kokoro uses for each meaning, and a plain hint for each.
# It's not every one there is; add your own the same way.
TWOWAY = {
    "read": [("ɹˈid", "reed: to read, now"), ("ɹˈɛd", "red: already read")],
    "record": [("ɹˈɛkəɹd", "REC-ord: a thing, like a vinyl record"), ("ɹəkˈɔɹd", "rih-CORD: to record")],
    "records": [("ɹˈɛkəɹdz", "REC-ords: things"), ("ɹəkˈɔɹdz", "rih-CORDS: it records")],
    "use": [("jˈus", "yoos: a use"), ("jˈuz", "yooz: to use")],
    "uses": [("jˈusᵻz", "YOO-siz: the noun"), ("jˈuzᵻz", "YOO-ziz: it uses")],
    "close": [("klˈOs", "cloce: near"), ("klˈOz", "cloze: to shut")],
    "closes": [("klˈOsᵻz", "near, the noun"), ("klˈOzᵻz", "it shuts")],
    "live": [("lˈɪv", "liv: to live"), ("lˈIv", "lyve: a live show")],
    "lead": [("lˈid", "leed: to lead"), ("lˈɛd", "led: the metal")],
    "wind": [("wˈɪnd", "the wind that blows"), ("wˈInd", "to wind a clock")],
    "tear": [("tˈɪɹ", "a tear when you cry"), ("tˈɛɹ", "to tear paper")],
    "minute": [("mˈɪnət", "a minute of time"), ("mInˈut", "my-NOOT: tiny")],
    "object": [("ˈɑbʤəkt", "OB-ject: a thing"), ("əbʤˈɛkt", "ob-JECT: to disagree")],
    "present": [("pɹˈɛzᵊnt", "PREZ-ent: a gift, or now"), ("pɹizˈɛnt", "pre-ZENT: to show")],
    "project": [("pɹˈɑʤˌɛkt", "PROJ-ect: a piece of work"), ("pɹəʤˈɛkt", "pro-JECT: to throw an image")],
    "content": [("kˈɑntɛnt", "CON-tent: what's inside"), ("kəntˈɛnt", "con-TENT: happy")],
    "perfect": [("pˈɜɹfəkt", "PER-fect: just right"), ("pəɹfˈɛkt", "per-FECT: to make just right")],
    "produce": [("pɹˈOdˌus", "PRO-duce: vegetables"), ("pɹədˈus", "pro-DUCE: to make")],
    "refuse": [("ɹəfjˈuz", "re-FUSE: to say no"), ("ɹˈɛfjˌus", "REF-use: trash")],
    "desert": [("dˈɛzəɹt", "DEZ-ert: sand"), ("dəzˈɜɹt", "de-ZERT: to leave")],
    "separate": [("sˈɛpəɹət", "SEP-rit: apart"), ("sˈɛpəɹˌAt", "SEP-a-rate: to pull apart")],
    "subject": [("sˈʌbʤɛkt", "SUB-ject: a topic"), ("səbʤˈɛkt", "sub-JECT: to put through")],
    "convert": [("kənvˈɜɹt", "con-VERT: to change"), ("kˈɑnvˌɜɹt", "CON-vert: a person who changed")],
    "wound": [("wˈund", "woond: a hurt"), ("wˈWnd", "wownd: wound up")],
    "bow": [("bˈO", "boh: a bow and arrow, a ribbon"), ("bˈW", "bow: to bend")],
    "row": [("ɹˈO", "roh: a line, or to row a boat"), ("ɹˈW", "row: an argument")],
    "bass": [("bˈAs", "base: low music"), ("bˈæs", "bass: the fish")],
    "does": [("dˈʌz", "duz: it does"), ("dˈOz", "doze: female deer")],
}


def twoway(result):
    """Each two-way word in one chunk: the sound picked, what it means, and the pin for the other."""
    for tok in result.tokens or []:
        ways = TWOWAY.get(tok.text.lower())
        if not ways:
            continue
        got = tok.phonemes or ""
        picked = next(((p, h) for p, h in ways if p == got), None)
        if picked:
            other = next((p, h) for p, h in ways if p != got)
            print(f"   two-way: {tok.text} -> {got} = {picked[1]}")
            print(f"            meant {other[1]}? pin it: [{tok.text}](/{other[0]}/)")
        else:
            print(f"   two-way: {tok.text} -> {got} (" + " or ".join(f"{p} = {h}" for p, h in ways) + ")")


def main():
    args = sys.argv[1:]
    check = "--twoway" in args
    args = [a for a in args if a != "--twoway"]
    if not args:
        sys.exit('Use: python3 sounds.py "Open hello dot [py](/pˈiː wˈaɪ/)."\n'
                 '     python3 sounds.py --twoway "Audacity: record and edit."')
    # model=False: plans the sounds, speaks nothing
    pipe = kit.pipeline(speak=False)
    for n, result in enumerate(pipe(" ".join(args)), 1):
        # the words as written, then the sounds Kokoro planned
        print(f"{n}. {result.graphemes}")
        print(f"   {result.phonemes}")
        if check:
            twoway(result)


main()
