// flat3d/onemore.js: your own version of "One More on the Wall", made with this kit (the class's last lesson).
// Everything you built in the class, on ONE clock (the song's timing list in song.js):
//   a flat page lies on a little stage; on "THEN LET'S START COUNTING!" it pops up like a pop-up book,
//   the pumpkin steps off it and puffs up round, and the page folds away (no leftover prop);
//   a tally mark goes up on the wall on every count, timed to the singing; friends hop in for the chorus.
// Record it with the song (2 minutes 43 seconds of video takes a while; take one still first):
//   ../web/.venv/bin/python capture.py onemore.html --still 16 --chromium /usr/bin/chromium                          -> out/onemore-16s.png
//   ../web/.venv/bin/python capture.py onemore.html --seconds 162.8 --audio the-song.mp3 --chromium /usr/bin/chromium  -> out/onemore.mp4
// Make it yours: swap STAR for another character (makeDoodlebug, makeGhost, or makeCookie for your own drawing), change the colors, the
// camera stops in SHOTS, or the counts in COUNTS. Using your own song? Put its times in song.js.
import * as THREE from "./vendor/three/three.module.js";
import { makePumpkin, makeDoodlebug, makeGhost, toon, outlined, INK } from "./chars.js";
import { SONG_SECONDS, BPM, BEAT0, WORDS } from "./song.js";
import { makeCookie, loadMine } from "./cookie3d.js";

// who stars: they sing every word in WORDS (the pumpkin's mouth opens; the others have no open mouth).
// Your own drawing from part one: run cookie.py on it, then set STAR = makeCookie.
const STAR = makePumpkin;
// when a tally mark goes up: the start of the sung word that counts it (from song.js), not the beat
const COUNTS = [
  // "One little tally mark", "Two", "Three", "Four", "...and a slash makes five", "Six"
  22.56, 35.14, 39.34, 43.54, 44.48, 51.70,
  // "Seven! Eight! Nine! Ten!"
  72.80, 73.74, 75.44, 76.24,
  // the last chorus: "one more, then one more, one more"
  135.80, 136.74, 137.72,
  // "ONE MORE!" and "ONE MORE!"
  147.06, 155.34,
];
// the pop: the page stands up on this word ("THEN"), the star steps off on "counting!"
const POP = 14.22, STEP = 15.60;
// the choruses, when everyone bounces on the beat
const CHORUSES = [[55.04, 72.8], [122.42, 141.4]];
// the stage's top: everyone stands HERE, not at 0 (lesson 3: nothing floats, nothing sinks)
const STAGE_TOP = 0.3;
// the back wall is at z = WALL; the camera must stay in front of it
const WALL = -3;
// the class's mistakes, on purpose, to see what each one looks like. "" for none, or one of:
//   "wall"      the paper sits exactly in the wall's plane, so the two flicker (the fix: a hair in front)
//   "sunk"      the doodle-bug forgets STAGE_TOP, so its feet sink into the boards
//   "hidden"    a crate in front of the star hides its singing mouth
//   "behind"    one camera stop is behind the wall (checkShots warns in the terminal)
//   "leftover"  the pop-up page never leaves the stage
const MISTAKE = "";

const W = 1920, H = 1080;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H); renderer.shadowMap.enabled = true;
document.getElementById("stage").appendChild(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0xF7F2E8);
const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);

// ------------------------------------------------------------ the set (lesson 3)
const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 40), toon(0xDCD3C0));
floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
const wall = new THREE.Mesh(new THREE.PlaneGeometry(60, 24), toon(0xF3E6C8));
wall.position.set(0, 12, WALL); wall.receiveShadow = true; scene.add(wall);
// a low wooden stage. Its back stops 0.1 short of the wall: two surfaces in the same place flicker
const stage = outlined(new THREE.BoxGeometry(10, STAGE_TOP, 5), toon(0xC99A62));
stage.position.set(0, STAGE_TOP / 2, WALL + 0.1 + 2.5); scene.add(stage);
// a sheet of paper pinned to the wall for the tally marks: 0.03 in front of the wall, the marks 0.03 in front of it
const SHEET_Z = MISTAKE === "wall" ? WALL - 0.01 : WALL + 0.03, MARK_Z = WALL + 0.06;
// high enough that the doodle-bug's antennae stay below it in the wide shots
const SHEET_Y = 4.1;
const sheet = outlined(new THREE.BoxGeometry(6.0, 1.5, 0.02), toon(0xFBF7EE));
sheet.position.set(-0.1, SHEET_Y, SHEET_Z); scene.add(sheet);
for (const x of [-2.9, 2.7]) { const pin = outlined(new THREE.SphereGeometry(0.07, 16, 10), toon(0xD9472B)); pin.position.set(x, SHEET_Y + 0.6, MARK_Z); scene.add(pin); }

