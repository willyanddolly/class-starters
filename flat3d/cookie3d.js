// flat3d/cookie3d.js: your own drawing (mine.json, written by cookie.py) as a 3D character, made thick like a cookie.
// cookie.html turns it round; onemore.js can use it as its star: STAR = makeCookie.
// It reads mine.json only, never an SVG (the SVG is read once, by cookie.py, after the SVG checker passes it).
import * as THREE from "./vendor/three/three.module.js";
import { toon, hull } from "./chars.js";

export const THICK = 0.45;
export const ROUND_EDGE = 0.06;
export const DETAIL = 0.02;

// The outline needs smooth normals: a cookie's sharp edges split them, and the outline shows gaps at the corners.
// So the outline gets its own copy, with each corner's normals averaged (Go deeper: outlines).
function smoothCopy(geo) {
  const g = geo.clone(), p = g.attributes.position, n = g.attributes.normal, sum = new Map();
  const keyOf = (i) => `${p.getX(i).toFixed(4)},${p.getY(i).toFixed(4)},${p.getZ(i).toFixed(4)}`;
  for (let i = 0; i < p.count; i++) { const k = keyOf(i), s = sum.get(k) || [0, 0, 0]; s[0] += n.getX(i); s[1] += n.getY(i); s[2] += n.getZ(i); sum.set(k, s); }
  for (let i = 0; i < p.count; i++) { const s = sum.get(keyOf(i)), l = Math.hypot(...s) || 1; n.setXYZ(i, s[0] / l, s[1] / l, s[2] / l); }
  return g;
}
// the face pieces are thin, so they get a thinner outline (a thick one spikes out at their sharp tips)
const thinHull = hull.clone(); thinHull.uniforms.w.value = 0.012;
function piece(geo, color, outline = hull) {
  const g = new THREE.Group(), m = new THREE.Mesh(geo, toon(new THREE.Color(color)));
  m.castShadow = true; m.receiveShadow = true; g.add(m, new THREE.Mesh(smoothCopy(geo), outline));
  return g;
}
const inside = (pt, poly) => { let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
  const [xi, yi] = poly[i], [xj, yj] = poly[j];
  if ((yi > pt[1]) !== (yj > pt[1]) && pt[0] < (xj - xi) * (pt[1] - yi) / (yj - yi) + xi) c = !c; } return c; };

// the numbers cookie.py wrote: fetch mine.json (the page must be served, as capture.py and the live preview do)
export async function loadMine() {
  const r = await fetch("mine.json");
  if (!r.ok) throw new Error("No mine.json yet. Run: python3 cookie.py your-drawing.svg");
  return r.json();
}

// the cookie as a character: root, body, height, and pose() like the kit's three (x, z, lift, turn, sy, lean)
export function makeCookie(data) {
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  // lifted a little, so the round edge and the outline don't sink into the floor
  const cookie = new THREE.Group(); cookie.position.y = ROUND_EDGE + 0.04; body.add(cookie);
  const shapes = data.parts.filter((p) => p.kind === "shape"), base = shapes[0];
  const front = THICK / 2 + ROUND_EDGE;
  let layer = 0;
  for (const part of data.parts) {
    const pts = part.points.map(([x, y]) => new THREE.Vector2(x, y));
    if (part.kind === "shape") {
      const isBase = part === base;
      const geo = new THREE.ExtrudeGeometry(new THREE.Shape(pts), isBase
        ? { depth: THICK, bevelEnabled: true, bevelThickness: ROUND_EDGE, bevelSize: ROUND_EDGE, bevelSegments: 4, curveSegments: 1 }
        : { depth: DETAIL, bevelEnabled: false, curveSegments: 1 });
      geo.translate(0, 0, isBase ? -THICK / 2 : front + 0.004 * ++layer);
      cookie.add(piece(geo, part.color, isBase ? hull : thinHull));
    } else {
      // a line mostly inside the cookie's outline lies on the front (a rib); one that sticks out goes through the middle (a stem)
      const onFront = base && part.points.filter((q) => inside(q, base.points)).length >= 0.8 * part.points.length;
      const z = onFront ? front + 0.004 * ++layer : 0;
      const curve = new THREE.CatmullRomCurve3(part.points.map(([x, y]) => new THREE.Vector3(x, y, z)));
      cookie.add(piece(new THREE.TubeGeometry(curve, part.points.length * 3, Math.max(part.width / 2, 0.022), 8), part.color, onFront ? thinHull : hull));
    }
  }
  let top = 0;
  for (const part of data.parts) for (const [, y] of part.points) top = Math.max(top, y);
  return { root, body, height: top + ROUND_EDGE + 0.04,
    pose(p = {}) { const sy = p.sy ?? 1, sx = Math.pow(sy, -0.5); root.position.set(p.x ?? 0, p.lift ?? 0, p.z ?? 0); root.rotation.y = p.turn ?? 0; body.scale.set(sx, sy, sx); body.rotation.z = p.lean ?? 0; } };
}
