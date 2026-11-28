# compare.py: are two sound files the same? Python only, nothing to install.
# Run:  python3 compare.py out/first.wav out/page.wav
# Says "same" when every sample is within the smallest step a 16-bit file can hold (1 in 32768).
# Why not exactly equal? A browser's math can round a very few samples one step differently from run to run.
# That's far too small to hear. Anything bigger, and it tells you where in time the two files part ways.
import array, sys, wave

def load(path):
    with wave.open(path) as w:
        return w.getframerate(), w.getnchannels(), array.array("h", w.readframes(w.getnframes()))

(ra, ca, a), (rb, cb, b) = load(sys.argv[1]), load(sys.argv[2])
if (ra, ca) != (rb, cb):
    sys.exit(f"different: {ra} Hz x{ca} vs {rb} Hz x{cb}")
if len(a) != len(b):
    sys.exit(f"different: lengths {len(a) / ca / ra:.3f} s vs {len(b) / cb / rb:.3f} s")
off = [i for i in range(len(a)) if abs(a[i] - b[i]) > 1]
if not off:
    tiny = sum(1 for i in range(len(a)) if a[i] != b[i])
    print("same" + (f" ({tiny} samples one step apart, too small to hear)" if tiny else ""))
else:
    first = off[0] / ca / ra
    sys.exit(f"different: {len(off)} samples, from {first:.3f} s, biggest gap {max(abs(a[i] - b[i]) for i in off)} steps")