// lights: one sun that casts the shadows, and a soft fill so shadows keep their colour (lesson 2)
const key = new THREE.DirectionalLight(0xffffff, Math.PI * 0.75);
key.position.set(-4, 8, 7); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0005;
Object.assign(key.shadow.camera, { left: -9, right: 9, top: 9, bottom: -6 }); scene.add(key);
scene.add(new THREE.AmbientLight(0xffffff, 1.1));

// ------------------------------------------------------------ the tally marks
// five to a group: four bars, then a slash across them. Each one is drawn in, like a pencil stroke, from its count
const GROUPS = [-2.0, -0.1, 1.8], BAR = 0.85, inkMat = new THREE.MeshBasicMaterial({ color: INK });
const marks = COUNTS.map((t, i) => {
  const gx = GROUPS[Math.floor(i / 5)], k = i % 5, m = new THREE.Group();
  if (k < 4) {
    // a bar grows down from its top
    const bar = new THREE.Mesh(new THREE.BoxGeometry(0.07, BAR, 0.03).translate(0, -BAR / 2, 0), inkMat);
    m.add(bar); m.position.set(gx - 0.39 + 0.26 * k, SHEET_Y + BAR / 2, MARK_Z);
    // a little hand-drawn tilt, the same every time (no random numbers in a video)
    m.rotation.z = 0.06 * Math.sin(i * 2.3);
  } else {
    // the slash grows from its low left end, across the four bars
    const len = 1.45, slash = new THREE.Mesh(new THREE.BoxGeometry(len, 0.07, 0.03).translate(len / 2, 0, 0), inkMat);
    m.add(slash); m.position.set(gx - 0.66, SHEET_Y - 0.37, MARK_Z + 0.005); m.rotation.z = 0.53;
  }
  m.userData = { t, slash: k === 4 }; m.visible = false; scene.add(m);
  return m;
});

// ------------------------------------------------------------ the cast
const star = STAR === makeCookie ? makeCookie(await loadMine()) : STAR(), bug = makeDoodlebug(), ghost = makeGhost();
const HOME = { star: [-1.6, 1.0], bug: [0.5, 0.6], ghost: [2.4, 0.6] };
// the pop-up page and the star each hang on a hinge at the page's bottom edge
const starHinge = new THREE.Group(), pageHinge = new THREE.Group();
starHinge.position.set(HOME.star[0], STAGE_TOP, 0); pageHinge.position.copy(starHinge.position);
starHinge.add(star.root); scene.add(starHinge, pageHinge, bug.root, ghost.root);
const page = outlined(new THREE.BoxGeometry(2.7, 2.6, 0.02).translate(0, 1.3, -0.1), toon(0xFBF7EE));
pageHinge.add(page);
if (MISTAKE === "hidden") {
  // a crate set where it looks nice, not where the star needs to be seen
  const crate = outlined(new THREE.BoxGeometry(1.6, 1.2, 0.8), toon(0xA9773F));
  crate.position.set(HOME.star[0], STAGE_TOP + 0.6, 2.4); scene.add(crate);
}

