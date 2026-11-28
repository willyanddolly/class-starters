"""scene.py: builds the starter scene in Blender and renders ONE pass of it as PNG frames.

  table + mug + paper + a resting hand, a camera that drifts in slowly, and a few "passes":
    lines : Blender's Line Art draws only the outlines (graphite on white)
    shade : a plain white version with shadows, which the post turns into hatching
  noshadow, color, thing : class 2's extras (see mix.py): the same light without shadows, flat colors,
            and one thing in white with everything else black (a mask)

You normally don't run this yourself (render.py does), but you can:
  blender -b -P scene.py -- --pass lines --frames 1 1 --out build/try --res 960x540

Options after the two dashes:
  --pass lines|shade|noshadow|color|thing   which pass (the last three are for class 2)
  --thing NAME         for the thing pass: the one that comes out white on black
  --frames A B         first and last frame number (1 = the first frame of the clip)
  --step N             render every Nth frame only (2 = "on twos")
  --out DIR            where f0001.png, f0002.png ... go
  --res WxH            picture size (default: RES from settings.py)
"""
import math, os, sys
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import settings as S


def get_args():
    """Read the words after '--' into a dict: {'pass': ['lines'], 'frames': ['1', '240'], ...}"""
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    d, key = {}, None
    for x in a:
        if x.startswith("--"):
            key = x[2:]; d[key] = []
        elif key:
            d[key].append(x)
    return d


# ---- little shape helpers -------------------------------------------------------------
def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o

