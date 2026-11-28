// ---- THE SCORE: one list of times. The picture and the sound are both made from it. ----
// Each line is [seconds, what, extra].
//   "kick"            a low drum
//   "hat"             a short tick (noise)
//   "note", "E5"      one note of the jingle (letter + octave: C4 is middle C)
//   "sfx",  "coin"    a sound effect from sfx.js (coin, jump, plop, or your own)
// Change a time here and both the picture and the sound move together. That's the whole idea.

const SECONDS = 8;     // how long the video is
const SEED = 7;        // anything random (the hat's noise, a sound effect) comes out the same for the same seed
// The class's mistakes, on purpose: set one, look and listen (volume low), then set it back to "" (README).
//   "twoclocks"  the picture keeps its own clock, a little fast (lesson 1): picture and sound drift apart
//   "nogaps"     every gap in the tune filled with a note (lesson 2): it runs together, no tune left
//   "noseed"     no saved seed (lesson 3): the coin and the hats sound different every time
const MISTAKE = "";

const SCORE = [
  // a kick on every beat (120 beats a minute = every half second), hats in between
  ...[0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 6.5].map(t => [t, "kick"]),
  ...[0.25, 0.75, 1.25, 1.75, 2.25, 2.75, 3.25, 3.75, 4.25, 4.75, 5.25, 5.75, 6.25].map(t => [t, "hat"]),

  // the jingle: a made-up tune
  [1.0, "note", "C5"], [1.5, "note", "E5"], [2.0, "note", "G5"], [2.5, "note", "E5"],
  [3.0, "note", "C5"], [3.5, "note", "D5"], [4.0, "note", "E5"],
  [5.0, "note", "G5"], [5.5, "note", "A5"], [6.0, "note", "G5"], [6.5, "note", "C6"],
  // the "nogaps" mistake: a note on every half beat the tune left empty
  ...(MISTAKE === "nogaps" ? [[4.5, "note", "F5"], [7.0, "note", "B5"], [7.5, "note", "C6"],
                             [1.25, "note", "D5"], [1.75, "note", "F5"], [2.25, "note", "F5"], [2.75, "note", "D5"],
                             [3.25, "note", "C5"], [3.75, "note", "D5"], [4.25, "note", "E5"], [4.75, "note", "F5"],
                             [5.25, "note", "G5"], [5.75, "note", "A5"], [6.25, "note", "B5"], [6.75, "note", "C6"]] : []),

  // sound effects
  [4.5, "sfx", "coin"],
  [7.0, "sfx", "plop"],
];
