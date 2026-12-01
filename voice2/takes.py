#!/usr/bin/env python3
"""takes.py: did any of my finished voice takes change?

golden.py checks one test line, roughly. This checks every take you kept,
exactly: it saves a fingerprint (a SHA-256 checksum) of each sound file, and
later tells you which files still match and which don't. Any change at all,
even one tiny sample, shows up.

Run:  python3 takes.py save  out/     (after you're happy with your takes)
      python3 takes.py check out/     (after an update, or on a new computer)

The list goes in takes.sha256 next to this script. Keep it with your project.
If a check says "different" and you didn't change the card or the words,
something else changed: the voice model, a package, or the computer. Listen
to that take before you use it. Python standard library only; it only reads
your sound files and writes takes.sha256.
"""
import hashlib
import pathlib
import sys

LIST = pathlib.Path(__file__).resolve().parent / "takes.sha256"


def fingerprint(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


if len(sys.argv) != 3 or sys.argv[1] not in ("save", "check"):
    sys.exit("Usage: python3 takes.py save FOLDER   or   python3 takes.py check FOLDER")
mode, folder = sys.argv[1], pathlib.Path(sys.argv[2])
files = sorted(folder.glob("*.wav"))
if mode == "save":
    if not files:
        sys.exit(f"No .wav files in {folder}. Make your takes first.")
    LIST.write_text("".join(f"{fingerprint(f)}  {f.name}\n" for f in files))
    print(f"saved {len(files)} take(s) to {LIST.name}")
    sys.exit(0)
if not LIST.exists():
    sys.exit("No takes.sha256 yet. Run: python3 takes.py save FOLDER")
saved = dict(reversed(line.split("  ", 1)) for line in LIST.read_text().split("\n") if line)
saved = {name.strip(): h for name, h in saved.items()}
changed = 0
for name, h in sorted(saved.items()):
    f = folder / name
    if not f.exists():
        print(f"missing    {name}")
        changed += 1
    elif fingerprint(f) == h:
        print(f"same       {name}")
    else:
        print(f"different  {name}: listen to it before you use it")
        changed += 1
print("all match" if not changed else f"{changed} take(s) differ or are missing")
sys.exit(1 if changed else 0)
