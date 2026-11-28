"""Blender builds the street of words and stands your drawing up in it. make.py runs it for you."""
import bpy, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import settings as S
A = sys.argv[sys.argv.index("--") + 1:]; MODE, W, H = A[0], int(A[1]), int(A[2]); from mathutils import Vector as V
lin = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render; r.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.004, .004, .012, 1)
def link(o): sc.collection.objects.link(o); return o
def mat(c, glow=0.0):
    m = bpy.data.materials.new("m"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .6; b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = glow; return m
def level(m, v): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
def text(body, loc, size, rz, m, flat=False, parent=None):
    cu = bpy.data.curves.new("t", 'FONT'); cu.body = body; cu.size = size; cu.materials.append(m); o = link(bpy.data.objects.new("t", cu)); o.location = loc; o.rotation_euler = (0 if flat else math.radians(90), 0, math.radians(rz)); o.parent = parent; return o
def rows(n, k, wrap): t = (S.WORDS * 400); return "\n".join(t[i * (n + 5):i * (n + 5) + n] for i in range(k))
GM = mat(lin(S.CITY[0]), .75); bpy.ops.mesh.primitive_plane_add(size=90); bpy.context.object.data.materials.append(mat((.004, .004, .01)))
text(rows(110, 50, 0), (-18, 24, .02), .6, 0, GM, flat=True); CITY = []
for i, (x, y, bw, bh) in enumerate(((-8.5, 9, 3, 5), (-4.4, 12, 2.8, 6.6), (0, 14, 3, 4.6), (4.4, 12.5, 2.8, 6.2), (8.5, 9.5, 3, 4.8))):      # dark blocks, words on the front, lit edges
    c = lin(S.CITY[i % len(S.CITY)]); bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, bh / 2)); bpy.context.object.scale = (bw, 2.2, bh); bpy.context.object.data.materials.append(mat((.006, .007, .018)))
    wm, em = mat((.55, .85, 1), .55), mat(c, 5); text(rows(int(bw / .19), int(bh / .34), 0), (x - bw / 2 + .12, y - 1.11, bh - .34), .28, 0, wm); cu = bpy.data.curves.new("e", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .022; X, Y = bw / 2, 1.1
    for a, b in (((-X, -Y, 0), (-X, -Y, bh)), ((X, -Y, 0), (X, -Y, bh)), ((-X, -Y, bh), (X, -Y, bh)), ((-X, -Y, bh), (-X, Y, bh)), ((X, -Y, bh), (X, Y, bh)), ((-X, Y, bh), (X, Y, bh))): sp = cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co, sp.points[1].co = (*a, 1), (*b, 1)
    cu.materials.append(em); link(bpy.data.objects.new("e", cu)).location = (x, y, 0); CITY.append((wm, em))
def city(i, u): u *= S.CITY_LIGHT; level(CITY[i][0], .55 * u); level(CITY[i][1], 5 * u)
def curve(f, s, depth, m, par, y):
    d = json.load(open(os.path.join(HERE, "build", f))); cu = bpy.data.curves.new("c", 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth
    for poly in d["polys"]:
        for ring in poly:
            p = ring[:-1] if ring[0] == ring[-1] else ring
            if len(p) < 3: continue
            sp = cu.splines.new('POLY'); sp.points.add(len(p) - 1); sp.use_cyclic_u = True
            for q, (a, b) in zip(sp.points, p): q.co = ((a - d["w"] / 2) * s, (b - 60) * s, 0, 1)
    cu.materials.append(m); o = link(bpy.data.objects.new("c", cu)); o.rotation_euler = (math.radians(90), 0, 0); o.location = (0, y, 0); o.parent = par; return o
PX = json.load(open(os.path.join(HERE, "build", (S.POSES[0] if MODE == "hop" else S.DRAWING) + "-lines.json"))); SCALE = (2.0 if MODE == "hop" else 3.0) / max(1, PX["h"] - 120)
def drawing(name):
    e = link(bpy.data.objects.new(name, None)); L0, L1, F0, F1 = mat(lin(S.LINE), 2.6), mat(lin(S.COLOR), 2.4), mat((.004, .004, .008)), mat(tuple(.22 * q for q in lin(S.COLOR)), .9)
    return e, curve(f"{name}-lines.json", SCALE, .03, L0, e, -.04), curve(f"{name}-fill.json", SCALE, .012, F0, e, 0), (L0, L1, F0, F1)
def show(D, on, lit):
    e, l, f, m = D; l.hide_render = f.hide_render = not on; l.data.materials[0] = m[1] if lit else m[0]; f.data.materials[0] = m[3] if lit else m[2]
c = bpy.data.cameras.new("c"); c.lens = 27; cam = link(bpy.data.objects.new("c", c)); sc.camera = cam
def look(loc, at): cam.location = loc; cam.rotation_euler = (V(at) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
for loc, col in (((-5, -6, 8), (.6, .8, 1)), ((6, 5, 8), (1, .5, .9))): li = bpy.data.lights.new("l", 'AREA'); li.energy = 160; li.size = 5; li.color = col; o = link(bpy.data.objects.new("l", li)); o.location = loc; o.rotation_euler = (-V(loc)).to_track_quat('-Z', 'Y').to_euler()
sm = lambda a, b, t: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, (t - a) / (b - a)))); lerp = lambda a, b, u: a + (b - a) * u
if MODE == "still":
    lit = A[3] == "1"; D = drawing(S.DRAWING); show(D, True, lit); [city(i, 1 if lit else .18) for i in range(5)]; level(GM, .75 if lit else .25); look((-1.6, -8.4, 1.4), (0, 1.4, 2.0)); r.filepath = os.path.join(HERE, "build", "still.png"); bpy.ops.render.render(write_still=True)
else:
    stand, air, land = [drawing(p) for p in S.POSES]; J, L = S.LIT_AT, S.LIT_AT + 1.2
    for f in range(round(S.SECONDS * S.FPS / 2)):
        t = f * 2 / S.FPS; lit = t >= J; D = stand if t < J else air if t < L else land; [show(q, q is D, lit) for q in (stand, air, land)]
        if t < J: x, z = -2.2, 0; k = sm(J - .4, J - .02, t); sx, sz = 1 + .16 * k, 1 - .3 * k                                                # squash before the jump
        elif t < L: u = (t - J) / (L - J); x, z = lerp(-2.0, 2.0, u), .3 + 2.0 * (1 - (2 * u - 1) ** 2); k = .16 * math.exp(-((t - J) / .16) ** 2); sx, sz = 1 - k, 1 + k      # stretch going up
        else: q = t - L; x, z = 2.2, 0; k = math.exp(-q * 7) * math.cos(q * 26); sx, sz = 1 + .3 * k, 1 - .3 * k                                  # wobble when it lands
        D[0].location = (x, 0, z); D[0].scale = (sx, 1, sz); level(GM, .75 if lit else .15)
        for i in range(5): city(i, 1 if t > J + .12 * abs(i - 2) else .06)                                                                           # the city lights up block by block
        u = t / S.SECONDS; look((lerp(-2.4, 2.4, u), -8.8, 1.2), (0, 1.4, lerp(1.8, 2.4, sm(J - .5, J + .5, t)))); r.filepath = os.path.join(HERE, "build", "frames", f"f{f:04d}.png"); bpy.ops.render.render(write_still=True)
