// ---- SOUND EFFECTS (jsfxr, public domain, in vendor/jsfxr) ----
// A sound effect is a handful of numbers. Each one here starts from one of jsfxr's kinds of sound,
// picked with a seed, and can change any number on top ("change"). Same kind + same seed + same changes
// = the same sound, every time.
//
// Kinds: pickupCoin, laserShoot, explosion, powerUp, hitHurt, jump, blipSelect, synth, tone, click, random
// Numbers you can change (each 0 to 1, some -1 to 1): p_base_freq (pitch), p_env_attack, p_env_sustain,
//   p_env_decay (how long), p_freq_ramp (slide up or down), p_vib_strength (wobble), wave_type (0 square,
//   1 saw, 2 sine, 3 noise), sound_vol (loudness).
// Make your own: copy a line, give it a new name, change the seed or a number, and use the name in score.js.

const PRESETS = {
  coin: { kind: "pickupCoin", seed: 3 },
  jump: { kind: "jump", seed: 5 },
  plop: { kind: "tone", seed: 1, change: { wave_type: 2, p_base_freq: 0.32, p_freq_ramp: -0.35, p_env_sustain: 0.04, p_env_decay: 0.18 } },
};

// A seeded random: replaces Math.random with one that gives the same numbers for the same seed.
function seedRandom(n) {
  if (MISTAKE === "noseed") return;                   // the mistake on purpose: Math.random stays truly random
  let s = n >>> 0;
  Math.random = () => {
    s = (s + 0x6D2B79F5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Turn a preset name into sound samples (numbers between -1 and 1) and their sample rate.
function makeSfx(name) {
  const p = PRESETS[name];
  if (!p) throw new Error(`No sound effect called "${name}" in sfx.js`);
  seedRandom(p.seed);
  const params = jsfxr.sfxr.generate(p.kind, { sample_rate: 44100, sample_size: 16 });
  Object.assign(params, p.change || {});
  seedRandom(p.seed);   // the sound itself uses random numbers too (noise), so seed again before making it
  const fx = new jsfxr.SoundEffect(params);
  return { samples: Float32Array.from(fx.getRawBuffer().normalized), rate: 44100 };
}
