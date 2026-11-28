# kit.py: the shared helpers for this folder. You don't run it; the other files import it.
#
# What's in here, in plain words:
#   1. WHERE the voice model lives, and how it is downloaded the first time (and only then).
#   2. How a voice card (a small JSON file) becomes a voice: pick a voice, mix in a second one,
#      set the speed.
#   3. The tape method: how to raise or lower the pitch of a voice.
#   4. A "fingerprint" of a sound, used by golden.py.
#
# Needs: pip install -r the lines in README.md (kokoro, soundfile, numpy; all free).
import json
import warnings
import os
import re
from pathlib import Path

import numpy as np

warnings.filterwarnings("ignore", category=FutureWarning)   # harmless notices from a package; this hides them
warnings.filterwarnings("ignore", message="dropout option")
HERE = Path(__file__).resolve().parent
SR = 24000   # Kokoro makes 24,000 dots of sound a second

# The model files are pinned to one exact version (a "commit" on Hugging Face), so the voice
# is the same tomorrow as today. Changing this line changes every voice: see README, "Keep it the same".
MODEL_REPO = "hexgrad/Kokoro-82M"
MODEL_COMMIT = "f3ff3571791e39611d31c381e3a41a3af07b4987"
MODEL_FILES = ["config.json", "kokoro-v1_0.pth", "voices/*.pt"]   # about 340 MB in all

# Models go in models/ next to these scripts, unless you set VOICE2_MODELS to another folder.
MODELS = Path(os.environ.get("VOICE2_MODELS", HERE / "models"))


def model_dir():
    """The folder holding the pinned Kokoro files. The FIRST run downloads them (one time,
    needs the internet); every later run reads them from your disk and uses no network."""
    path = MODELS / f"kokoro-{MODEL_COMMIT[:7]}"
    if not (path / ".complete").exists():
        from huggingface_hub import snapshot_download
        print(f"First run: downloading the voice model (about 340 MB) to {path}")
        snapshot_download(MODEL_REPO, revision=MODEL_COMMIT, allow_patterns=MODEL_FILES, local_dir=path)
        (path / ".complete").touch()
    return path


def model_ready():
    return (MODELS / f"kokoro-{MODEL_COMMIT[:7]}" / ".complete").exists()


def pipeline(speak=True):
    """Kokoro's pipeline for American English. speak=False loads only the part that turns
    words into sounds (no model, no download): that's what sounds.py uses."""
    from kokoro import KModel, KPipeline
    if not speak:
        return KPipeline(lang_code="a", repo_id=MODEL_REPO, model=False)
    path = model_dir()
    model = KModel(repo_id=MODEL_REPO, config=str(path / "config.json"), model=str(path / "kokoro-v1_0.pth"))
    return KPipeline(lang_code="a", repo_id=MODEL_REPO, model=model)


def load_card(path):
    card = json.loads(Path(path).read_text())
    for key in ("voice", "speed", "pitch", "seed"):
        if key not in card:
            raise SystemExit(f"{path}: the card has no \"{key}\" line")
    return card


def blend_voice(card):
    """The card's voice as numbers. With a "blend", average two voices by weight:
    weight 0.3 means 70% of the main voice and 30% of the second one."""
    import torch
    v = model_dir() / "voices"
    main = torch.load(v / f"{card['voice']}.pt", weights_only=True)
    blend = card.get("blend")
    if not blend:
        return main
    other = torch.load(v / f"{blend['voice']}.pt", weights_only=True)
    w = float(blend["weight"])
    return (1 - w) * main + w * other


def tape_factor(semitones):
    """How much faster the tape plays for a pitch change. 12 semitones = one octave = 2x."""
    return 2 ** (semitones / 12)


def tape(audio, semitones):
    """The tape method. Play a recording faster and everything rises together: pitch, and
    the voice's size (the "formants"), and tempo. No time-stretching, so no warble.
    Here we do it by taking a new sample every `factor` steps along the old audio."""
    if not semitones:
        return audio
    factor = tape_factor(semitones)
    new_len = int(len(audio) / factor)
    spots = np.arange(new_len) * factor
    return np.interp(spots, np.arange(len(audio)), audio).astype(np.float32)


def render(card, text):
    """One line of text -> audio (a numpy array at 24,000 a second), exactly as the card says."""
    import torch
    torch.manual_seed(int(card["seed"]))        # the same seed, the same take
    semitones = card["pitch"]
    # The tape shortens the sound by `factor`, so make it slower first to end at the card's speed.
    speed = card["speed"] / tape_factor(semitones)
    pipe = pipeline()
    voice = blend_voice(card)
    parts = [a.numpy() for _, _, a in pipe(text, voice=voice, speed=speed)]
    if not parts:
        raise SystemExit("Nothing to say: the line came out empty.")
    return tape(np.concatenate(parts), semitones)


# ---- fingerprints (used by golden.py) ----
BANDS = [0, 200, 400, 800, 1600, 3200, 6400, 12000]   # Hz edges of the coarse spectrum


def fingerprint(audio):
    """A small summary of a sound: how long, how loud, and how its energy is spread across
    seven bands from deep to high. Two renders that sound the same give nearly the same numbers."""
    seconds = len(audio) / SR
    loud = 20 * np.log10(np.sqrt(np.mean(audio ** 2)) + 1e-9)
    spectrum = np.abs(np.fft.rfft(audio)) ** 2
    freqs = np.fft.rfftfreq(len(audio), 1 / SR)
    bands = []
    for lo, hi in zip(BANDS[:-1], BANDS[1:]):
        e = spectrum[(freqs >= lo) & (freqs < hi)].sum()
        bands.append(round(float(10 * np.log10(e + 1e-9)), 1))
    return {"seconds": round(float(seconds), 3), "loudness_db": round(float(loud), 2), "bands_db": bands,
            "model": MODEL_COMMIT[:7]}


def write_wav(path, audio):
    import soundfile as sf
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), audio, SR)
