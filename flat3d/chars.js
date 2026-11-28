// flat3d/chars.js: the kit's three characters in 3D, in a cartoon ("toon") look: the pumpkin, the doodle-bug and the ghost.
// From the class "From Flat to 3D" (Willy and Dolly PRD 52). Every shape is built in code from simple pieces:
//   a LATHE spins a side outline into a round thing (the ghost), a squashed SPHERE with ribs (the pumpkin),
//   ellipsoids and TUBES (the doodle-bug). Colours are the 2D drawings' own colours (svg/, act2/), so they match.
// The look: MeshToonMaterial with three hard bands of light, plus an outline (the same shape again, a little bigger,
// drawn inside-out in dark ink). Change a number at the top of a function, reload the page, look.
import * as THREE from "./vendor/three/three.module.js";

export const INK = 0x1E1A17;
const OUTLINE = 0.03;                      // outline width, in world units (it stays the same as things squash)

// three hard bands of light: NearestFilter on BOTH, or the bands blur into a smooth (muddy) look
const bands = new THREE.DataTexture(new Uint8Array([150, 205, 255]), 3, 1, THREE.RedFormat);
bands.minFilter = bands.magFilter = THREE.NearestFilter; bands.generateMipmaps = false; bands.needsUpdate = true;
export const toon = (color) => new THREE.MeshToonMaterial({ color, gradientMap: bands });
export const hull = new THREE.ShaderMaterial({
  side: THREE.BackSide, uniforms: { w: { value: OUTLINE }, c: { value: new THREE.Color(INK) } },
  vertexShader: "uniform float w; void main(){ gl_Position = projectionMatrix * modelViewMatrix * vec4(position + normal * w, 1.0); }",
  fragmentShader: "uniform vec3 c; void main(){ gl_FragColor = vec4(c, 1.0);\n#include <colorspace_fragment>\n}",
});
// a mesh with its outline; shadow on by default
export function outlined(geo, mat, cast = true) {
  const g = new THREE.Group(), m = new THREE.Mesh(geo, mat);
  m.castShadow = cast; m.receiveShadow = true; g.add(m); g.add(new THREE.Mesh(geo, hull));
  return g;
}
const ink = new THREE.MeshBasicMaterial({ color: INK });
const tube = (pts, r, mat, seg = 40) => outlined(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), seg, r, 10), mat);
const V = (x, y, z = 0) => new THREE.Vector3(x, y, z);

