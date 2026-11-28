// flat3d/cookie.js: your own drawing, made thick like a cookie cut from dough, turning so you can see every side.
// It reads mine.json, which cookie.py writes from your SVG (after the SVG checker passes it). It never reads the SVG.
//   python3 cookie.py ../svg/yours.svg
//   ../web/.venv/bin/python capture.py cookie.html --seconds 6 --chromium /usr/bin/chromium     -> out/cookie.mp4
// How thick the cookie is, how round its edge, how thick the face pieces are: the numbers at the top of cookie3d.js.
import * as THREE from "./vendor/three/three.module.js";
import { toon } from "./chars.js";
import { makeCookie, loadMine } from "./cookie3d.js";

const SECONDS = 6;

const W = 1920, H = 1080, clear = new URLSearchParams(location.search).has("clear");
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: clear, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H); renderer.shadowMap.enabled = true;
document.getElementById("stage").appendChild(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);
if (clear) {
  document.documentElement.style.background = document.body.style.background = "transparent";
  renderer.setClearColor(0x000000, 0);
} else {
  scene.background = new THREE.Color(0xF7F2E8);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 30), toon(0xDCD3C0));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
}
const key = new THREE.DirectionalLight(0xffffff, Math.PI * 0.75);
key.position.set(-4, 7, 6); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0005;
Object.assign(key.shadow.camera, { left: -8, right: 8, top: 8, bottom: -5 }); scene.add(key);
scene.add(new THREE.AmbientLight(0xffffff, 1.1));

let cookie = null;
loadMine().then((data) => { cookie = makeCookie(data); scene.add(cookie.root); window.READY = true; }).catch(() => {
  document.getElementById("stage").insertAdjacentHTML("beforeend",
    '<p style="position:absolute;top:40px;left:60px;font:40px sans-serif">No mine.json yet. Run: python3 cookie.py your-drawing.svg</p>');
});

// one full turn in SECONDS: front at 0, side at a quarter, back at half
window.SONG_INFO = { total: SECONDS, songStart: 0 };
window.render = (t) => {
  if (cookie) cookie.root.rotation.y = (t / SECONDS) * Math.PI * 2;
  camera.position.set(0, 1.4, 9); camera.lookAt(0, 1.1, 0);
  renderer.render(scene, camera);
};
if (!new URLSearchParams(location.search).has("capture")) {
  const t0 = performance.now();
  const loop = () => { window.render(((performance.now() - t0) / 1000) % SECONDS); requestAnimationFrame(loop); };
  loop();
}
