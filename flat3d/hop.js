// flat3d/hop.js: the whole thing, once. A flat drawing (paper-thin) turns to show its thin side, puffs up round,
// turns back to you, and hops on a little stage. Six seconds. Capture it:
//   ../web/.venv/bin/python capture.py hop.html --seconds 6 --chromium /usr/bin/chromium          -> out/hop.mp4
//   add --clear for a see-through background, to lay over your own video                         -> out/hop.webm
// Settings are here at the top. Swap makeDoodlebug for makePumpkin or makeGhost to hop someone else.
import * as THREE from "./vendor/three/three.module.js";
import { makePumpkin, makeDoodlebug, makeGhost, toon } from "./chars.js";

const WHO = makeDoodlebug;
const SECONDS = 6;
const THIN = 0.03;
const HOP_HEIGHT = 0.7;

const W = 1920, H = 1080, clear = new URLSearchParams(location.search).has("clear");
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: clear, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H); renderer.shadowMap.enabled = true;
document.getElementById("stage").appendChild(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);

// the stage: a floor and a back wall. With ?clear=1 both go, and only the shadow stays (a see-through floor that catches it)
if (clear) {
  document.documentElement.style.background = document.body.style.background = "transparent";
  renderer.setClearColor(0x000000, 0);
  const catcher = new THREE.Mesh(new THREE.PlaneGeometry(40, 30), new THREE.ShadowMaterial({ opacity: 0.25 }));
  catcher.rotation.x = -Math.PI / 2; catcher.receiveShadow = true; scene.add(catcher);
} else {
  scene.background = new THREE.Color(0xF7F2E8);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 30), toon(0xDCD3C0));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(40, 20), toon(0xF3E6C8));
  wall.position.set(0, 10, -3); wall.receiveShadow = true; scene.add(wall);
}
const key = new THREE.DirectionalLight(0xffffff, Math.PI * 0.75);
key.position.set(-4, 7, 6); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0005;
Object.assign(key.shadow.camera, { left: -8, right: 8, top: 8, bottom: -5 }); scene.add(key);
// a soft fill light, so the shadow side keeps some colour (lesson 2)
scene.add(new THREE.AmbientLight(0xffffff, 1.1));

const who = WHO();
scene.add(who.root);
const clamp = (x) => Math.min(1, Math.max(0, x));
const ease = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
// a little overshoot, like a balloon filling: past 1, then back
const puff = (x) => { x = clamp(x); return x < 0.7 ? ease(x / 0.7) * 1.12 : 1.12 - 0.12 * ease((x - 0.7) / 0.3); };

window.SONG_INFO = { total: SECONDS, songStart: 0 };
window.READY = true;
window.render = (t) => {
  // 0-1 s flat, facing you; 1-2.2 s turn to the side (paper-thin); 2.2-3 s puff up; 3-3.6 s turn back; then two hops
  const turn = (Math.PI / 2) * ease((t - 1) / 1.2) - (Math.PI / 2 - 0.45) * ease((t - 3) / 0.6);
  const depth = THIN + (1 - THIN) * puff((t - 2.2) / 0.8);
  let lift = 0, sy = 1;
  for (const h0 of [3.8, 4.8]) {
    const u = (t - h0) / 0.7;
    if (u > -0.15 && u < 0) sy = 1 - 0.2 * Math.sin((u + 0.15) / 0.15 * Math.PI / 2);
    else if (u >= 0 && u <= 1) { lift = HOP_HEIGHT * Math.sin(u * Math.PI); sy = 1 + 0.12 * Math.sin(u * Math.PI); }
    else if (u > 1 && u < 1.2) sy = 1 - 0.15 * Math.sin((u - 1) / 0.2 * Math.PI);
  }
  who.pose({ x: 0, turn, lift, sy });
  who.root.scale.z = depth;
  camera.position.set(0, 1.4, 9); camera.lookAt(0, 1.1, 0);
  renderer.render(scene, camera);
};
if (!new URLSearchParams(location.search).has("capture")) {
  const t0 = performance.now();
  const loop = () => { window.render(((performance.now() - t0) / 1000) % SECONDS); requestAnimationFrame(loop); };
  loop();
}
