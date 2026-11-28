# golden.py: keep a voice the same tomorrow. Run:
#     python3 golden.py save  cards/narrator.json    # remember what the golden line sounds like
#     python3 golden.py check cards/narrator.json    # later: does it still sound like that?
#
# A "golden line" is one fixed test sentence (the card's "golden" line). "save" renders it and
# writes a small fingerprint to golden/<name>.json: how long it is, how loud it is, and how its
# energy is spread over seven bands from deep to high. "check" renders it again and compares.
#
# Run "check" after anything changes: a package upgrade, a new computer, new model files.
# "same" means the numbers match within a small allowance (tiny differences between computers
# are normal). "different" tells you which number moved and by how much. Then LISTEN to it.
# Numbers can't hear: they only tell you where to look.
import json
import sys
from pathlib import Path

import kit

# how far a number may move and still count as "same"
ALLOW_SECONDS = 0.02    # 2% of the length
ALLOW_DB = 0.5          # decibels, for loudness
ALLOW_BAND_DB = 1.0     # decibels, for each band


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("save", "check"):
        sys.exit("Use: python3 golden.py save|check cards/narrator.json")
    mode, card_path = sys.argv[1], Path(sys.argv[2])
    card = kit.load_card(card_path)
    if "golden" not in card:
        sys.exit(f'{card_path}: add a "golden" line (a test sentence) to the card first')
    saved = kit.HERE / "golden" / f"{card_path.stem}.json"
    now = kit.fingerprint(kit.render(card, card["golden"]))
    if mode == "save":
        saved.parent.mkdir(exist_ok=True)
        saved.write_text(json.dumps(now, indent=2) + "\n")
        print(f"saved {saved}")
        return
    if not saved.exists():
        sys.exit(f"No saved fingerprint yet. Run: python3 golden.py save {card_path}")
    was = json.loads(saved.read_text())
    problems = []
    rel = abs(now["seconds"] - was["seconds"]) / was["seconds"]
    if rel > ALLOW_SECONDS:
        problems.append(f"length: {was['seconds']}s -> {now['seconds']}s ({rel * 100:.1f}% off)")
    d = now["loudness_db"] - was["loudness_db"]
    if abs(d) > ALLOW_DB:
        problems.append(f"loudness: {was['loudness_db']} -> {now['loudness_db']} dB ({d:+.2f} dB)")
    for i, (a, b) in enumerate(zip(was["bands_db"], now["bands_db"])):
        lo, hi = kit.BANDS[i], kit.BANDS[i + 1]
        if abs(b - a) > ALLOW_BAND_DB:
            problems.append(f"band {lo}-{hi} Hz: {a} -> {b} dB ({b - a:+.1f} dB)")
    if problems:
        print("different:")
        for p in problems:
            print("  " + p)
        print("Listen to it before you use the new setup.")
        sys.exit(1)
    print(f"same (length {now['seconds']}s, loudness {now['loudness_db']} dB, all 7 bands within {ALLOW_BAND_DB} dB)")


main()