def box(name, size, loc, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if parent: o.parent = parent
    return o

def tube(name, r_start, r_end, length, loc, parent=None, along_x=False, verts=24):
    """A cylinder or cone. If along_x it lies pointing along x (r_start at the -x end)."""
    rot = (0, math.radians(90), 0) if along_x else (0, 0, 0)
    bpy.ops.mesh.primitive_cone_add(radius1=r_start, radius2=r_end, depth=length, location=loc, vertices=verts, rotation=rot)
    o = bpy.context.object; o.name = name
    if parent: o.parent = parent
    return smooth(o)

def ball(name, r, loc, parent=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=20, ring_count=12)
    o = bpy.context.object; o.name = name; o.scale = scale
    if parent: o.parent = parent
    return smooth(o)

def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    e.location = loc
    if parent: e.parent = parent
    return e


# ---- the things on the table ------------------------------------------------------------
def make_table():
    box("table", (16, 12, 0.3), (0, 0, -0.15))                # top surface at z = 0; big, so it fills the picture

def make_paper():
    """A sheet of paper. It is a single flat face on purpose: a thick sheet would draw TWO lines per edge."""
    me = bpy.data.meshes.new("paper")
    w, h = 0.7, 0.95
    me.from_pydata([(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new("paper", me); bpy.context.scene.collection.objects.link(o)
    o.location = (-0.95, -0.15, 0.004); o.rotation_euler = (0, 0, math.radians(8))
    return o

def make_mug(x, y):
    """A mug with a hollow inside and a handle."""
    r, h, wall = 0.27, 0.58, 0.035
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=h, location=(x, y, h / 2))
    cup = bpy.context.object; cup.name = "mug"
    bm = bmesh.new(); bm.from_mesh(cup.data)
    top = [f for f in bm.faces if f.normal.z > 0.9 and f.calc_center_median().z > 0]
    bmesh.ops.delete(bm, geom=top, context='FACES_ONLY')      # open the top...
    bm.to_mesh(cup.data); bm.free()
    mod = cup.modifiers.new("walls", 'SOLIDIFY'); mod.thickness = wall; mod.offset = -1   # ...and give it walls
    smooth(cup)
    # handle: a ring standing beside the mug, half sunk into its wall
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.04, major_segments=24, minor_segments=8,
                                     location=(x + r + 0.09, y, h * 0.52), rotation=(math.radians(90), 0, 0))
    handle = bpy.context.object; handle.name = "mug_handle"; smooth(handle)
    return cup

def make_hand(wrist, yaw_deg):
    """A plain hand lying on the table: palm, four fingers (three bones each), a thumb, a forearm.
    Everything is a box, cone or ball. Then the whole hand is lowered until its lowest point just touches the table."""
    root = empty("hand", (0, 0, 0))
    parts = []
    parts.append(box("wrist", (0.14, 0.23, 0.08), (-0.01, 0, 0), root))
    palm = box("palm", (0.30, 0.36, 0.09), (0.17, 0, 0), root); parts.append(palm)
    for v in palm.data.vertices:            # taper the heel of the palm so it doesn't look like a slab
        if v.co.x < 0: v.co.y *= 0.84; v.co.z *= 0.85
    # four fingers: index..pinky. Each is three cones joined by balls, parented joint to joint so they bend together.
    ys = [0.125, 0.042, -0.042, -0.125]; lens = [0.30, 0.33, 0.30, 0.23]; radii = [0.048, 0.043, 0.037, 0.031]
    bends = [8, 14, 10]                     # degrees at the three knuckles: a relaxed, slightly curled hand
    for i in range(4):
        L, r = lens[i], radii[i]
        segs = [L * 0.45, L * 0.30, L * 0.25]
        joint = empty(f"finger{i}a", (0.32, ys[i], 0), root); joint.rotation_euler = (0, 0, math.radians(6 - 5 * i))
        parts.append(ball(f"finger{i}knuckle", r, (0, 0, 0), joint))
        for s in range(3):
            rr = r * (1 - 0.1 * s)
            parts.append(tube(f"finger{i}bone{s}", rr, rr * 0.9, segs[s], (segs[s] / 2, 0, 0), joint, along_x=True, verts=14))
            parts.append(ball(f"finger{i}tip{s}", rr * 0.9, (segs[s], 0, 0), joint))
            joint.rotation_euler[1] = math.radians(bends[s]) if s == 0 else joint.rotation_euler[1]
            if s < 2:
                nxt = empty(f"finger{i}{'bc'[s]}", (segs[s], 0, 0), joint); nxt.rotation_euler = (0, math.radians(bends[s + 1]), 0)
                joint = nxt
    thumb = empty("thumb_a", (0.07, 0.15, -0.01), root); thumb.rotation_euler = (0, math.radians(10), math.radians(38))
    parts.append(ball("thumb_knuckle", 0.052, (0, 0, 0), thumb))
    parts.append(tube("thumb_bone0", 0.05, 0.042, 0.17, (0.085, 0, 0), thumb, along_x=True, verts=14))
    thumb2 = empty("thumb_b", (0.17, 0, 0), thumb); thumb2.rotation_euler = (0, math.radians(12), 0)
    parts.append(ball("thumb_joint", 0.042, (0, 0, 0), thumb2))
    parts.append(tube("thumb_bone1", 0.042, 0.034, 0.15, (0.075, 0, 0), thumb2, along_x=True, verts=14))
    parts.append(ball("thumb_tip", 0.034, (0.15, 0, 0), thumb2))
    # forearm: a cone that rises a little as it goes back from the wrist, like a real arm resting on a table
    pivot = empty("forearm_pivot", (-0.12, 0, 0), root); pivot.rotation_euler = (0, math.radians(14), 0)
    parts.append(tube("forearm", 0.2, 0.14, 1.6, (-0.7, 0, 0), pivot, along_x=True, verts=24))      # overlaps the wrist by 0.1, so no gap shows when it tilts up
    for p in parts: p.lineart.usage = 'NO_INTERSECTION'      # joints would draw little rings otherwise
    root.location = (wrist[0], wrist[1], 0.3); root.rotation_euler = (0, 0, math.radians(yaw_deg))
    # lower the hand until its lowest point rests on the table (z = 0), so it neither floats nor sinks
    bpy.context.view_layer.update()
    low = min((p.matrix_world @ v.co).z for p in parts for v in p.data.vertices)
    root.location.z -= low
    return root


# ---- camera ------------------------------------------------------------------------------
TARGET = Vector((-0.1, 0.05, 0.15))     # the point the camera looks at

def smoothstep(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

def place_camera(cam, t):
    """Slow push-in and sideways drift over the whole clip, eased at both ends. t is in seconds."""
    e = smoothstep(t / S.SECONDS)
    dist = S.CAMERA_DISTANCE[0] + (S.CAMERA_DISTANCE[1] - S.CAMERA_DISTANCE[0]) * e
    drift = math.radians(S.CAMERA_DRIFT_DEG[0] + (S.CAMERA_DRIFT_DEG[1] - S.CAMERA_DRIFT_DEG[0]) * e)
    el = math.radians(S.CAMERA_ELEVATION_DEG)
    cam.location = TARGET + dist * Vector((math.sin(drift) * math.cos(el), -math.cos(drift) * math.cos(el), math.sin(el)))
    cam.rotation_euler = (TARGET - cam.location).to_track_quat('-Z', 'Y').to_euler()


# ---- passes ------------------------------------------------------------------------------
def white_flat(sc):
    sh = sc.display.shading
    sh.color_type = 'SINGLE'; sh.single_color = (1, 1, 1)
    sh.background_type = 'VIEWPORT'; sh.background_color = (1, 1, 1)
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (1, 1, 1)
    sh.show_object_outline = False; sh.show_cavity = False

def setup_lines_pass(sc, world3d):
    """Line Art: Blender finds the outline and creases of everything in the collection and draws them as lines."""
    white_flat(sc); sc.display.shading.light = 'FLAT'
    mat = bpy.data.materials.new("graphite"); bpy.data.materials.create_gpencil_data(mat)
    mat.grease_pencil.color = (0, 0, 0, 1)      # pure black on white; post.py turns it into graphite
    gp = bpy.data.grease_pencils.new("lines")
    o = bpy.data.objects.new("lines", gp); sc.collection.objects.link(o)
    gp.materials.append(mat)
    layer = gp.layers.new("lineart"); layer.frames.new(1)
    la = o.modifiers.new("Line Art", 'LINEART')
    # Draw the outlines only when a picture is rendered, not for a preview nobody sees. Same picture;
    # a little faster here (22 to 19 s), and it can matter much more in a bigger scene.
    la.show_viewport = False
    la.source_type = 'COLLECTION'; la.source_collection = world3d
    la.target_layer = layer.name; la.target_material = mat
    la.radius = S.LINE_THICKNESS * 0.0025 * (sc.render.resolution_x / 1920)
    la.use_contour = True; la.use_crease = True; la.use_material = True       # outline, sharp edges
    la.use_intersection = True; la.use_loose = True; la.use_edge_overlap = True   # where shapes cut through each other
    la.crease_threshold = math.radians(S.LINE_CREASE_DEG)
    la.use_crease_on_smooth = False        # no dotted lines along smooth curves like fingers
    la.use_geometry_space_chain = True
    la.opacity = 1.0

def setup_shade_pass(sc):
    """Plain white objects, one sun, soft shadows. The post turns the grey of the shadows into hatching."""
    white_flat(sc)
    sh = sc.display.shading
    sh.light = 'STUDIO'; sh.show_shadows = True; sh.shadow_intensity = S.SHADOW_STRENGTH
    sc.display.light_direction = S.LIGHT_DIRECTION      # in Workbench, THIS is the sun
    sc.render.film_transparent = False


def setup_flat_pass(sc, color_of):
    """Every thing in one flat color, no light at all. color_of(name) gives (r, g, b)."""
    white_flat(sc)
    sh = sc.display.shading
    sh.light = 'FLAT'; sh.color_type = 'OBJECT'
    for o in bpy.data.objects:
        # settings.py colors are screen colors; Blender wants "linear" ones and turns them back when it draws
        if o.type == 'MESH': o.color = (*(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in color_of(o.name)), 1)

def color_for(name):
    """The longest start-of-name in COLORS that fits: "mug_handle" uses "mug"; anything else uses ""."""
    return S.COLORS[max((k for k in S.COLORS if name.startswith(k)), key=len)]

def depth_fix(cam):
    """The paper lies almost on the table. A nearer far-limit and a farther near-limit let Blender tell them apart."""
    cam.data.clip_start, cam.data.clip_end = 1.0, 40.0


def main():
    a = get_args()
    which = a.get("pass", ["lines"])[0]
    lo, hi = (int(a["frames"][0]), int(a["frames"][1])) if "frames" in a else (1, S.FRAMES)
    step = int(a["step"][0]) if "step" in a else 1
    out = a.get("out", ["build/frames"])[0]
    w, h = map(int, a["res"][0].lower().split("x")) if "res" in a else S.RES

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.fps = S.FPS
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
    sc.display.render_aa = '8'
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'

    make_table(); make_paper(); make_mug(0.15, 0.35); make_hand((1.15, -0.35), 168)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
    cam.data.lens = S.LENS_MM; sc.camera = cam

    # everything that is not the camera goes into one collection: the "world" that Line Art draws
    world3d = bpy.data.collections.new("world3d"); sc.collection.children.link(world3d)
    for o in list(sc.collection.objects):
        if o.type == 'CAMERA': continue
        sc.collection.objects.unlink(o); world3d.objects.link(o)

    if which == "lines":
        setup_lines_pass(sc, world3d)
    elif which == "color":
        depth_fix(cam)
        setup_flat_pass(sc, color_for)
    elif which == "thing":
        depth_fix(cam)
        thing = a["thing"][0]
        white = [o for o in world3d.objects if o.type == 'MESH' and o.name.startswith(thing)]
        if not white: sys.exit(f"Nothing in the scene has a name starting with '{thing}'")
        setup_flat_pass(sc, lambda n: (1, 1, 1) if n.startswith(thing) else (0, 0, 0))
        sc.display.shading.background_color = (0, 0, 0)
        # everything else stays in the picture, in black: whatever is in front of the thing cuts it out of the mask
    else:
        setup_shade_pass(sc)
        sc.display.shading.show_shadows = (which == "shade")
        # The sheet of paper lies exactly on the table, so in the shade pass the two surfaces fight
        # for the same pixels and flicker. The paper is flat and casts no shadow: leave it out here
        # (its outline still draws in the lines pass).
        bpy.data.objects["paper"].hide_render = True

    os.makedirs(out, exist_ok=True)
    for f in range(lo, hi + 1, step):
        place_camera(cam, (f - 1) / S.FPS)
        bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(out, f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)

main()