// ---------------------------------------------------------------- the pumpkin
export function makePumpkin() {
  const ORANGE = 0xF08A24, RIB = 0xB8561B, GLOW = 0xFFC93C, GREEN = 0x3F8A2E, LEAF = 0x6DB33F;
  const R = 1.0, SQUASH = 0.82, RIBS = 8, RIB_DEPTH = 0.07;   // size, how flat, how many ribs, how deep
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  // a sphere whose radius dips between ribs, squashed a little: the classic pumpkin
  const geo = new THREE.SphereGeometry(R, 96, 48), p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const v = V(p.getX(i), p.getY(i), p.getZ(i)), a = Math.atan2(v.z, v.x);
    const dip = 1 - RIB_DEPTH * Math.pow(Math.abs(Math.sin(a * RIBS / 2)), 0.6);
    v.multiplyScalar(dip); v.y *= SQUASH; p.setXYZ(i, v.x, v.y, v.z);
  }
  geo.computeVertexNormals();
  const ball = outlined(geo, toon(ORANGE)); ball.position.y = R * SQUASH; body.add(ball);
  // two rib lines on the front, as in the drawing: arcs from top to bottom, a little left and right of centre
  for (const s of [-1, 1]) {
    const ang = s * 0.55, pts = [];
    for (let k = 0; k <= 24; k++) { const lat = -1.35 + 2.7 * k / 24, c = Math.cos(lat) * R * 1.004;
      pts.push(V(Math.sin(ang) * c, R * SQUASH + Math.sin(lat) * R * SQUASH, Math.cos(ang) * c)); }
    body.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.02, 6), new THREE.MeshBasicMaterial({ color: RIB })));
  }
  // the face: two triangle eyes and a smile, glowing yellow, laid on the front
  const front = R + 0.002, fy = R * SQUASH;
  // smooth curves (40 steps): with a few big triangles, the round front poked through the flat shapes
  const flat = (shape, x, y, sc = 1) => { const m = new THREE.Mesh(new THREE.ShapeGeometry(shape, 40), new THREE.MeshBasicMaterial({ color: GLOW })); m.position.set(x, fy + y, 0); m.scale.setScalar(sc); return m; };
  const tri = new THREE.Shape([new THREE.Vector2(-0.16, -0.1), new THREE.Vector2(0.16, -0.1), new THREE.Vector2(0, 0.17)]);
  const smile = new THREE.Shape(); smile.moveTo(-0.5, 0.05); smile.quadraticCurveTo(0, -0.42, 0.5, 0.05); smile.quadraticCurveTo(0, -0.18, -0.5, 0.05);
  // the mouth can open: a taller glowing oval (a jack-o'-lantern is lit from inside), shown instead of the smile when it sings
  const oval = new THREE.Shape(); oval.absellipse(0, 0, 0.3, 0.2, 0, Math.PI * 2, false, 0);
  const mouthShut = flat(smile, 0, -0.2), mouthOpen = flat(oval, 0, -0.24); mouthOpen.visible = false;
  const face = new THREE.Group(); face.add(flat(tri, -0.32, 0.22), flat(tri, 0.32, 0.22), mouthShut, mouthOpen); face.position.z = front - 0.05; body.add(face);
  // the faces sit on a flat card just in front of the round front: bend them onto it (z from the sphere)
  face.children.forEach((m) => { const q = m.geometry.attributes.position; for (let i = 0; i < q.count; i++) { const x = q.getX(i) * m.scale.x + m.position.x, y = q.getY(i) + m.position.y - fy; q.setZ(i, Math.sqrt(Math.max(0.01, R * R - x * x - (y / SQUASH) ** 2)) - (front - 0.05) + 0.045); } q.needsUpdate = true; });
  // (0.045 out from the surface: a flat sticker on a curve needs room, or the curve bulges through it)
  // a curved green stem
  body.add(tube([V(0, fy * 2 - 0.05), V(0.02, fy * 2 + 0.18), V(0.1, fy * 2 + 0.3), V(0.22, fy * 2 + 0.28)], 0.07, toon(GREEN)));
  // vine arms with leaf hands
  const arms = [-1, 1].map((s) => { const a = new THREE.Group(); a.position.set(s * R * 0.95, fy * 0.95, 0.15); body.add(a);
    a.add(tube([V(0, 0), V(s * 0.25, -0.12), V(s * 0.45, -0.32)], 0.045, toon(GREEN)));
    const leaf = outlined(new THREE.SphereGeometry(0.13, 20, 12), toon(LEAF)); leaf.scale.set(1.4, 0.7, 0.5); leaf.position.set(s * 0.52, -0.38, 0); a.add(leaf); return a; });
  const api = { root, body, arms, height: fy * 2 + 0.3,
    // pose: x, z, lift, turn, sy (squash/stretch), lean, wave (arms), sing (0..1: the mouth opens)
    pose(p = {}) { const sy = p.sy ?? 1, sx = Math.pow(sy, -0.5); root.position.set(p.x ?? 0, p.lift ?? 0, p.z ?? 0); root.rotation.y = p.turn ?? 0; body.scale.set(sx, sy, sx); body.rotation.z = p.lean ?? 0;
      const o = Math.min(1, Math.max(0, p.sing ?? 0)); mouthShut.visible = o < 0.08; mouthOpen.visible = !mouthShut.visible; mouthOpen.scale.set(0.8 + 0.25 * o, 0.25 + 1.0 * o, 1);
      arms.forEach((a, i) => { a.rotation.z = (p.wave ?? 0) * (i ? -1 : 1) * 0.8; }); } };
  return api;
}

