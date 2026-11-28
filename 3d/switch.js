// ---- PLAN: who, when things happen (seconds) and how big they are ----
const SWITCH_AT = 3.0;           // seconds when the flat page cuts to the 3D stage (try 2, or 4.5)
const SECONDS = 6;               // length of the whole video
const CHARACTER = "doodlebug";   // the doodlebug box in switch.html
const EASE = true;               // true: slow in, slow out. false: even steps, the robot version (lesson 4)
const CROUCH_START = 0.6, LAUNCH = 1.1, LAND = 2.3, SETTLE_END = 3.1;
const HOP_HEIGHT = 150;          // pixels up
const HOP_DIST = 0;              // pixels sideways (try 400)
const ANTENNA_LAG = 0.12;        // seconds the antennae (or tail) trail behind the body (lesson 3). 0 = stiff.
const ANTENNA_SWING = 50;        // how far they swing, in degrees
const BLINKS = [0.3, 3.4];       // when the eyes blink (seconds)
const LOOP_SECONDS = SECONDS;    // only for the live preview
// -----------------------------------------------------------------

const LIFT_SCALE = HOP_HEIGHT;

// The one easing function: starts slow, ends slow. u goes 0..1, the answer goes 0..1.
function ease(u) { return EASE ? u * u * (3 - 2 * u) : u; }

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

// Where the whole body is at second t: up, sideways, squashed.
function pose(t) {
  let lift = 0, sx = 1, sy = 1, x = 0;
  if (t < LAUNCH) {                       // 1. squash down before the hop (then spring back up)
    const down = ease(between(t, CROUCH_START, LAUNCH - 0.15));
    const up = ease(between(t, LAUNCH - 0.15, LAUNCH));
    const s = down * (1 - up);
    sy = 1 - 0.28 * s; sx = 1 + 0.16 * s;
  } else if (t < LAND) {                  // 2. the arc: up and down, a parabola
    const u = between(t, LAUNCH, LAND);
    lift = HOP_HEIGHT * 4 * u * (1 - u);
    x = HOP_DIST * ease(u);
    sy = 1 + 0.10 * Math.sin(Math.PI * u); sx = 1 - 0.05 * Math.sin(Math.PI * u);   // a little stretch in the air
  } else {                                // 3. land, squash, then wobble to rest
    const u = between(t, LAND, SETTLE_END);
    const w = Math.exp(-4 * u) * Math.cos(2 * Math.PI * 1.5 * u);   // a shrinking bounce
    sy = 1 - 0.22 * w; sx = 1 + 0.12 * w;
    x = HOP_DIST;
  }
  return { lift, sx, sy, x };
}

// ---- THE 3D STAGE: stage.html in a frame, with the settings changed through its address ----
// Same doodle-bug, alone and in the middle, about as big as in 2D, camera straight-on at first. These numbers were
// tuned by looking at the cut; LOOK_Y and DIST in stage.html move the camera, "height" sizes the cut-out.
const STAGE = {
  CHARACTERS: [{ skin: "doodlebug", x: 0, z: 0, height: 3.4, hops: true }],
  HOPS: [0.7], FLAT_HOLD: 0.9, SHOT: SECONDS - SWITCH_AT, LOOK_Y: 2.2,
};
const three = document.getElementById("three");
const flat = document.getElementById("flat");
const query = Object.entries(STAGE).map(([k, v]) => k + "=" + encodeURIComponent(JSON.stringify(v))).join("&");
three.src = "stage.html?capture=1&" + query;        // capture=1: the stage has no clock of its own; this page drives it

window.render = (t) => {
  const is3D = t >= SWITCH_AT;
  flat.style.display = is3D ? "none" : "block";
  three.style.display = is3D ? "block" : "none";
  if (is3D) three.contentWindow.render(t - SWITCH_AT);   // the stage's own clock starts at the cut
  else { drawBody(pose(t)); movePartsByName(t, pose); }
};

// Ready when the frame's stage page says so (capture.py waits for window.READY).
three.addEventListener("load", () => {
  const wait = () => (three.contentWindow.READY ? (window.render(0), (window.READY = true)) : setTimeout(wait, 50));
  wait();
});

// Optional live preview. capture.py loads the page with ?capture=1, which skips this loop.
if (!location.search.includes("capture=1")) {
  const start = performance.now();
  const loop = () => { if (window.READY) window.render(((performance.now() - start) / 1000) % LOOP_SECONDS); requestAnimationFrame(loop); };
  requestAnimationFrame(loop);
}
