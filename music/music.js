// ---- THE MUSIC: Tone.js (MIT, in vendor/tone) turns the score into sound ----
// makeSound() plays the whole score into a recording, faster than real time ("offline"), and
// gives back the sound. Nothing comes out of the speakers while it does this.

const VOLUME = {            // in decibels: 0 is full, every -6 is about half as loud. Start low.
  kick: -4,
  hat: -18,
  note: -8,
  sfx: -6,
  all: -4,                  // the whole mix
};
const LIMIT = -3;           // a limiter: nothing in the mix goes above this (decibels). Kind to ears.

async function makeSound() {
  seedRandom(SEED);
  const buffer = await Tone.Offline(({ transport }) => {
    // the whole mix goes through one volume and a limiter, then out
    const out = new Tone.Volume(VOLUME.all).chain(new Tone.Limiter(LIMIT), Tone.getDestination());

    const kick = new Tone.MembraneSynth({ volume: VOLUME.kick }).connect(out);
    const hat = new Tone.NoiseSynth({ volume: VOLUME.hat, envelope: { attack: 0.001, decay: 0.05, sustain: 0 } }).connect(out);
    const lead = new Tone.Synth({ volume: VOLUME.note, oscillator: { type: "triangle" },
                                  envelope: { attack: 0.01, decay: 0.2, sustain: 0.3, release: 0.3 } }).connect(out);
    const fxOut = new Tone.Volume(VOLUME.sfx).connect(out);

    // Every sound is placed at its exact second from the score. (Tone also has its own beat clock,
    // the Transport. We don't use it: one list of times is the whole point.)
    for (const [t, what, extra] of SCORE) {
      if (what === "kick") kick.triggerAttackRelease("C2", 0.1, t);
      else if (what === "hat") hat.triggerAttackRelease(0.05, t);
      else if (what === "note") lead.triggerAttackRelease(extra, 0.25, t);
      else if (what === "sfx") {
        const { samples, rate } = makeSfx(extra);
        const raw = Tone.getContext().rawContext.createBuffer(1, samples.length, rate);
        raw.copyToChannel(samples, 0);
        new Tone.Player(new Tone.ToneAudioBuffer(raw)).connect(fxOut).start(t);
      }
    }
  }, SECONDS, 2, 48000);
  return buffer.get();     // a plain AudioBuffer: 2 channels, 48000 samples a second
}

// The loudest point, in decibels below full (0). capture.py prints it.
function peakDb(audio) {
  let peak = 0;
  for (let c = 0; c < audio.numberOfChannels; c++)
    for (const v of audio.getChannelData(c)) peak = Math.max(peak, Math.abs(v));
  return peak > 0 ? 20 * Math.log10(peak) : -Infinity;
}

// Tone.js has no "save as WAV", so here is one: 16-bit, the standard sound-file layout.
function toWav(audio) {
  const ch = audio.numberOfChannels, n = audio.length, rate = audio.sampleRate;
  const view = new DataView(new ArrayBuffer(44 + n * ch * 2));
  const word = (at, s) => { for (let i = 0; i < s.length; i++) view.setUint8(at + i, s.charCodeAt(i)); };
  word(0, "RIFF"); view.setUint32(4, 36 + n * ch * 2, true); word(8, "WAVE");
  word(12, "fmt "); view.setUint32(16, 16, true); view.setUint16(20, 1, true); view.setUint16(22, ch, true);
  view.setUint32(24, rate, true); view.setUint32(28, rate * ch * 2, true); view.setUint16(32, ch * 2, true); view.setUint16(34, 16, true);
  word(36, "data"); view.setUint32(40, n * ch * 2, true);
  const data = [];
  for (let c = 0; c < ch; c++) data.push(audio.getChannelData(c));
  let at = 44;
  for (let i = 0; i < n; i++)
    for (let c = 0; c < ch; c++) {
      const v = Math.max(-1, Math.min(1, data[c][i]));
      view.setInt16(at, v < 0 ? v * 32768 : v * 32767, true);
      at += 2;
    }
  return new Uint8Array(view.buffer);
}

// For capture.py: make the sound, and hand back the WAV (as text it can carry) and the peak.
window.soundForCapture = async () => {
  const audio = await makeSound();
  const bytes = toWav(audio);
  let s = "";
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
  return { wav: btoa(s), peak: peakDb(audio) };
};
