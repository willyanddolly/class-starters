# listen.py (OPTIONAL): read a sound file back to text, with the time each word was heard. Run:
#     python3 listen.py out/narrator.wav
# A speech-to-text model plays the listener: if it hears something different from what you
# wrote ("turntable dot P" for "turntable dot py"), a person may hear it wrong too. It's a
# helper, not a judge: it makes mistakes of its own, so your own ears get the last word.
#
# You don't need this file for anything else in the folder. It needs one more package
# (faster-whisper, free, MIT license) and a second model download the FIRST time (about 460 MB):
#     pip install faster-whisper==1.2.1
# Everything runs on your computer. Nothing is uploaded.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    args = sys.argv[1:]
    model_name = "small.en"                  # a small English model; or give a folder with --model
    if "--model" in args:
        i = args.index("--model")
        model_name = args[i + 1]
        del args[i:i + 2]
    if len(args) != 1:
        sys.exit("Use: python3 listen.py out/narrator.wav [--model small.en]")
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("listen.py is optional and needs one more package:  pip install faster-whisper==1.2.1")
    # download_root keeps the model next to these scripts instead of a hidden folder
    model = WhisperModel(model_name, device="cpu", compute_type="int8", download_root=str(HERE / "models" / "whisper"))
    segments, _ = model.transcribe(args[0], language="en", word_timestamps=True)
    text = []
    for seg in segments:
        for w in seg.words:
            print(f"{w.start:6.2f} - {w.end:6.2f}  {w.word.strip()}")
            text.append(w.word.strip())
    print("\nHeard:", " ".join(text))


main()