// ---------------------------------------------------------------- the doodle-bug
export function makeDoodlebug() {
  const GREEN = 0x86B83A, LIGHT = 0xC2DC7C, STRIPE = 0x86B83A;
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  const g = toon(GREEN), lg = toon(LIGHT);
  // the round belly (abdomen), light green with two stripes, low and behind
  const belly = outlined(new THREE.SphereGeometry(0.42, 40, 24), lg); belly.scale.set(0.9, 1.15, 0.85); belly.position.set(0.32, 0.62, -0.05); belly.rotation.z = -0.25; body.add(belly);
  for (const y of [0.1, -0.2]) { const s = new THREE.Mesh(new THREE.TorusGeometry(0.38, 0.018, 6, 40), new THREE.MeshBasicMaterial({ color: STRIPE })); s.rotation.x = Math.PI / 2; s.position.y = y; s.scale.set(0.95, 0.7, 1); belly.add(s); }
  // the chest (thorax) and neck
  const chest = outlined(new THREE.SphereGeometry(0.2, 24, 16), g); chest.position.set(-0.02, 1.02, 0.02); body.add(chest);
  // the big oval head, tilted a little, with two eyes (dashes) and a smile
  const head = new THREE.Group(); head.position.set(-0.22, 1.55, 0.05); head.rotation.z = 0.12; body.add(head);
  head.add((() => { const m = outlined(new THREE.SphereGeometry(0.42, 40, 24), g); m.scale.set(0.82, 1.15, 0.8); return m; })());
  const eyes = [-0.13, 0.13].map((x) => { const e = new THREE.Mesh(new THREE.CapsuleGeometry(0.025, 0.09, 4, 8), ink); e.position.set(x, 0.08, 0.33); head.add(e); return e; });
  const smile = new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.02, 6, 20, Math.PI * 0.8), ink); smile.rotation.z = Math.PI * 1.1; smile.position.set(0, -0.12, 0.32); head.add(smile);
  // two curly antennae (a curve that spirals at the tip)
  for (const s of [-1, 1]) {
    const pts = [V(s * 0.08, 0.42, 0.05), V(s * 0.16, 0.7, 0.05), V(s * 0.2, 0.92, 0.04)];
    for (let k = 0; k <= 10; k++) { const a = k / 10 * Math.PI * 1.6; pts.push(V(s * (0.27 - 0.07 * Math.cos(a)), 0.98 + 0.07 * Math.sin(a), 0.04)); }
    head.add(tube(pts, 0.016, toon(INK), 60));
  }
  // arms folded in front, legs to the sides, thin with knee dots (as in the drawing)
  const limb = (pts) => tube(pts, 0.035, g);
  body.add(limb([V(-0.02, 0.98, 0.18), V(-0.1, 0.78, 0.3), V(-0.2, 0.72, 0.3)]), limb([V(0.06, 0.98, 0.16), V(0.05, 0.76, 0.32), V(-0.12, 0.7, 0.32)]));
  const legs = [-1, 1].map((s) => { const l = tube([V(0.25 + s * 0.15, 0.32, 0), V(0.25 + s * 0.42, 0.22, 0.05), V(0.25 + s * 0.52, 0.0, 0.05)], 0.018, toon(INK)); body.add(l); return l; });
  const api = { root, body, head, eyes, height: 2.2,
    pose(p = {}) { const sy = p.sy ?? 1, sx = Math.pow(sy, -0.5); root.position.set(p.x ?? 0, p.lift ?? 0, p.z ?? 0); root.rotation.y = p.turn ?? 0; body.scale.set(sx, sy, sx); body.rotation.z = p.lean ?? 0;
      head.rotation.z = 0.12 + (p.nod ?? 0); eyes.forEach((e) => { e.scale.y = Math.max(0.1, p.blink ?? 1); }); } };
  return api;
}

// ---------------------------------------------------------------- the ghost: a leaning hump with two dots
export function makeGhost() {
  const CREAM = 0xF4EFE6, H = 1.35, R = 0.68;
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  const pts = []; for (let i = 0; i <= 60; i++) { const s = i / 60; pts.push(new THREE.Vector2(Math.max(R * Math.pow(1 - Math.pow(s, 2.4), 0.5) * (1 + 0.08 * (1 - s)), 0.0001), s * H)); }
  const geo = new THREE.LatheGeometry(pts, 64), p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setX(i, p.getX(i) + 0.32 * Math.pow(y / H, 1.6)); }   // lean the top forward: the drawing's shark-fin hump
  geo.computeVertexNormals();
  body.add(outlined(geo, toon(CREAM)));
  const eyes = [-0.17, 0.17].map((x) => { const e = new THREE.Mesh(new THREE.SphereGeometry(0.06, 16, 12), ink); e.scale.z = 0.4; e.position.set(x + 0.16, 0.66 * H, 0.58); body.add(e); return e; });
  const api = { root, body, eyes, height: H,
    pose(p = {}) { const sy = p.sy ?? 1, sx = Math.pow(sy, -0.5); root.position.set(p.x ?? 0, p.lift ?? 0, p.z ?? 0); root.rotation.y = p.turn ?? 0; body.scale.set(sx, sy, sx);
      eyes.forEach((e) => { e.scale.y = Math.max(0.1, p.blink ?? 1); }); } };
  return api;
}
