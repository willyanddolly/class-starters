# speak.py: give your character a voice, on your own computer. Run: python3 speak.py
# Needs: pip install kokoro soundfile   (free, Apache-2.0, runs on a CPU;
#        the first run downloads the voice model)
from kokoro import KPipeline
import soundfile as sf

say = "Boo! I'm a pumpkin, and now I can talk."
voice = "am_puck"                      # try others: af_heart, bf_lily, am_michael ...
pipeline = KPipeline(lang_code="a")    # "a" is American English
for i, (words, sounds, audio) in enumerate(pipeline(say, voice=voice)):
    sf.write(f"line{i}.wav", audio, 24000)   # line0.wav: 24,000 dots of sound a second
