// ---- PLAN: who, and when the beats are (seconds, copied from beats.json) ----
const CHARACTER = "doodlebug";   // "doodlebug", "ghost", or "mine"
const BEATS = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5];
const EASE = true;               // true: slow in, slow out
const HOP_HEIGHT = 150;          // pixels up on each bounce
const BOUNCE_SECONDS = 0.4;      // how long one bounce lasts
const ANTENNA_LAG = 0.08, ANTENNA_SWING = 40;
const BLINKS = [2.2, 6.1];
const LOOP_SECONDS = 8;
// The class's mistake, on purpose (lesson 5): set it, look, then set it back to "".
//   "byear"  hop to a tempo guessed by ear (a bounce every 0.54 s) instead of the list of times: it drifts off the beat
const MISTAKE = "";
// -----------------------------------------------------------------

const LIFT_SCALE = HOP_HEIGHT;

// Clean the drawing before it joins the page: keep only plain SVG shapes and text, and drop scripts, event handlers
// (onclick= and friends) and links that leave the page. A pasted SVG is untrusted until it has been through this.
function cleanClone(part) {
  const SVGNS = "http://www.w3.org/2000/svg";
  const OK = new Set(["svg", "g", "path", "circle", "ellipse", "rect", "line", "polyline", "polygon", "text", "tspan", "defs",
                      "linearGradient", "radialGradient", "stop", "clipPath", "mask", "title", "desc"]);
  // ids the page itself uses: a pasted shape must not borrow one
  const OWN = new Set(["stage", "flat", "floor", "shadow", "bugbox", "three", "mine", "doodlebug", "ghost"]);
  const walk = (node) => {
    for (const el of Array.from(node.children)) {
      if (el.namespaceURI !== SVGNS || !OK.has(el.localName)) { el.remove(); continue; }
      if (OWN.has(el.id)) el.removeAttribute("id");
      for (const a of Array.from(el.attributes)) {
        const name = a.name.toLowerCase(), v = a.value, flat = v.replace(/\s/g, "").toLowerCase();
        const link = name === "href" || name === "xlink:href" || name === "src";
        if (name.startsWith("on") || (link && !v.trim().startsWith("#")) || flat.includes("javascript:")
            || /url\(\s*(?!['"]?\s*#)/i.test(v) || /@import|expression|\\|image-set\(/i.test(v)
            || (name === "style" && /https?:|\/\//i.test(v))) el.removeAttribute(a.name);
      }
      walk(el);
    }
  };
  walk(part);
  return part;
}

// ---- SETUP: put the chosen character in the middle of the stage, feet on the floor ----
const FLOOR_Y = 940;        // where the floor is (pixels from the top of the stage)
const BUG_HEIGHT = 600;     // how tall the drawing is on screen
const bugbox = document.getElementById("bugbox");
const shadow = document.getElementById("shadow");
document.getElementById("floor").style.top = FLOOR_Y + "px";
shadow.style.left = "960px"; shadow.style.top = (FLOOR_Y - 18) + "px";
bugbox.appendChild(cleanClone(document.getElementById(CHARACTER).content.cloneNode(true)));
const svg = bugbox.querySelector("svg");
(function setup() {
  const vb = svg.viewBox.baseVal;
  const k = Math.min(BUG_HEIGHT / vb.height, 900 / vb.width);              // scale to fit
  const [gx, gy] = (svg.dataset.ground || `${vb.x + vb.width / 2},${vb.y + vb.height}`).split(",").map(Number);
  svg.setAttribute("width", vb.width * k); svg.setAttribute("height", vb.height * k);
  const ox = (gx - vb.x) * k, oy = (gy - vb.y) * k;                          // the ground point, in screen pixels
  Object.assign(bugbox.style, { left: (960 - ox) + "px", top: (FLOOR_Y - oy) + "px", transformOrigin: `${ox}px ${oy}px` });
})();

// ---- MOVE A PART BY NAME ----
// Every moving part of the character is a <g id="name" data-pivot="x,y">. This turns, slides or squashes one,
// around its pivot. A part the character doesn't have is skipped (the ghost has no antennae).
function movePart(name, { rot = 0, dx = 0, dy = 0, sx = 1, sy = 1 } = {}) {
  const el = svg.querySelector("#" + name);
  if (!el) return;
  if (!el.dataset.pivot) { const b = el.getBBox(); el.dataset.pivot = `${b.x + b.width / 2},${b.y + b.height / 2}`; }
  const [px, py] = el.dataset.pivot.split(",");
  el.setAttribute("transform", `translate(${dx} ${dy}) translate(${px} ${py}) rotate(${rot}) scale(${sx} ${sy}) translate(${-px} ${-py})`);
}

// Where is u between a and b? 0 before a, 1 after b, a straight ramp between.
function between(t, a, b) { return Math.min(1, Math.max(0, (t - a) / (b - a))); }

// A blink is a quick dip: 0 (open) -> 1 (shut) -> 0 over 0.16 seconds starting at each time in BLINKS.
function blinkAmount(t) {
  let m = 0;
  for (const b of BLINKS) { const u = (t - b) / 0.16; if (u > 0 && u < 1) m = Math.max(m, Math.sin(Math.PI * u)); }
  return m;
}

// The parts that follow the body a moment late (lesson 3): the same motion, ANTENNA_LAG seconds behind.
function movePartsByName(t, pose) {
  const late = pose(t - ANTENNA_LAG);
  const swing = ANTENNA_SWING * (late.lift - pose(t).lift) / LIFT_SCALE;   // body rising: they trail; falling: they flop
  for (const name of ["antenna-left", "antenna-right", "tail"]) movePart(name, { rot: swing });
  const shut = 1 - 0.9 * blinkAmount(t);
  movePart("eye-left", { sy: shut });
  movePart("eye-right", { sy: shut });
}

function drawBody(p) {
  bugbox.style.transform = `translate(${p.x}px, ${-p.lift}px) scale(${p.sx}, ${p.sy})`;
  const k = 1 - 0.5 * Math.min(1, p.lift / LIFT_SCALE);                      // the shadow shrinks as the bug rises
  shadow.style.transform = `scaleX(${k})`; shadow.style.opacity = 0.25 * k;
  shadow.style.marginLeft = (-180 + p.x) + "px";
}

// How long ago was the latest beat at or before t? (null before the first one.)
function ageOfLastBeat(t) {
  let last = null;
  const beats = MISTAKE === "byear" ? BEATS.map((_, i) => i * 0.54) : BEATS;
  for (const b of beats) if (b <= t + 1e-9) last = b;
  return last === null ? null : t - last;
}

// The body at second t: it lands on every beat (squash), then springs up and comes down by BOUNCE_SECONDS.
function pose(t) {
  const age = ageOfLastBeat(t);
  if (age === null) return { lift: 0, sx: 1, sy: 1, x: 0 };
  const u = Math.min(1, age / BOUNCE_SECONDS);
  const e = EASE ? 1 - (1 - u) * (1 - u) : u;                       // quick out of the squash
  const lift = HOP_HEIGHT * 4 * u * (1 - u);                         // the arc
  const hit = Math.exp(-age * 14);                                   // the squash on landing, fading fast
  return { lift, sx: 1 + 0.18 * hit, sy: 1 - 0.30 * hit + 0.06 * Math.sin(Math.PI * e), x: 0 };
}

window.render = (t) => {
  drawBody(pose(t));
  movePartsByName(t, pose);
};

window.render(0);

// Optional live preview. capture.py loads the page with ?capture=1, which skips this loop.
if (!location.search.includes("capture=1")) {
  const start = performance.now();
  const loop = () => { window.render(((performance.now() - start) / 1000) % LOOP_SECONDS); requestAnimationFrame(loop); };
  requestAnimationFrame(loop);
}
