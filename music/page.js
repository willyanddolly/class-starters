// ---- THE PICTURE: drawn from the same score as the sound ----
// render(t) draws second t. It only reads t and SCORE, never a clock, so the same t is always the same picture.

const COLORS = { ink: "#1E1B18", paper: "#fff8e7", drum: "#3F7FD0", note: "#2E9E6B", hat: "#9AA3AD", coin: "#C9CED6", drop: "#7FB3E6" };
const ROLL = { left: 160, right: 1760, top: 140, bottom: 520 };   // the strip of notes at the top
const PITCH = ["C5", "D5", "E5", "F5", "G5", "A5", "B5", "C6"];     // low to high

const NS = "http://www.w3.org/2000/svg";
function el(name, attrs, parent) {
  const e = document.createElementNS(NS, name);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  parent.appendChild(e);
  return e;
}
const xAt = (t) => ROLL.left + (ROLL.right - ROLL.left) * t / SECONDS;
const yOf = (note) => ROLL.bottom - 30 - (ROLL.bottom - ROLL.top - 60) * PITCH.indexOf(note) / (PITCH.length - 1);

// How much is still "ringing" from hits at the times in a list: 1 right on a hit, fading to 0 after `fade` seconds.
function ring(t, times, fade) {
  let m = 0;
  for (const h of times) { const u = (t - h) / fade; if (u >= 0 && u < 1) m = Math.max(m, 1 - u); }
  return m;
}
const timesOf = (what, extra) => SCORE.filter(s => s[1] === what && (extra === undefined || s[2] === extra)).map(s => s[0]);

// ---- SETUP: build the drawing once ----
const svg = el("svg", { width: 1920, height: 1080, viewBox: "0 0 1920 1080" }, document.getElementById("stage"));
el("rect", { x: ROLL.left - 20, y: ROLL.top - 20, width: ROLL.right - ROLL.left + 40, height: ROLL.bottom - ROLL.top + 40, rx: 16,
             fill: "#fff", stroke: COLORS.ink, "stroke-width": 5 }, svg);
const noteDots = SCORE.filter(s => s[1] === "note").map(([t, , n]) =>
  ({ t, dot: el("circle", { cx: xAt(t), cy: yOf(n), r: 16, fill: COLORS.note, stroke: COLORS.ink, "stroke-width": 4 }, svg) }));
const hatMarks = timesOf("hat").map(t => ({ t, mark: el("rect", { x: xAt(t) - 4, y: ROLL.bottom - 8, width: 8, height: 16, fill: COLORS.hat }, svg) }));
const kickMarks = timesOf("kick").map(t => el("rect", { x: xAt(t) - 6, y: ROLL.bottom - 14, width: 12, height: 28, fill: COLORS.drum }, svg));
const playhead = el("line", { y1: ROLL.top - 30, y2: ROLL.bottom + 30, stroke: COLORS.ink, "stroke-width": 6, "stroke-linecap": "round" }, svg);
const clock = el("text", { x: ROLL.right, y: ROLL.bottom + 80, "text-anchor": "end", "font-family": "monospace", "font-size": 44, fill: COLORS.ink }, svg);

// the drum: a big circle that squashes on every kick
const floorY = 960;
el("line", { x1: 0, x2: 1920, y1: floorY, y2: floorY, stroke: COLORS.ink, "stroke-width": 6 }, svg);
const drum = el("ellipse", { cx: 520, fill: COLORS.drum, stroke: COLORS.ink, "stroke-width": 8 }, svg);
// the coin: spins and rings on its sound effect
const coinRings = [0, 1, 2].map(i => el("circle", { cx: 1100, cy: 800, fill: "none", stroke: COLORS.ink, "stroke-width": 5 }, svg));
const coin = el("ellipse", { cx: 1100, cy: 800, ry: 70, fill: COLORS.coin, stroke: COLORS.ink, "stroke-width": 8 }, svg);
// the drop: falls and plops on its sound effect
const drop = el("circle", { cx: 1500, r: 40, fill: COLORS.drop, stroke: COLORS.ink, "stroke-width": 7 }, svg);
const splash = el("ellipse", { cx: 1500, cy: floorY, fill: "none", stroke: COLORS.ink, "stroke-width": 5 }, svg);

// ---- RENDER: everything for second t ----
window.render = (t) => {
  if (MISTAKE === "twoclocks") t = t * 1.04;            // the picture's own clock runs 4% fast: by 8 s it's a third of a second ahead
  playhead.setAttribute("x1", xAt(t)); playhead.setAttribute("x2", xAt(t));
  clock.textContent = t.toFixed(2) + " s";

  for (const { t: nt, dot } of noteDots) {             // a note grows when it plays, then settles
    const r = ring(t, [nt], 0.4);
    dot.setAttribute("r", 16 + 18 * r);
    dot.setAttribute("opacity", t >= nt ? 1 : 0.35);
  }
  for (const { t: ht, mark } of hatMarks) mark.setAttribute("opacity", t >= ht ? 1 : 0.35);
  kickMarks.forEach((m, i) => m.setAttribute("opacity", t >= timesOf("kick")[i] ? 1 : 0.35));

  const k = ring(t, timesOf("kick"), 0.2);             // squash: wider and shorter right on the beat
  drum.setAttribute("rx", 170 * (1 + 0.25 * k)); drum.setAttribute("ry", 170 * (1 - 0.25 * k));
  drum.setAttribute("cy", floorY - 170 * (1 - 0.25 * k));

  const c = ring(t, timesOf("sfx", "coin"), 0.6);      // the coin spins and rings out
  coin.setAttribute("rx", 70 * Math.abs(Math.cos(c * Math.PI * 3)) + 4);
  coinRings.forEach((rg, i) => { rg.setAttribute("r", 90 + 40 * i + 60 * (1 - c)); rg.setAttribute("opacity", c * (1 - i * 0.3)); });

  const [pt] = timesOf("sfx", "plop");                 // the drop falls for half a second, lands right on the plop
  const fall = Math.min(1, Math.max(0, (t - (pt - 0.5)) / 0.5));
  drop.setAttribute("cy", 600 + (floorY - 40 - 600) * fall * fall);
  drop.setAttribute("opacity", t > pt - 0.5 && t < pt + 0.05 ? 1 : 0);   // only there while it falls
  const s = ring(t, [pt], 0.5);
  splash.setAttribute("rx", 40 + 120 * (1 - s)); splash.setAttribute("ry", 10 + 20 * (1 - s)); splash.setAttribute("opacity", s);
};
window.render(0);
window.SECONDS = SECONDS;

// ---- Optional live preview. capture.py loads the page with ?capture=1, which skips all of this. ----
const button = document.getElementById("play");
if (location.search.includes("capture=1")) {
  button.remove();
} else {
  let start = performance.now();
  const loop = () => { window.render(((performance.now() - start) / 1000) % SECONDS); requestAnimationFrame(loop); };
  requestAnimationFrame(loop);
  button.addEventListener("click", async () => {      // sound needs a click first: that's the browser's rule
    await Tone.start();
    button.disabled = true; button.textContent = "making the sound…";
    const audio = await makeSound();
    const player = new Tone.Player(new Tone.ToneAudioBuffer(audio)).toDestination();
    player.start();
    start = performance.now();                        // picture and sound start together
    button.textContent = "playing (keep your volume low)";
    player.onstop = () => { button.disabled = false; button.textContent = "Play with sound"; };
  });
}
