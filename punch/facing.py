#!/usr/bin/env python3
"""facing.py: does your character move the way it faces?

A character walking left while it still faces right looks like it's sliding
backwards. It's easy to miss by eye, so this checks for you. walk.csv says,
for every page, where the character is (x) and which way it faces.

Run:  python3 facing.py            (reads walk.csv)
      python3 facing.py yours.csv  (your own: the same three columns)

It prints each stretch where the character moves against the way it faces,
fast enough to see, for long enough to notice. If one is on purpose (a
moonwalk, a step back in surprise), put its pages in OK and run it again.
Python standard library only. It only reads the file.
"""
import csv
import sys

FPS = 30            # pages a second
SPEED = 75          # slower than this (pixels a second) doesn't count
LONGEST = 0.5       # shorter than this (seconds) doesn't count
OK = [(90, 104)]    # pages that move backwards on purpose: (first, last)

path = sys.argv[1] if len(sys.argv) > 1 else "walk.csv"
with open(path, newline="") as fh:
    rows = [(int(r["page"]), float(r["x"]), r["faces"].strip()) for r in csv.DictReader(fh)]


def on_purpose(page):
    return any(a <= page <= b for a, b in OK)


bad = []
for (p0, x0, _), (p1, x1, faces) in zip(rows, rows[1:]):
    speed = (x1 - x0) * FPS / (p1 - p0)
    going = "right" if speed > 0 else "left"
    wrong = abs(speed) >= SPEED and going != faces and not on_purpose(p1)
    bad.append((p1, wrong, going, faces))

found, start = 0, None
for i, (page, wrong, going, faces) in enumerate(bad + [(None, False, "", "")]):
    if wrong and start is None:
        start = i
    if not wrong and start is not None:
        first, last = bad[start][0], bad[i - 1][0]
        seconds = (last - first + 1) / FPS
        if seconds >= LONGEST:
            found += 1
            print(f"pages {first}-{last} ({seconds:.1f} s): moves {bad[start][2]}, faces {bad[start][3]}")
        start = None

if found:
    print(f"{found} stretch(es) slide backwards. Turn the character, or add the pages to OK if it's on purpose.")
else:
    print("ok: it moves the way it faces")
