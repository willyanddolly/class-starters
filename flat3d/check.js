// flat3d/check.js: look at the characters before anything moves: front, 3/4, side, back, and black silhouettes.
// Each whole second t is one view (stills.py --times 0,1,2,...). A check sheet like this catches a character that
// only works from the front (lesson 1 of From Flat to 3D).
import * as THREE from "./vendor/three/three.module.js";
import { makePumpkin, makeDoodlebug, makeGhost, toon, hull } from "./chars.js";
// The class's mistakes, on purpose (From Flat to 3D: Your Character): set one, take a still at 0 to 3 s, then set it back to "".
//   "nolight"  no light and no background (lesson 1): the black screen almost everyone sees first
//   "soft"     ordinary soft light and no outline (lesson 2): dark and muddy, not like a drawing
//   "nofill"   no fill light (lesson 2): shadows like black holes
const MISTAKE = "";
const MISTAKE_VIEW = { nolight: 9, soft: 10, nofill: 11 }[MISTAKE];
const W = 1920, H = 1080;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H); renderer.shadowMap.enabled = true;
document.getElementById("stage").appendChild(renderer.domElement);
const scene = new THREE.Scene(), BG = new THREE.Color(0xF7F2E8); scene.background = BG;
const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 30), toon(0xDCD3C0)); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
const key = new THREE.DirectionalLight(0xffffff, Math.PI * 0.75); key.position.set(-4, 7, 6); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0005;
Object.assign(key.shadow.camera, { left: -8, right: 8, top: 8, bottom: -5 }); scene.add(key);
// a soft fill, so shadows are a darker floor, not black holes
const fill = new THREE.AmbientLight(0xffffff, 1.1); scene.add(fill);
const pumpkin = makePumpkin(), bug = makeDoodlebug(), ghost = makeGhost();
scene.add(pumpkin.root, bug.root, ghost.root);
const black = new THREE.MeshBasicMaterial({ color: 0x000000 }), saved = new Map();
function silhouette(on) {
  scene.background = on ? new THREE.Color(0xffffff) : BG; floor.visible = !on;
  scene.traverse((o) => { if (!o.isMesh || o === floor) return; if (on) { if (!saved.has(o)) saved.set(o, o.material); o.material = black; } else if (saved.has(o)) o.material = saved.get(o); });
}
// Views 9 to 13 show the class's mistakes and fixes on purpose (lessons 1 and 2):
// 9 the black screen (no light, no background), 10 soft light with no outline (dark and muddy),
// 11 no fill light (shadows like black holes), 12 the drawing's colors beside the 3D ones, 13 the outline shape alone.
const VIEWS = [0, 35, 90, 180], LABEL = ["front", "3/4", "side", "back", "silhouette front", "silhouette 3/4", "silhouette side",
  "pumpkin sings: a little", "pumpkin sings: wide", "mistake: no light", "mistake: soft light, no outline",
  "mistake: no fill light", "fix: the drawing's colors beside it", "the outline shape alone"];
window.lyricText = (t) => LABEL[Math.floor(t)] || "";
window.SONG_INFO = { total: LABEL.length, songStart: 0 };

// soft (ordinary) materials for view 10, made once from each toon material's color
const soft = new Map();
function look(k) {
  key.visible = k !== 9; fill.visible = k !== 9 && k !== 11 && k !== 10;
  scene.background = k === 9 ? null : BG;
  scene.traverse((o) => {
    if (!o.isMesh || o === floor) return;
    if (o.material === hull) { o.visible = k !== 10; return; }
    o.visible = k !== 13;
    if (k === 10 && o.material.isMeshToonMaterial) { if (!soft.has(o)) soft.set(o, [o.material, new THREE.MeshStandardMaterial({ color: o.material.color, roughness: 0.9 })]); o.material = soft.get(o)[1]; }
    else if (k !== 10 && soft.has(o)) o.material = soft.get(o)[0];
  });
  if (k === 13) { scene.background = new THREE.Color(0xffffff); floor.visible = false; }
  swatches.style.display = k === 12 ? "flex" : "none";
}
// the swatch strip: the 2D drawings' own colors, as flat squares, to hold up beside the 3D ones
const swatches = document.createElement("div");
swatches.style.cssText = "position:absolute;left:0;right:0;bottom:60px;display:none;justify-content:center;gap:24px;font:28px sans-serif;color:#1E1A17";
for (const [name, hex] of [["doodle-bug", "#86B83A"], ["", "#C2DC7C"], ["pumpkin", "#F08A24"], ["", "#FFC93C"], ["", "#3F8A2E"], ["ghost", "#F4EFE6"]]) {
  swatches.insertAdjacentHTML("beforeend", `<div style="text-align:center"><div style="width:110px;height:110px;background:${hex};border:4px solid #1E1A17;border-radius:10px"></div>${name || "&nbsp;"}</div>`);
}
swatches.insertAdjacentHTML("afterbegin", '<div style="align-self:center;margin-right:20px">the drawing:</div>');
document.getElementById("stage").style.position = "relative";
document.getElementById("stage").appendChild(swatches);
window.READY = true;
window.render = (t) => {
  const k = Math.floor(t); silhouette(k >= 4 && k <= 6); if (k < 4 || k > 6) look(MISTAKE_VIEW !== undefined && k < 4 ? MISTAKE_VIEW : k);
  const turn = k >= 7 ? (k === 9 || k === 10 || k === 11 || k === 13 ? 35 * Math.PI / 180 : 0) : VIEWS[k >= 4 ? k - 4 : k] * Math.PI / 180;
  bug.pose({ x: -2.6, turn }); pumpkin.pose({ x: 0, turn, sing: k === 7 ? 0.4 : k === 8 ? 1 : 0 }); ghost.pose({ x: 2.6, turn });
  // view 13 again after the poses, because a pose turns the pumpkin's mouth back on
  if (k === 13) scene.traverse((o) => { if (o.isMesh && o !== floor && o.material !== hull) o.visible = false; });
  camera.position.set(0, 1.5, 11); camera.lookAt(0, 1.0, 0);
  renderer.render(scene, camera);
};
if (!new URLSearchParams(location.search).has("capture")) window.render(0);