// ------------------------------------------------------------ the camera's stops: [time, where it is, what it looks at]
// It glides from one stop to the next. Plan its path against the set: checkShots() below warns if a stop is
// behind the wall or under the stage (our camera once dived through a roof).
const SHOTS = [
  [0, [-1.6, 6.6, 6.2], [-1.6, 0, 0.2]],
  [8.6, [-1.6, 6.6, 6.2], [-1.6, 0, 0.2]],
  [14.0, [-1.6, 4.6, 5.6], [-1.6, 0.3, 0.2]],
  [15.4, [-1.3, 2.1, 7.8], [-1.6, 1.2, 0.5]],
  [18.0, [-1.3, 2.0, 7.6], [-1.6, 1.3, 0.8]],
  [21.5, [0, 2.4, 11], [0, 2.0, -1]],
  [38, [0.6, 2.5, 10.6], [0, 2.1, -1]],
  [54.5, [0, 2.4, 11.2], [0, 2.0, -1]],
  [56.5, [0, 2.3, 11.8], [0.3, 1.8, -1]],
  [71.4, [0, 2.3, 11.8], [0.3, 1.8, -1]],
  [72.6, [-0.1, SHEET_Y, 4.6], [-0.1, SHEET_Y, WALL]],
  [77.2, [-0.1, SHEET_Y, 4.6], [-0.1, SHEET_Y, WALL]],
  [79.0, [0, 2.3, 10.8], [0.3, 1.8, -1]],
  [88.5, [-3.8, 2.6, 9.8], [0, 1.9, -1]],
  [104.8, [3.8, 2.6, 9.8], [0, 1.9, -1]],
  // "Now look at the first one, crooked and small" ... "and look at tonight's"
  [106.4, [-2.0, SHEET_Y, 4.2], [-2.0, SHEET_Y, WALL]],
  [109.2, [-2.0, SHEET_Y, 4.2], [-2.0, SHEET_Y, WALL]],
  [110.6, [-0.1, SHEET_Y, 4.2], [-0.1, SHEET_Y, WALL]],
  [113.0, [-0.1, SHEET_Y, 4.2], [-0.1, SHEET_Y, WALL]],
  [115.5, [0, 2.4, 11], [0, 2.0, -1]],
  [122.0, [0, 2.3, 11.8], [0.3, 1.8, -1]],
  [140.6, [0, 2.3, 11.8], [0.3, 1.8, -1]],
  // "Hey... how many was that?"
  [142.4, [-1.0, 2.3, 7.8], [-1.4, 1.5, 0.8]],
  [145.0, [-1.0, 2.3, 7.8], [-1.4, 1.5, 0.8]],
  [146.6, [0, 2.4, 11.6], [0.3, 2.0, -1]],
  [SONG_SECONDS, [0, 2.3, 10.2], [0.3, 2.0, -1]],
];
if (MISTAKE === "behind") SHOTS[6] = [38, [0.6, 2.5, -4], [0, 2.1, 6]];
function checkShots() {
  for (const [t, [x, y, z]] of SHOTS) {
    if (z < WALL + 0.5) console.warn(`camera stop at ${t} s is behind (or in) the wall`);
    if (y < STAGE_TOP + 0.2) console.warn(`camera stop at ${t} s is under the stage`);
  }
}
checkShots();

// ------------------------------------------------------------ helpers: everything below depends only on t
const clamp = (x) => Math.min(1, Math.max(0, x));
const ease = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
// a little overshoot, like a balloon filling or a page snapping up: past 1, then back
const puff = (x) => { x = clamp(x); return x < 0.7 ? ease(x / 0.7) * 1.1 : 1.1 - 0.1 * ease((x - 0.7) / 0.3); };
const lerp3 = (a, b, u) => a.map((v, i) => v + (b[i] - v) * u);
function shot(t) {
  let i = 0;
  while (i < SHOTS.length - 2 && t >= SHOTS[i + 1][0]) i++;
  const [t0, p0, l0] = SHOTS[i], [t1, p1, l1] = SHOTS[i + 1], u = ease((t - t0) / (t1 - t0));
  return [lerp3(p0, p1, u), lerp3(l0, l1, u)];
}
// how open the star's mouth is: up and down once over each sung word
function sing(t) {
  for (const [s, e] of WORDS) if (t >= s && t < e) return Math.pow(Math.sin(Math.PI * (t - s) / (e - s)), 0.6);
  return 0;
}
const BEAT = 60 / BPM;
const inChorus = (t) => CHORUSES.some(([a, b]) => t >= a && t < b);
// a bounce on every beat in the choruses: up between beats, a little squash as it lands
function bounce(t, height = 0.14) {
  if (!inChorus(t)) return { lift: 0, sy: 1 };
  const ph = (((t - BEAT0) / BEAT) % 1 + 1) % 1, s = Math.sin(Math.PI * ph);
  return { lift: height * s, sy: 1 - 0.07 * Math.pow(1 - s, 4) };
}
// the two big hops on "ONE MORE!": everyone together
function bigHop(t) {
  for (const h0 of [COUNTS[13], COUNTS[14]]) {
    const u = (t - h0) / 0.8;
    if (u > -0.15 && u < 0) return { lift: 0, sy: 1 - 0.18 * Math.sin((u + 0.15) / 0.15 * Math.PI / 2) };
    if (u >= 0 && u <= 1) return { lift: 0.8 * Math.sin(u * Math.PI), sy: 1 + 0.1 * Math.sin(u * Math.PI) };
  }
  return null;
}
// hop in from offstage, one hop per beat, landing at home
function hopIn(t, t0, t1, fromX, toX) {
  const u = clamp((t - t0) / (t1 - t0)), ph = (((t - BEAT0) / BEAT) % 1 + 1) % 1;
  return { x: fromX + (toX - fromX) * ease(u), lift: u > 0 && u < 1 ? 0.35 * Math.sin(Math.PI * ph) : 0 };
}

