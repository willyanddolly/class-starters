"""turntable.py: turn a flat SVG drawing into a "cookie-cutter" 3D model
(the drawing, given real thickness), light it, spin it on a turntable, and
render it to a video. Everything happens on your own computer.

HOW TO RUN (Blender is free; see README.md). Everything after the two dashes
is for this script:

    blender -b -P turntable.py -- --svg ../act2/doodlebug.svg --seconds 4 --fps 30 --out out/turntable.mp4

Other things you can add after the dashes:
    --still build/ghost.png    render ONE picture instead of a video
    --angle 30                 (with --still) how far round the turn the picture is taken
    --engine CYCLES            override ENGINE below
    --samples 32               override SAMPLES below
    --res 1280x720             override RESOLUTION below
    --denoise no               override DENOISE below (Cycles)
    --first 10                 render only the first 10 frames (quick test)

How it works, in order:
  1. Empty the default scene.
  2. Import the SVG as curves (Blender's own SVG importer; it only reads fills).
  3. Give every part thickness: outlines (the SVG's strokes) become a dark layer
     under the color, thin lines become round tubes, and the BACK is painted like
     a cookie's back: the same drawing, without the face (eyes, mouth, brows).
  4. Stand it up, center it, put its feet on the floor.
  5. Add a warm key light, a soft fill light, a gentle rim light, a curved backdrop and a camera.
  6. Spin it TURN_DEGREES over the shot, render the frames, join them with ffmpeg.

Check an SVG that someone else made with  python3 ../tools/check-svg.py FILE  first.
"""

import math
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

import bpy
from mathutils import Vector

# ---- SETTINGS: change one number, run again ----
THICKNESS = 0.16           # how thick the drawing is, in the model's units (the character is 2.0 tall)
TURN_DEGREES = 360         # how far it turns during the shot
ENGINE = "BLENDER_EEVEE"   # "BLENDER_EEVEE" (fast; worked headless here) or "CYCLES" (slower, more physical light)
SAMPLES = 32               # how many light "tries" per pixel: more = smoother and slower
SEED = 7                   # Cycles' random numbers start here, so the same settings give the same picture
RESOLUTION = (1920, 1080)  # width, height in pixels
DENOISE = True             # Cycles only: smooth the grain left by few samples
SIDE_COLOR = "fill"       # "fill": the slab's sides are the shape's own color (a bit darker), the dark outline
                           # stays a thin band on the front and back rims. "dark": the old look, dark sides.
SIDE_SHADE = 0.82          # (SIDE_COLOR = "fill") how much darker the sides are: 1 = same color, 0.8 = a touch darker
PAINTED_BACK = True        # the back shows the drawing again (without the face); False: a plain dark back
FACE_PARTS = ("eye", "mouth", "brow")   # groups whose id starts with one of these are "face": left off the back
TUBE_ROUNDNESS = 1.0       # thin lines become round tubes this many times as thick as the drawn line
MIN_TUBE = 0.014           # but never thinner than this radius, or they vanish from the side
EDGE_ROUNDING = 0.012      # how round the edges are (0 = sharp cookie-cutter edges)
CHAR_HEIGHT = 2.0          # the model is scaled so its tallest side is this big
KEY_COLOR = (1.0, 0.86, 0.68)    # the warm main light
FILL_COLOR = (0.75, 0.85, 1.0)   # the cool soft light
FLOOR_COLOR = "#E9E4DA"   # the backdrop (floor and wall are one curved sheet)
RIM_COLOR = (1.0, 0.95, 0.9)     # the soft edge glow from behind
BACKDROP_LIT = 0.55        # how much real light it reflects (this is what lets the shadow show)
BACKDROP_GLOW = 0.4        # how much of the backdrop's brightness is its own glow (the rest is real light)
# ------------------------------------------------

HERE = os.path.dirname(os.path.abspath(__file__))
SHAPES = ("path", "ellipse", "circle", "rect", "polygon", "polyline", "line")


