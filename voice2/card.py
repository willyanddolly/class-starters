# card.py: say one line in the voice a card describes. Run:
#     python3 card.py cards/narrator.json "A line to say."
# It writes out/narrator.wav (the card's name). It doesn't play anything: open the file yourself.
#
# A voice card is a small JSON file. Every line in it changes the sound:
#   voice  a Kokoro voice name: af_heart, bm_george, am_puck ...
#   speed  1.0 is normal; 0.8 is slower; 1.2 is faster
#   blend  OPTIONAL: a second voice and its weight. weight 0.3 = 70% main voice + 30% second voice.
#          We average the two voices' numbers by that weight. Leave it out for a plain voice.
#   pitch  semitones up (+) or down (-), by the TAPE METHOD. 12 semitones = one octave.
#   seed   a number that fixes the randomness, so the same card says the same line the same way
#   golden a test sentence for golden.py (see README, "Keep it the same")
#
# The tape method, plainly: record slowly, then play the recording faster, like a tape machine.
# Playing faster raises the pitch AND the speed together. So to land on the speed you want, we
# first make the voice slower by the same amount, and then speed it up. Pitch moves, tempo
# ends up where the card says, and there are none of the warbles that "change pitch, keep speed"
# tools can add. The maths lives in kit.py (tape_factor and tape).
#
# Needs the packages in README.md. The first run downloads the voice model once (about 340 MB).
import sys
from pathlib import Path

import kit


def main():
    if len(sys.argv) != 3:
        sys.exit('Use: python3 card.py cards/narrator.json "A line to say."')
    card_path, text = Path(sys.argv[1]), sys.argv[2]
    card = kit.load_card(card_path)
    audio = kit.render(card, text)
    out = kit.HERE / "out" / f"{card_path.stem}.wav"
    kit.write_wav(out, audio)
    print(f"{out}  ({len(audio) / kit.SR:.1f} seconds)")


main()