window.SONG_INFO = { total: SONG_SECONDS, songStart: 0 };
window.READY = true;
window.render = (t) => {
  // --- the pop-up page and the star on it
  // lying flat until POP, then up with a snap; the page folds down again after the star steps off, and slides away
  const up = puff((t - POP) / 0.6), pageUp = MISTAKE === "leftover" ? up : up * (1 - ease((t - 18.0) / 0.8));
  starHinge.rotation.x = -Math.PI / 2 * (1 - up);
  starHinge.position.y = STAGE_TOP + 0.12 * (1 - clamp(up));
  pageHinge.rotation.x = -Math.PI / 2 * (1 - pageUp);
  pageHinge.position.y = STAGE_TOP + 0.12 * (1 - clamp(pageUp));
  pageHinge.position.x = HOME.star[0] - (MISTAKE === "leftover" ? 0 : 9 * ease((t - 19.0) / 1.5));
  pageHinge.visible = MISTAKE === "leftover" || t < 20.6;
  // paper-thin until it steps off the page, then it puffs up round
  star.root.scale.z = 0.03 + 0.97 * puff((t - STEP - 0.4) / 0.8);
  const step = ease((t - STEP) / 0.5), b = bigHop(t) ?? bounce(t);
  const hopOff = t > STEP && t < STEP + 0.5 ? 0.3 * Math.sin(Math.PI * (t - STEP) / 0.5) : 0;
  // "how many was that?": the star looks back at the wall; "Doesn't matter": a shrug
  const lookBack = ease((t - 141.4) / 0.5) * (1 - ease((t - 144.6) / 0.5));
  const shrug = 0.12 * Math.sin(Math.PI * clamp((t - 145.4) / 0.9));
  star.pose({ x: 0, z: HOME.star[1] * step, lift: hopOff + b.lift, sy: b.sy, turn: 0.15 * step - 2.2 * lookBack, lean: shrug, sing: sing(t), wave: inChorus(t) ? 0.4 : 0 });

  // --- the doodle-bug hops in for the first chorus; nods along on "who's counting?"
  const bh = hopIn(t, 55.04, 57.0, 7, HOME.bug[0]), bb = bigHop(t) ?? bounce(t, 0.12);
  const nod = [[57.26, 58.0], [60.2, 62.4], [123.98, 124.84], [126.7, 128.16]].some(([a, e]) => t >= a && t < e) ? 0.12 * Math.sin(t * 12) : 0;
  // "...Are we there yet?": it turns to the star
  const ask = ease((t - 76.7) / 0.4) * (1 - ease((t - 80.6) / 0.5));
  bug.pose({ x: bh.x, z: HOME.bug[1], lift: bh.lift + bb.lift, sy: bb.sy, turn: -0.15 - 0.6 * ask, nod, lean: 0.1 * ask });
  bug.root.position.y += MISTAKE === "sunk" ? 0 : STAGE_TOP;

  // --- the ghost glides in on the second "Ten thousand hours!" and sways
  const gx = 7 + (HOME.ghost[0] - 7) * ease((t - 58.42) / 1.8), gb = bigHop(t) ?? bounce(t, 0.1);
  ghost.pose({ x: gx, z: HOME.ghost[1], lift: gb.lift + 0.06 * Math.sin(t * 2.2), sy: gb.sy, turn: -0.3 + 0.15 * Math.sin(t * 1.3), blink: (t % 4.3) < 0.12 ? 0.1 : 1 });
  ghost.root.position.y += STAGE_TOP;

  // --- the tally marks: each one drawn in over a moment from its count
  for (const m of marks) {
    const u = (t - m.userData.t) / (m.userData.slash ? 0.3 : 0.22);
    m.visible = u > 0;
    const s = Math.max(0.001, ease(u));
    if (m.userData.slash) m.children[0].scale.x = s; else m.children[0].scale.y = s;
  }

  const [p, l] = shot(t);
  camera.position.set(...p); camera.lookAt(...l);
  renderer.render(scene, camera);
};
if (!new URLSearchParams(location.search).has("capture")) {
  const t0 = performance.now();
  const loop = () => { window.render(((performance.now() - t0) / 1000) % SONG_SECONDS); requestAnimationFrame(loop); };
  loop();
}