# ---------- 0. the options after "--" ----------
def read_options(extra=None):
    """The options after the two dashes. `extra` lets another script (hop.py) add its own."""
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opt = {"svg": os.path.join(HERE, "../act2/doodlebug.svg"), "seconds": 4.0, "fps": 30,
           "out": os.path.join(HERE, "out/turntable.mp4"), "still": None, "angle": 25.0,
           "engine": ENGINE, "samples": SAMPLES, "res": RESOLUTION, "first": None, "denoise": DENOISE}
    opt.update(extra or {})
    i = 0
    while i < len(args):
        name, value = args[i].lstrip("-").replace("-", "_"), args[i + 1]
        old = opt.get(name)
        if name == "res":
            opt["res"] = tuple(int(n) for n in value.lower().split("x"))
        elif isinstance(old, bool):
            opt[name] = value.lower() in ("1", "true", "yes", "on")
        elif isinstance(old, int) or name == "first":
            opt[name] = int(value)
        elif isinstance(old, float):
            opt[name] = float(value)
        else:
            opt[name] = value
        i += 2
    return opt


# ---------- 1. a color from "#RRGGBB" (the file's color, as Blender wants it) ----------
def hex_to_linear(text):
    text = text.strip().lstrip("#")
    if len(text) == 3:
        text = "".join(c * 2 for c in text)
    if len(text) != 6 or not re.fullmatch("[0-9A-Fa-f]{6}", text):
        print("  (color", text, "not understood; using gray)")
        text = "888888"
    out = []
    for i in (0, 2, 4):
        c = int(text[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


MATERIALS = {}


def paint(name, roughness=0.55):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25    # matte, like paint
    return mat, bsdf


def material_for(color_hex, matte=False):
    key = (color_hex, matte)
    if key not in MATERIALS:
        mat, bsdf = paint("paint_" + color_hex, roughness=1.0 if matte else 0.55)
        bsdf.inputs["Base Color"].default_value = hex_to_linear(color_hex)
        if matte and "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.0
        MATERIALS[key] = mat
    return MATERIALS[key]


def shade_hex(color_hex, k):
    text = color_hex.strip().lstrip("#")
    if len(text) == 3:
        text = "".join(c * 2 for c in text)
    try:
        return "%02X%02X%02X" % tuple(int(int(text[i:i + 2], 16) * k) for i in (0, 2, 4))
    except ValueError:
        return text


def tube_material(edge_hex, inner_hex, ratio):
    """A round tube drawn as a dark stroke with a colored stroke on top. A real tube is round,
    so the color can't sit "on top": instead the middle of the tube (where we look straight at
    it) is colored and the edges (where the surface turns away from us) are dark.
    `ratio` is how wide the colored stroke was compared with the dark one."""
    key = ("tube", edge_hex, inner_hex, round(ratio, 2))
    if key not in MATERIALS:
        mat, bsdf = paint("tube_" + inner_hex)
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        geo = nodes.new("ShaderNodeNewGeometry")
        dot = nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        links.new(geo.outputs["Normal"], dot.inputs[0])
        links.new(geo.outputs["Incoming"], dot.inputs[1])
        absval = nodes.new("ShaderNodeMath")
        absval.operation = "ABSOLUTE"
        links.new(dot.outputs["Value"], absval.inputs[0])
        edge = nodes.new("ShaderNodeMath")        # 1 on the dark edge, 0 in the colored middle
        edge.operation = "LESS_THAN"
        edge.inputs[1].default_value = math.sqrt(1 - ratio * ratio)
        links.new(absval.outputs[0], edge.inputs[0])
        mix = nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs[6].default_value = hex_to_linear(inner_hex)
        mix.inputs[7].default_value = hex_to_linear(edge_hex)
        links.new(edge.outputs[0], mix.inputs[0])
        links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        MATERIALS[key] = mat
    return MATERIALS[key]


# ---------- 2. read the SVG and write a simpler copy ----------
# Blender's importer reads fills only. So we write a temporary SVG where every
# shape has its own id, and the id carries what we need to remember:
#   e012_F_86B83A_0_body_x_0            a filled shape (kind F): color, (no outline), which part it is in
#   e012_O_1E1B18_10_body_x_0           its outline (kind O): same shape, dark, drawn under the fill
#   e013_T_1E1B18_13_antennaleft_x_0    a thin line (kind T): becomes a round tube
#   e014_T_1E1B18_46_armright_86B83A_26 a dark stroke with a narrower colored one on top: ONE tube
def local(tag):
    return tag.split("}")[-1]


def style_of(el, inherited):
    now = dict(inherited)
    for key in ("fill", "stroke", "stroke-width", "opacity", "display"):
        if el.get(key) is not None:
            now[key] = el.get(key).strip()
    # a style="..." attribute can say the same things
    for part in (el.get("style") or "").split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            if k.strip() in now or k.strip() in ("fill", "stroke", "stroke-width", "opacity", "display"):
                now[k.strip()] = v.strip()
    if el.get("transform"):
        now["transform"] = (inherited.get("transform", "") + " " + el.get("transform")).strip()
    return now


def simplify_svg(svg_path, out_path):
    root = ET.parse(svg_path).getroot()
    pieces = []     # one dict per piece

    def add(kind, color, width, part, tag, attrs, transform):
        pieces.append({"kind": kind, "color": color, "width": width, "part": part,
                       "tag": tag, "attrs": attrs, "transform": transform, "inner": None})

    def walk(el, inherited, part):
        now = style_of(el, inherited)
        if el.get("id"):
            part = re.sub("[^A-Za-z0-9]", "", el.get("id")) or "x"    # the nearest group name
        if now.get("display") == "none":          # hidden spare faces ("mouth@o") stay hidden
            return
        if local(el.tag) in SHAPES:
            if float(now.get("opacity", 1)) < 0.5:   # faint shadows: the floor makes the real one
                return
            fill = now.get("fill", "#000000")
            stroke = now.get("stroke", "none")
            width = float(re.sub("[^0-9.]", "", now.get("stroke-width", "1")) or 1)
            attrs = {k: v for k, v in el.attrib.items() if k not in
                     ("fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin", "style",
                      "transform", "id", "opacity", "display")}
            tag, trans = local(el.tag), now.get("transform")
            has_fill = fill not in ("none", "transparent")
            has_stroke = stroke not in ("none", "transparent")
            if has_stroke and has_fill:
                add("O", stroke.lstrip("#"), width, part, tag, attrs, trans)
            if has_fill:
                add("F", fill.lstrip("#"), 0, part, tag, attrs, trans)
            elif has_stroke:
                last = pieces[-1] if pieces else None
                if (last and last["kind"] == "T" and last["inner"] is None and last["tag"] == tag
                        and last["attrs"] == attrs and last["transform"] == trans and last["width"] > width):
                    last["inner"] = (stroke.lstrip("#"), width)     # a colored stroke on a wider dark one
                else:
                    add("T", stroke.lstrip("#"), width, part, tag, attrs, trans)
        for child in el:
            walk(child, {k: v for k, v in now.items() if k not in ("opacity", "display")}, part)

    walk(root, {}, "x")
    head = '<svg xmlns="http://www.w3.org/2000/svg"'
    for key in ("width", "height", "viewBox"):
        if root.get(key):
            head += ' %s="%s"' % (key, root.get(key))
    lines = [head + ">"]
    # a calibration square, 1000 px wide, so we can learn how big Blender made one pixel
    lines.append('<rect id="CAL" x="0" y="0" width="1000" height="1000" fill="#000000"/>')
    for n, p in enumerate(pieces):
        inner = p["inner"] or ("x", 0)
        pid = "e%03d_%s_%s_%s_%s_%s_%s" % (n, p["kind"], p["color"], ("%g" % p["width"]).replace(".", "p"),
                                            p["part"], inner[0], ("%g" % inner[1]).replace(".", "p"))
        text = " ".join('%s="%s"' % (k, v.replace('"', "")) for k, v in p["attrs"].items())
        trans = ' transform="%s"' % p["transform"] if p["transform"] else ""
        lines.append('<%s id="%s" %s fill="#%s"%s/>' % (p["tag"], pid, text, p["color"], trans))
    lines.append("</svg>")
    with open(out_path, "w") as f:
        f.write("\n".join(lines))
    return len(pieces)


# ---------- 3. import the curves ----------
def import_svg(svg_path):
    if not hasattr(bpy.ops.import_curve, "svg"):
        import addon_utils
        for name in ("io_curve_svg", "bl_ext.blender_org.io_curve_svg"):
            try:
                addon_utils.enable(name, default_set=False)
            except Exception:
                pass
    if not hasattr(bpy.ops.import_curve, "svg"):
        sys.exit("This Blender has no SVG importer. Install Blender from blender.org.")
    before = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=svg_path)
    return [o for o in bpy.data.objects if o not in before]


def first_point(o):
    """Where a line starts (for a thin line that is its root: where it hangs from the body)."""
    spline = o.data.splines[0]
    p = spline.bezier_points[0].co if spline.type == "BEZIER" else spline.points[0].co.to_3d()
    return o.matrix_world @ p


def build_character(svg_path):
    tmp = os.path.join(HERE, "build", "simplified.svg")
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    simplify_svg(svg_path, tmp)
    curves = import_svg(tmp)
    # how many Blender units is one SVG pixel? ask the calibration square
    cal = [o for o in curves if o.name.startswith("CAL")][0]
    unit = cal.dimensions.x / 1000
    curves = [o for o in curves if o != cal]
    bpy.data.objects.remove(cal)
    curves.sort(key=lambda o: o.name)

    # make the whole drawing CHAR_HEIGHT tall: scale the points themselves, then forget the scale
    bpy.ops.object.select_all(action="DESELECT")
    lo, hi = Vector((1e9, 1e9)), Vector((-1e9, -1e9))
    for o in curves:
        for corner in o.bound_box:
            lo.x, lo.y = min(lo.x, corner[0]), min(lo.y, corner[1])
            hi.x, hi.y = max(hi.x, corner[0]), max(hi.y, corner[1])
    shrink = CHAR_HEIGHT / max(hi.y - lo.y, hi.x - lo.x)
    px = unit * shrink          # one SVG pixel, in our units
    for o in curves:
        o.select_set(True)
    bpy.context.view_layer.objects.active = curves[0]
    for o in curves:
        o.scale = (shrink, shrink, shrink)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for o in curves:      # applying a scale also scales each point's "radius", which would fatten everything
        for spline in o.data.splines:
            for point in list(spline.bezier_points) + list(spline.points):
                point.radius = 1.0

    parts, pivots = {}, {}      # which objects belong to each named part, and where each part hangs from
    for o in curves:
        part = re.sub(r"\.\d{3}$", "", o.name).split("_")[4]
        parts.setdefault(part, []).append(o)
        pivots.setdefault(part, first_point(o))

    # Give each one its thickness. Later shapes sit a hair in front of earlier ones,
    # so the eye is on top of the face and nothing fights for the same spot.
    # The back of every slab is flat; the painted back (the "skins") goes behind it.
    n = len(curves)
    gap = THICKNESS * 0.4 / max(n, 1)
    skin_gap = THICKNESS * 0.25 / max(n, 1)
    back = -THICKNESS / 2
    skins = []
    for i, o in enumerate(curves):
        _, kind, color, width, part, inner_color, inner_width = re.sub(r"\.\d{3}$", "", o.name).split("_")[:7]
        width = float(width.replace("p", ".")) * px
        is_face = part.startswith(FACE_PARTS)
        front = THICKNESS / 2 + i * gap
        data = o.data
        o.data.materials.clear()
        if kind == "T":      # a thin line: a real round tube
            radius = max(width / 2 * TUBE_ROUNDNESS, MIN_TUBE)
            if inner_color != "x":
                ratio = min(float(inner_width.replace("p", ".")) * px / max(width, 1e-6), 0.95)
                data.materials.append(tube_material(color, inner_color, ratio))
            else:
                data.materials.append(material_for(color))
            data.dimensions = "3D"
            data.bevel_depth = radius
            data.bevel_resolution = 6
            data.use_fill_caps = True
            # face lines (brows) sit on the face; other lines run through the middle of their layer
            o.location.z = front - radius * 0.5 if is_face else (front + back) / 2
            continue
        data.materials.append(material_for(color))
        if kind == "O" and SIDE_COLOR == "fill" and i + 1 < n:
            nxt = re.sub(r"\.\d{3}$", "", curves[i + 1].name).split("_")
            if nxt[1] == "F" and nxt[4] == part:       # the fill of this same shape follows its outline
                data.materials.append(material_for(shade_hex(nxt[2], SIDE_SHADE)))
                o["side_paint"] = True                  # see stand_up(): the sides get this second paint
        data.dimensions = "2D"
        data.fill_mode = "BOTH"
        # "bevel" swells the shape outward with a rounded edge: that gives the rounded
        # rim, and (for the outline layer) the dark band around the color.
        swell = EDGE_ROUNDING + (width / 2 if kind == "O" else 0)
        data.bevel_depth = swell
        data.bevel_resolution = 3
        data.extrude = max((front - back) / 2 - swell, 0)
        o.location.z = (front + back) / 2
        if PAINTED_BACK and not is_face:
            # the painted back: a thin copy of this shape behind the slab. Later shapes sit
            # further back, so seen from behind the stacking is the same as the front.
            skin = o.copy()
            skin.data = o.data.copy()
            skin.name = "skin_" + o.name
            skin.data.extrude = 0
            skin.location.z = back - 0.001 - i * skin_gap + swell
            bpy.context.scene.collection.objects.link(skin)
            skins.append(skin)
            parts[part].append(skin)      # the painted back moves with its part (arms, antennae)
    return curves + skins, parts, pivots


# ---------- 4. stand it up, center it, feet on the floor ----------
def stand_up(curves, parts, pivots, lag_parts=()):
    """Returns the "rig": empties to spin, hop and tilt the drawing, plus one pivot per
    part that should trail behind (antennae, a tail): they turn about the point they hang from."""
    # curves -> meshes, so we can measure them exactly
    bpy.ops.object.select_all(action="DESELECT")
    for o in curves:
        o.select_set(True)
    bpy.context.view_layer.objects.active = curves[0]
    bpy.ops.object.convert(target="MESH")
    for o in curves:          # outline slabs: dark on the front and back faces, the shape's own color on the sides
        if o.get("side_paint") and len(o.data.materials) > 1:
            for poly in o.data.polygons:
                poly.material_index = 0 if abs(poly.normal.z) > 0.5 else 1
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in curves:
        for v in o.data.vertices:
            for a in range(3):
                lo[a], hi[a] = min(lo[a], v.co[a]), max(hi[a], v.co[a])
    shift = Vector((-(lo.x + hi.x) / 2, -lo.y, -(lo.z + hi.z) / 2))     # feet (lowest point) at height 0
    # three empties, one inside the next: Spin turns it, Hop lifts and squashes it (about the feet),
    # Upright stands the drawing up (SVG's "down" is Blender's -Y)
    spin, hop, stand = (bpy.data.objects.new(name, None) for name in ("Spin", "Hop", "Upright"))
    for e in (spin, hop, stand):
        bpy.context.scene.collection.objects.link(e)
    hop.parent = spin
    stand.parent = hop
    stand.rotation_euler.x = math.radians(90)
    pivot_empties = {}
    for part, objs in parts.items():
        if part.startswith(tuple(lag_parts)):
            p = pivots[part] + shift
            e = bpy.data.objects.new("Pivot_" + part, None)
            bpy.context.scene.collection.objects.link(e)
            e.parent, e.location = stand, p
            pivot_empties[part] = e
            for o in objs:
                o.parent, o.location = e, shift - p
    for o in curves:
        if o.parent is None:
            o.parent = stand
            o.location = shift
    return {"spin": spin, "hop": hop, "upright": stand, "size": hi - lo, "pivots": pivot_empties,
            "objects": list(curves)}


# ---------- 5. light, backdrop, camera ----------
def make_backdrop(width=80.0):
    """One sheet that is a floor, curves up (a "cyclorama") and carries on as a wall. There is no
    edge where floor meets wall, so there is no horizon line."""
    flat_start, flat_end, curve_r, wall_h = -40.0, 2.5, 4.0, 40.0
    profile = [(flat_start, 0.0), (flat_end, 0.0)]
    for k in range(1, 13):
        a = math.radians(90 * k / 12)
        profile.append((flat_end + curve_r * math.sin(a), curve_r * (1 - math.cos(a))))
    profile.append((flat_end + curve_r, curve_r + wall_h))
    verts, faces = [], []
    for y, z in profile:
        verts += [(-width / 2, y, z), (width / 2, y, z)]
    for k in range(len(profile) - 1):
        faces.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
    mesh = bpy.data.meshes.new("Backdrop")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Backdrop", mesh)
    bpy.context.scene.collection.objects.link(obj)
    for poly in mesh.polygons:
        poly.use_smooth = True
    mesh.materials.append(backdrop_material())
    return obj


def backdrop_material():
    """Mostly a soft glow of its own (so no bright spot where a light lands), a little real
    lighting on top (so the character's shadow still lands on it). It fades a touch darker going up the wall."""
    mat = bpy.data.materials.new("Backdrop")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    color = hex_to_linear(FLOOR_COLOR.lstrip("#"))
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = tuple(c * BACKDROP_LIT for c in color[:3]) + (1.0,)
    bsdf.inputs["Roughness"].default_value = 1.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
    height = nodes.new("ShaderNodeSeparateXYZ")
    links.new(nodes.new("ShaderNodeNewGeometry").outputs["Position"], height.inputs[0])
    fade = nodes.new("ShaderNodeMath")          # 1 at the floor, a bit less up the wall
    fade.operation = "MULTIPLY_ADD"
    fade.use_clamp = True
    fade.inputs[1].default_value = -0.03
    fade.inputs[2].default_value = 1.0
    links.new(height.outputs["Z"], fade.inputs[0])
    glow = nodes.new("ShaderNodeEmission")
    glow.inputs["Color"].default_value = color
    strength = nodes.new("ShaderNodeMath")
    strength.operation = "MULTIPLY"
    strength.inputs[1].default_value = BACKDROP_GLOW
    links.new(fade.outputs[0], strength.inputs[0])
    links.new(strength.outputs[0], glow.inputs["Strength"])
    add = nodes.new("ShaderNodeAddShader")
    links.new(glow.outputs[0], add.inputs[0])
    links.new(bsdf.outputs[0], add.inputs[1])
    links.new(add.outputs[0], nodes["Material Output"].inputs["Surface"])
    return mat


def set_up_world(rig, extra_height=0.0):
    scene = bpy.context.scene
    size = rig["size"]
    height = size.y
    radius = math.hypot(size.x, size.z) / 2     # how far out it swings when it turns
    make_backdrop()
    # the sky matches the backdrop, so nothing shows past it
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes["Background"]
    sky.inputs["Color"].default_value = hex_to_linear(FLOOR_COLOR)
    sky.inputs["Strength"].default_value = 0.55

    target = bpy.data.objects.new("LookHere", None)
    frame_h = height + extra_height            # the tallest it ever gets, hop included
    target.location = (0, 0, frame_h * 0.45)
    scene.collection.objects.link(target)

    def area_light(name, color, power, size_m, location):
        data = bpy.data.lights.new(name, "AREA")
        data.color = color
        data.energy = power
        data.size = size_m          # a bigger light makes softer shadows
        obj = bpy.data.objects.new(name, data)
        obj.location = location
        scene.collection.objects.link(obj)
        track = obj.constraints.new("TRACK_TO")
        track.target = look_at
        track.track_axis = "TRACK_NEGATIVE_Z"
        track.up_axis = "UP_Y"
        return obj

    look_at = bpy.data.objects.new("LightsLookHere", None)      # the lights aim at the character, not the hop's top
    look_at.location = (0, 0, height * 0.5)
    scene.collection.objects.link(look_at)
    s = (height / 2) ** 2
    area_light("Key", KEY_COLOR, 420 * s, 3.5, (-3.6, -4.2, height * 1.9))     # warm, from the front left
    area_light("Fill", FILL_COLOR, 160 * s, 6.0, (4.5, -3.5, height * 0.9))    # soft and cool, from the right
    area_light("Top", (1, 1, 1), 320 * s, 2.5, (0.3, -0.6, height * 3.2))      # straight down: a soft shadow under it
    # the rim: two small lights behind, one each side, so the edges glow
    rims = [area_light("RimLeft", RIM_COLOR, 420 * s, 2.0, (-2.6, 3.0, height * 1.1)),
            area_light("RimRight", RIM_COLOR, 420 * s, 2.0, (2.6, 3.0, height * 1.1))]
    # "light linking": the rim lights shine only on the character, not on the backdrop (that is what
    # keeps a bright patch off the floor)
    only_character = bpy.data.collections.new("Character")
    scene.collection.children.link(only_character)
    for o in rig["objects"]:
        only_character.objects.link(o)
    for rim in rims:
        rim.light_linking.receiver_collection = only_character

    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = 50
    cam = bpy.data.objects.new("Camera", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    aspect = scene.render.resolution_x / scene.render.resolution_y
    half_v = math.atan(cam_data.sensor_width / aspect / 2 / cam_data.lens)   # half the vertical view
    half_h = math.atan(cam_data.sensor_width / 2 / cam_data.lens)
    need_h = (frame_h * 0.6) / math.tan(half_v)         # room for the height (with margin)
    need_w = (radius * 1.2) / math.tan(half_h)           # room for the width as it turns or squashes
    dist = max(need_h, need_w)
    # the camera hangs on an empty at the middle of the floor: turn the empty and the camera orbits
    cam_rig = bpy.data.objects.new("CameraRig", None)
    scene.collection.objects.link(cam_rig)
    cam.parent = cam_rig
    cam.location = (0, -dist, frame_h * 0.8)
    track = cam.constraints.new("TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    rig["cam"], rig["cam_rig"], rig["cam_dist"] = cam, cam_rig, dist
    return cam


# ---------- 6. render settings, the turn, the video ----------
def set_up_render(opt):
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = opt["res"]
    scene.render.resolution_percentage = 100
    scene.render.fps = opt["fps"]
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "Standard"       # keep the drawing's colors as drawn
    scene.view_settings.look = "None"
    scene.render.engine = opt["engine"]
    if opt["engine"] == "CYCLES":
        scene.cycles.device = "CPU"
        scene.cycles.samples = opt["samples"]
        scene.cycles.seed = SEED
        scene.cycles.use_animated_seed = False           # same seed every frame
        scene.cycles.use_denoising = opt["denoise"]
        scene.cycles.max_bounces = 4
        scene.render.threads_mode = "AUTO"
    else:
        scene.eevee.taa_render_samples = opt["samples"]


def animate_turn(spin, frames):
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, frames
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    spin.rotation_euler.z = 0
    spin.keyframe_insert("rotation_euler", index=2, frame=1)
    # one frame past the end, so the last frame is a step short of a full turn and the video loops
    spin.rotation_euler.z = math.radians(TURN_DEGREES)
    spin.keyframe_insert("rotation_euler", index=2, frame=frames + 1)


def prepare(opt, lag_parts=(), extra_height=0.0):
    """Steps 1 to 5 and the render settings: returns the rig, ready to pose or spin."""
    bpy.ops.wm.read_factory_settings(use_empty=True)        # 1. clear the default scene
    bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = opt["res"]
    curves, parts, pivots = build_character(os.path.abspath(opt["svg"]))
    rig = stand_up(curves, parts, pivots, lag_parts)
    set_up_world(rig, extra_height)
    set_up_render(opt)
    return rig


def render_and_join(opt, frames):
    """Render frames 1..frames to build/frames/, then join them into the video with ffmpeg."""
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, frames
    out = os.path.abspath(opt["out"])
    frame_dir = os.path.join(HERE, "build", "frames")
    os.makedirs(frame_dir, exist_ok=True)
    for old in os.listdir(frame_dir):
        if old.endswith(".png"):
            os.remove(os.path.join(frame_dir, old))
    scene.render.filepath = os.path.join(frame_dir, "f_")
    if opt["first"]:
        scene.frame_end = min(frames, opt["first"])
    bpy.ops.render.render(animation=True)
    if opt["first"]:
        return
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(opt["fps"]),
                    "-i", os.path.join(frame_dir, "f_%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", out], check=True)
    print("Wrote", out)


def render_still(opt):
    scene = bpy.context.scene
    scene.render.filepath = os.path.abspath(opt["still"])
    os.makedirs(os.path.dirname(scene.render.filepath), exist_ok=True)
    bpy.ops.render.render(write_still=True)


def main():
    opt = read_options()
    rig = prepare(opt)
    if opt["still"]:
        rig["spin"].rotation_euler.z = math.radians(opt["angle"])
        render_still(opt)
        return
    frames = int(round(opt["seconds"] * opt["fps"]))
    animate_turn(rig["spin"], frames)
    render_and_join(opt, frames)


if __name__ == "__main__":
    main()
