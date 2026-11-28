# make_jingle.py: makes jingle.wav (an original 8-second tune) and beats.json (when its beats land).
# No samples and no libraries: just the math for a sound wave, written with Python's wave module.
# Run:  python3 make_jingle.py     Change TEMPO or NOTES and run again; beats.json follows.
import json, math, random, struct, wave

RATE = 44100
SECONDS = 8
TEMPO = 120                      # beats per minute: 120 = a beat every half second
NOTES = [60, 64, 67, 72, 67, 64, 62, 65, 69, 74, 69, 65, 64, 67, 71, 76]   # one note per beat (MIDI numbers)
random.seed(7)                   # the same noise every time, so the file is the same every time

beat_len = 60 / TEMPO
beats = [round(i * beat_len, 3) for i in range(int(SECONDS / beat_len))]
out = [0.0] * (RATE * SECONDS)

def add(start, length, fn):
    i0 = int(start * RATE)
    for i in range(min(int(length * RATE), len(out) - i0)):
        out[i0 + i] += fn(i / RATE)

for n, b in enumerate(beats):
    # a thump on every beat: a sine that falls in pitch
    add(b, 0.18, lambda x: 0.7 * math.sin(2 * math.pi * (110 - 400 * x) * x) * math.exp(-x * 18))
    # a note: a sine plus a quieter one an octave up
    f = 440 * 2 ** ((NOTES[n % len(NOTES)] - 69) / 12)
    add(b, 0.4, lambda x: 0.25 * math.exp(-x * 7) * (math.sin(2 * math.pi * f * x) + 0.3 * math.sin(4 * math.pi * f * x)))
    # a tick of noise halfway between beats
    add(b + beat_len / 2, 0.04, lambda x: 0.12 * (random.random() * 2 - 1) * math.exp(-x * 90))

peak = max(abs(v) for v in out)
with wave.open("jingle.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
    w.writeframes(b"".join(struct.pack("<h", int(v / peak * 0.8 * 32767)) for v in out))
with open("beats.json", "w") as f:
    json.dump(beats, f); f.write("\n")
print(f"jingle.wav ({SECONDS}s) and beats.json ({len(beats)} beats)")
print("BEATS =", json.dumps(beats))
