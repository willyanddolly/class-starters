import * as THREE from "./vendor/three/three.module.js";   // the copy in vendor/, so nothing is fetched from the internet
import { SKIN } from "./skins.js";   // the characters as data URLs (embed.py adds to skins.js)

// ---- SETTINGS: change one number, run again ----
// The three big ones (lesson 3). Each one changes the picture you can see.
let CAMERA_ORBIT = 50;       // how far the camera swings around the stage, in degrees, by the end of the shot.
                             //   0 = it never moves: flat, like a drawing.  50 = you see the stage has depth.  Try -50 or 90.
let LIGHT_ANGLE = 35;        // where the warm light stands, in degrees, to the side of the camera. It sets where shadows fall.
                             //   0 = shadows hide behind the feet.  35 = shadows to the left; when the bug hops the shadow
                             //   pulls away from its feet.  Try -35 (other side) or 70.
let WOBBLE = 2.5;            // cardboard sway, in degrees. 0 = a stiff statue. 2.5 = a little charm. 10 = a boat in a storm.
// The rest:
let HOPS = [1.4, 3.8];       // seconds when the doodle-bug starts a hop. Try [1, 2.5, 4]. [] = no hops.
let CHARACTERS = [           // who stands on the stage: x (left/right), z (toward/away from you), height, and whether it hops.
  { skin: "doodlebug", x: -1.4, z:  0.4, height: 2.9, hops: true  },   // "skin" names a picture in the SKIN list in skins.js (embed.py adds to it)
  { skin: "ghost",     x:  1.9, z: -1.0, height: 1.9, hops: false },
];
let SHOT = 6;                // seconds in the shot (the live preview loops over this)
let FLAT_HOLD = 1.0;         // seconds the camera stays straight-on at the start, looking 2D
let LOOK_Y = 1.9;            // how high the camera looks (up = the cut-outs sit lower in the picture)
let DIST = 10.5;             // how far back the camera starts
const BORDER = 16;           // paper edge, in texture pixels (0 = no border)
const THICK = 0.045;         // paper thickness, world units
// The class's mistakes, on purpose: set one, look, then set it back to "" (README, "The class's mistakes, on purpose").
//   "side"      the camera swings round to the side (lesson 2): the cut-outs are flat cards after all
//   "noshadow"  no shadows (lesson 3): when the doodle-bug hops, it looks like it's flying
let MISTAKE = "";
// ------------------------------------------------
// You can ignore these two lines: they let switch.html and the settings stills change the numbers above from the page address
// (for example stage.html?CAMERA_ORBIT=0). Plain numbers, or a list or characters written as JSON.
const _q = new URLSearchParams(location.search), _o = (k, d) => (_q.has(k) ? JSON.parse(_q.get(k)) : d);
CAMERA_ORBIT = _o("CAMERA_ORBIT", CAMERA_ORBIT); LIGHT_ANGLE = _o("LIGHT_ANGLE", LIGHT_ANGLE); WOBBLE = _o("WOBBLE", WOBBLE);
HOPS = _o("HOPS", HOPS); CHARACTERS = _o("CHARACTERS", CHARACTERS); SHOT = _o("SHOT", SHOT); FLAT_HOLD = _o("FLAT_HOLD", FLAT_HOLD);
LOOK_Y = _o("LOOK_Y", LOOK_Y); DIST = _o("DIST", DIST); MISTAKE = _o("MISTAKE", MISTAKE);
if (MISTAKE === "side") CAMERA_ORBIT = 85;

const W = 1920, H = 1080;
const capture = new URLSearchParams(location.search).has("capture");
const ease = (x) => x * x * (3 - 2 * x);                     // slow in, slow out
const clamp01 = (x) => Math.min(1, Math.max(0, x));
const rad = (d) => d * Math.PI / 180;

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.shadowMap.enabled = MISTAKE !== "noshadow";
renderer.shadowMap.type = THREE.PCFShadowMap;
document.getElementById("stage").appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x2a2230);
const camera = new THREE.PerspectiveCamera(32, W / H, 0.1, 100);

// floor, back wall, and a curtain made of folds
const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 60),
  new THREE.MeshStandardMaterial({ color: 0xd9b98a, roughness: 0.9 }));
floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
const wall = new THREE.Mesh(new THREE.PlaneGeometry(80, 12),
  new THREE.MeshStandardMaterial({ color: 0x8a4b5a, roughness: 1 }));
wall.position.set(0, 6, -4.5); wall.receiveShadow = true; scene.add(wall);
const folds = new THREE.Mesh(new THREE.PlaneGeometry(40, 8, 160, 1), new THREE.MeshStandardMaterial({ color: 0xa8576a, roughness: 1, side: THREE.DoubleSide }));
{ const p = folds.geometry.attributes.position;           // wavy cloth: z depends on x, no random
  for (let i = 0; i < p.count; i++) p.setZ(i, 0.22 * Math.sin(p.getX(i) * 2.4)); folds.geometry.computeVertexNormals(); }
folds.position.set(0, 4, -4.3); folds.receiveShadow = true; scene.add(folds);

// lights: a warm key light with soft shadows, a cool fill, and a little ambient
const key = new THREE.DirectionalLight(0xffd9a0, 3.2);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -8; key.shadow.camera.right = 8; key.shadow.camera.top = 8; key.shadow.camera.bottom = -4;
key.shadow.camera.near = 1; key.shadow.camera.far = 30;
key.shadow.radius = 4; key.shadow.bias = -0.0004;
scene.add(key);
const keyAngle = rad(LIGHT_ANGLE);
key.position.set(Math.sin(keyAngle) * 9, 8, Math.cos(keyAngle) * 9);
key.target.position.set(0, 1, 0); scene.add(key.target);
const fill = new THREE.DirectionalLight(0x9db8ff, 0.7); fill.position.set(-8, 4, 6); scene.add(fill);
scene.add(new THREE.AmbientLight(0xffffff, 0.45));

// ---- paper cut-outs ----
// loadSkin turns an SVG data URL into a canvas: the picture, plus a white paper edge made by
// stamping a white copy of the picture in a ring around itself.
async function loadSkin(url) {
  const doc = new DOMParser().parseFromString(atob(url.split(",")[1]), "image/svg+xml").documentElement;
  const vb = doc.getAttribute("viewBox").split(/[ ,]+/).map(Number);        // x y w h
  const gr = (doc.dataset ? doc.dataset.ground : doc.getAttribute("data-ground")).split(",").map(Number);
  const img = new Image(); img.src = url; await img.decode();
  const s = 1024 / Math.max(vb[2], vb[3]);                                    // texture pixels per svg unit
  const m = BORDER + 4, cw = Math.ceil(vb[2] * s) + 2 * m, ch = Math.ceil(vb[3] * s) + 2 * m;
  const draw = (c) => c.drawImage(img, m, m, vb[2] * s, vb[3] * s);
  const white = document.createElement("canvas"); white.width = cw; white.height = ch;
  { const c = white.getContext("2d"); draw(c); c.globalCompositeOperation = "source-in"; c.fillStyle = "#fffdf5"; c.fillRect(0, 0, cw, ch); }
  const out = document.createElement("canvas"); out.width = cw; out.height = ch;
  const c = out.getContext("2d");
  for (let r = 1; r <= BORDER; r += 2)                                        // 24 stamps per ring: a smooth edge
    for (let k = 0; k < 24; k++) c.drawImage(white, Math.cos(k / 24 * 6.2832) * r, Math.sin(k / 24 * 6.2832) * r);
  const edge = document.createElement("canvas"); edge.width = cw; edge.height = ch;   // the silhouette alone, for the paper's thickness
  edge.getContext("2d").drawImage(out, 0, 0);
  draw(c);
  return { art: out, edge, cw, ch, groundX: (gr[0] - vb[0]) * s + m, groundY: (gr[1] - vb[1]) * s + m, s };
}
const tex = (cv) => { const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };

const actors = [];
for (const spec of CHARACTERS) {
  const sk = await loadSkin(SKIN[spec.skin]);
  const unit = spec.height / sk.ch, w = sk.cw * unit, h = sk.ch * unit;
  const geo = new THREE.PlaneGeometry(w, h);
  geo.translate(w / 2 - sk.groundX * unit, sk.groundY * unit - h / 2, 0);   // the feet become the origin
  const group = new THREE.Group();
  const front = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex(sk.art), alphaTest: 0.5, side: THREE.FrontSide, roughness: 0.85 }));
  front.castShadow = true; front.receiveShadow = true; group.add(front);
  const paper = new THREE.MeshStandardMaterial({ map: tex(sk.edge), alphaTest: 0.5, color: 0xefe6cf, roughness: 0.95 });
  for (let i = 1; i <= 3; i++) {                              // a few paper-colored copies behind = thickness
    const back = new THREE.Mesh(geo, paper); back.position.z = -THICK * i / 3;
    back.castShadow = true; back.receiveShadow = true; group.add(back);
  }
  const backFace = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex(sk.edge), alphaTest: 0.5, color: 0xd8cdb2, roughness: 1, side: THREE.BackSide }));
  backFace.position.z = -THICK; backFace.castShadow = true; group.add(backFace);
  group.position.set(spec.x, 0.0, spec.z);
  scene.add(group);
  actors.push({ group, spec, phase: actors.length * 1.7 });
}

// hop: crouch (squash), launch (stretch), fly, land (squash), settle. Times are seconds since the hop began.
function hop(u) {
  const CROUCH = 0.3, AIR = 0.7, SETTLE = 0.5, H_UP = 1.1;
  let y = 0, sx = 1, sy = 1;
  if (u < 0) return { y, sx, sy };
  if (u < CROUCH) { const k = ease(u / CROUCH); sy = 1 - 0.22 * k; sx = 1 + 0.16 * k; }
  else if (u < CROUCH + AIR) {
    const k = (u - CROUCH) / AIR; y = H_UP * 4 * k * (1 - k);
    const st = Math.sin(k * Math.PI); sy = 1 + 0.18 * st; sx = 1 - 0.1 * st;
  } else if (u < CROUCH + AIR + SETTLE) {
    const k = (u - CROUCH - AIR) / SETTLE;
    const d = Math.exp(-4 * k) * Math.cos(k * 9);                   // a springy settle
    sy = 1 - 0.24 * d; sx = 1 + 0.16 * d;
  }
  return { y, sx, sy };
}

window.render = (t) => {
  // camera: flat for FLAT_HOLD seconds, then a slow orbit + dolly
  const k = ease(clamp01((t - FLAT_HOLD) / (SHOT - FLAT_HOLD - 0.4)));
  const ang = rad(CAMERA_ORBIT) * k;
  const move = Math.min(1, Math.abs(CAMERA_ORBIT) / 25);     // CAMERA_ORBIT 0 = the camera doesn't move at all (no rise, no dolly)
  const dist = DIST - 2.0 * k * move, eyeY = 1.4 + 1.6 * k * move;
  camera.position.set(Math.sin(ang) * dist, eyeY, Math.cos(ang) * dist);
  camera.lookAt(0.2, LOOK_Y, -0.3);
  camera.updateMatrixWorld();

  for (const a of actors) {
    const g = a.group;
    let h = { y: 0, sx: 1, sy: 1 };
    if (a.spec.hops) for (const start of HOPS) if (t >= start && t < start + 1.6) h = hop(t - start);
    const wob = rad(WOBBLE) * (t > 0.4 ? Math.min(1, (t - 0.4) / 0.6) : 0);       // cardboard sways a little, more while it is in the air
    const air = h.y > 0 ? 1.6 : 1;
    g.position.y = h.y;
    g.scale.set(h.sx, h.sy, 1);
    g.rotation.z = wob * Math.sin(t * 2.3 + a.phase) * air;
    g.rotation.y = wob * 2.5 * Math.sin(t * 1.7 + a.phase * 2) * air;
    if (!a.spec.hops) { g.position.y = 0.12 + 0.1 * Math.sin(t * 2.0); g.rotation.x = wob * 0.5 * Math.sin(t * 1.3); } // ghost bobs
  }
  renderer.render(scene, camera);                   // draw now, so a screenshot right after sees this frame
};

window.render(0);
window.READY = true;                                // capture.py waits for this
if (!capture) {                                     // live preview only; capture mode has no loop
  const t0 = performance.now();
  const loop = () => { window.render(((performance.now() - t0) / 1000) % SHOT); requestAnimationFrame(loop); };
  requestAnimationFrame(loop);
}
