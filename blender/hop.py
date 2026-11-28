"""hop.py: make the cookie-cutter 3D character MOVE: a hop with squash and stretch, antennae
that trail a little behind, and a gentle camera move. (turntable.py spins it; this hops it.)

It reuses everything in turntable.py (import, thickness, painted back, lights, camera), so
read that file's top comment first. Everything happens on your own computer.

HOW TO RUN (Blender is free; see README.md). Everything after the two dashes is for this script:

    blender -b -P hop.py -- --svg ../act2/doodlebug.svg --out out/hop.mp4

Other things you can add after the dashes (each one overrides the setting of the same name below):
    --move float               a gentle float instead of a hop (try it on ../act2/ghost.svg)
    --tongue true --tongue-at 3.25   a small green tongue pokes out for a blep (doodle-bug only)
    --arm-raise 110 (degrees)   --arm-wave true/false   --arm-lag 0.08
    --hop-height 0.35          --squash 0.3     --antenna-lag 0.12     --camera-move 10
    --seconds 3  --fps 30  --res 1280x720  --engine CYCLES  --samples 16  --seed 7  --thickness 0.2
    --still build/one.png --at 1.5     render ONE picture, 1.5 seconds into the move
    --first 10                 render only the first 10 frames (quick test)

The idea of the hop is the same as the flat one in ../web/hop.js: squash down first (anticipation),
stretch as it takes off, a smooth arc, squash on landing, a wobble, then rest. Squash and stretch
keep the volume about the same: taller means thinner, shorter means wider.
"""

import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import turntable as base          # noqa: E402  (our other file; its settings are shared)

# ---- SETTINGS: change one number, run again ----
MOVE = "hop"               # "hop" (squash, take off, arc, land) or "float" (a slow bob and sway, good for a ghost)
HOP_HEIGHT = 0.7           # how high it hops, in model units (the character is 2.0 tall)
SQUASH = 0.28              # how much it squashes before the hop and on landing (0 = stays stiff, 0.5 = very squashy)
EASE = True                # True: slow in, slow out. False: even steps, the robot version
ANTENNA_LAG = 0.12         # seconds the antennae (or tail) trail behind the body. 0 = stiff
ANTENNA_SWING = 28         # how far (degrees) the trailing parts swing at the fastest moment
ARM_RAISE = 80             # degrees the arms lift (at the shoulder) at the top of the hop. 0 = arms hang still
ARM_WAVE = True            # True: after landing, one arm gives a small wave at the end. False: no wave
TONGUE = False             # True: a small green tongue (built in code; the drawing has none) pokes out in a quick "blep" near the end.
                           # Only for the doodle-bug hop; leave it False for most moves so it stays a surprise
TONGUE_AT = 3.25           # seconds into the shot when the blep starts (after he has landed and settled)
TONGUE_LENGTH = 0.6        # how long the tongue is, as a fraction of the mouth's width
TONGUE_COLOR = "#A8D45A"  # a light shade of his own greens (no dark outline); it gets small bumps and a soft sheen
MOUTH_OPEN = 1.0           # how wide the mouth opens for the blep (0 = the drawn mouth only), so the tongue comes out of the dark
ARM_LAG = 0.08             # seconds the arms trail behind the body's move (a little like the antennae)
CAMERA_MOVE = 10           # degrees the camera drifts round the character during the shot (0 = locked off)
FLOAT_HEIGHT = 0.3         # (MOVE = "float") how high it rises
FLOAT_BOBS = 2             # (MOVE = "float") how many bobs in the shot
THICKNESS = 0.16           # how thick the drawing is (the character is 2.0 tall)
ENGINE = "BLENDER_EEVEE"   # "BLENDER_EEVEE" (fast) or "CYCLES" (slower, more physical light)
SAMPLES = 32               # light "tries" per pixel: more = smoother and slower
SEED = 7                   # Cycles' random numbers start here, so the same settings give the same picture
RESOLUTION = (1920, 1080)  # width, height in pixels
SECONDS = 4.0              # how long the shot is
FPS = 30                   # frames per second
# ------------------------------------------------

LAG_PARTS = ("antenna", "tail", "stem", "arm")     # parts (by the id of their group in the SVG) that trail behind
ARM_SIGN = 1                                # +1 or -1: which way a positive lift turns (fixed by the drawing)
ARM_SIDE = "right"                          # which arm waves at the end
CAMERA_DOLLY = 0.06                         # the camera also creeps in this fraction of the way


def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u) if EASE else u        # "slow in, slow out"


def between(t, a, b):
    return 0.0 if b <= a else min(max((t - a) / (b - a), 0.0), 1.0)


def lerp(a, b, u):
    return a + (b - a) * u


# ---------- the hop: where is the body at second t? ----------
def hop_pose(t):
    """Returns (lift, sy): how high it is, and how stretched (above 1) or squashed (below 1)."""
    k = SECONDS / 4.0                       # the timing below is for a 4 second shot; other lengths scale it
    crouch, release, launch, land, settle = 0.55 * k, 1.00 * k, 1.10 * k, 1.95 * k, 3.00 * k
    lift, sy = 0.0, 1.0
    if t < release:                         # 1. anticipation: sink down slowly
        sy = lerp(1.0, 1.0 - SQUASH, smooth(between(t, crouch, release)))
    elif t < launch:                        # 2. spring up: stretch as it takes off
        sy = lerp(1.0 - SQUASH, 1.0 + 0.5 * SQUASH, smooth(between(t, release, launch)))
    elif t < land:                          # 3. the arc (a parabola), stretch fading as it rises
        u = between(t, launch, land)
        lift = HOP_HEIGHT * 4 * u * (1 - u)
        sy = 1.0 + 0.5 * SQUASH * (1 - u) ** 2 + 0.2 * SQUASH * u ** 3
    else:                                   # 4. land: squash, then a shrinking wobble to rest
        u = between(t, land, settle)
        w = math.exp(-4 * u) * math.cos(2 * math.pi * 1.5 * u)
        air_end = 1.0 + 0.2 * SQUASH
        sy = lerp(air_end, 1.0 - 0.8 * SQUASH * w, smooth(between(u, 0, 0.06)))
        if u >= 1:
            sy = 1.0
    return lift, sy


def float_pose(t):
    """A slow bob: rises and sinks FLOAT_BOBS times (back on the floor at both ends), breathing a little."""
    phase = 2 * math.pi * FLOAT_BOBS * t / SECONDS
    lift = FLOAT_HEIGHT * (1 - math.cos(phase)) / 2
    sy = 1.0 + 0.03 * math.sin(phase + math.pi / 2) * (SQUASH / 0.28)
    return lift, sy


def arm_pose(t, side):
    """Degrees the arm is lifted at second t: 0 = hanging. Up with the take-off, high at the top of the arc,
    tucked back down on landing, then (ARM_WAVE) one arm lifts part way and waves a little."""
    k = SECONDS / 4.0
    release, launch, land, settle = 1.00 * k, 1.10 * k, 1.95 * k, 3.00 * k
    apex = (launch + land) / 2
    up = smooth(between(t, release + 0.05 * k, apex))              # lifting: starts as the body springs up
    down = smooth(between(t, land - 0.1 * k, land + 0.35 * k))     # tuck: finishes just after touchdown
    a = ARM_RAISE * up * (1 - down)
    if MOVE == "hop" and t < release:                              # a tiny dip with the crouch
        a = -0.1 * ARM_RAISE * smooth(between(t, 0.55 * k, release))
    elif MOVE == "hop" and t > release and a < 0.0:
        a = 0.0
    if ARM_WAVE and MOVE == "hop" and side == ARM_SIDE:
        w = smooth(between(t, 2.55 * k, 3.0 * k)) * (1 - smooth(between(t, 3.6 * k, 3.95 * k)))
        a += w * (0.55 * ARM_RAISE + 0.12 * ARM_RAISE * math.sin(2 * math.pi * 3.0 * (t - 3.0 * k)))
    if MOVE == "float":                                            # floating: a gentle drift up and down
        a = 0.25 * ARM_RAISE * (1 - math.cos(2 * math.pi * FLOAT_BOBS * t / SECONDS)) / 2
    return a


def tongue_pose(t):
    """(how far out 0..1, wiggle in degrees, how open the mouth is 0..1) at second t; 0.6 s in all.
    The mouth opens first, the tongue slides out of the dark, wiggles, then SNAPS back in
    (much faster than it came out), and the mouth closes just after."""
    u = (t - TONGUE_AT) / 0.6
    if u < 0 or u > 1:
        return 0.0, 0.0, 0.0
    out = ease_in_out(between(u, 0.08, 0.38)) * (1 - between(u, 0.80, 0.86) ** 2)    # slow out, a snap in
    wiggle = 14 * math.sin(2 * math.pi * 2.5 * between(u, 0.38, 0.80)) * out
    mouth = ease_in_out(between(u, 0.0, 0.12)) * (1 - ease_in_out(between(u, 0.88, 1.0)))
    return out, wiggle, mouth


def ease_in_out(u):
    return u * u * (3 - 2 * u)


def pose(t):
    return float_pose(t) if MOVE == "float" else hop_pose(t)


def head_speed(t, head_height, step):
    """How fast the top of the body moves up (it is lift plus the stretch of the body)."""
    def top(x):
        lift, sy = pose(x)
        return lift + sy * head_height
    return (top(t + step) - top(t - step)) / (2 * step)


# ---------- put the scene in the pose for one frame ----------
def build_tongue(rig):
    """A small curly tapered tube, all green, hung from the mouth (the mouth's own spot is read from the drawing)."""
    import re
    lo, hi = [1e9] * 3, [-1e9] * 3
    for o in rig["objects"]:
        if o.name.startswith("skin_") or re.sub(r"\.\d{3}$", "", o.name).split("_")[4] != "mouth":
            continue
        for v in o.data.vertices:
            for a in range(3):
                x = v.co[a] + o.location[a]
                lo[a], hi[a] = min(lo[a], x), max(hi[a], x)
    if lo[0] > hi[0]:
        print("  (no mouth in this drawing: no tongue)")
        return None, None
    mw = hi[0] - lo[0]                                   # the mouth's width: everything is sized from it
    L = TONGUE_LENGTH * mw
    pivot = bpy.data.objects.new("TonguePivot", None)
    bpy.context.scene.collection.objects.link(pivot)
    pivot.parent = rig["upright"]
    pivot.location = ((lo[0] + hi[0]) / 2, lo[1] + 0.35 * (hi[1] - lo[1]), hi[2])      # lower lip, on the face's front
    curve = bpy.data.curves.new("tongue", "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution, curve.use_fill_caps = "3D", 1.0, 6, True
    sp = curve.splines.new("BEZIER")
    sp.bezier_points.add(3)
    # out and down, then the tip curls back up: (x, y, z) in the drawing's own directions (y up, z toward you)
    way = [(0, 0.0, 0.0, 0.085), (0, -0.30, 0.38, 0.080), (0, -0.78, 0.58, 0.062), (0, -1.0, 0.30, 0.040)]
    for p, (x, y, z, r) in zip(sp.bezier_points, way):
        p.co = (x * L, y * L, z * L + r * mw * 0.25)
        p.radius = r * mw * 1.25
        p.handle_left_type = p.handle_right_type = "AUTO"
    tube = bpy.data.objects.new("Tongue", curve)
    bpy.context.scene.collection.objects.link(tube)
    tube.parent = pivot
    tube.scale = (1.7, 1.0, 1.0)                         # wide and flat, like a real tongue, not a straw
    curve.materials.append(tongue_material(TONGUE_COLOR.lstrip("#")))
    pivot.scale = (1e-4,) * 3
    # the open mouth: a flat dark oval over the drawn mouth, which grows as the blep starts
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=16, radius=1.0)
    hole = bpy.context.active_object
    hole.name = "MouthOpen"
    hole.data.materials.append(base.material_for("1E1B18", matte=True))
    hole.parent = rig["upright"]
    hole.location = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2] + 0.004 * mw)
    hole["full"] = (0.40 * mw * MOUTH_OPEN, 0.30 * mw * MOUTH_OPEN, 0.01 * mw)
    hole.scale = (1e-4,) * 3
    pivot.location = (pivot.location[0], hole.location[1] - 0.08 * mw, hi[2])     # the tongue starts inside the dark
    return pivot, hole


def tongue_material(color_hex):
    """The tongue's own paint: two close greens in small blotches, tiny bumps, and a soft wet sheen."""
    mat, bsdf = base.paint("tongue_" + color_hex, roughness=0.32)
    nt = mat.node_tree
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 28.0
    noise.inputs["Detail"].default_value = 2.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.42, 0.62
    ramp.color_ramp.elements[0].color = base.hex_to_linear(base.shade_hex(color_hex, 0.78))
    ramp.color_ramp.elements[1].color = base.hex_to_linear(color_hex)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_poser(rig, fps):
    size = rig["size"]
    head_height = size.y * 0.8
    step = 1.0 / fps
    samples = [i * SECONDS / 400 for i in range(401)]
    fastest = max(abs(head_speed(x, head_height, step)) for x in samples) or 1.0
    cam, cam_rig, dist = rig["cam"], rig["cam_rig"], rig["cam_dist"]
    sides = {"left": 1.0, "right": -1.0}

    tongue, hole = build_tongue(rig) if (TONGUE and MOVE == "hop") else (None, None)

    def set_frame(scene, depsgraph=None):
        t = (scene.frame_current - 1) / fps
        if tongue is not None:
            out, wig, mouth = tongue_pose(t)
            s = max(out, 1e-4)
            tongue.scale = (s, s, s)
            tongue.rotation_euler.z = math.radians(wig)
            fx, fy, fz = hole["full"]
            m = max(mouth, 1e-4)
            hole.scale = (fx * (0.6 + 0.4 * m), fy * m, fz) if mouth > 0 else (1e-4,) * 3
        lift, sy = pose(t)
        sx = sy ** -0.5                           # taller = thinner, shorter = wider (about the same volume)
        rig["hop"].location.z = lift
        rig["hop"].scale = (sx, sx, sy)
        if MOVE == "float":                       # a gentle sway, too
            rig["spin"].rotation_euler.z = math.radians(9) * math.sin(2 * math.pi * FLOAT_BOBS * t / SECONDS)
        for part, pivot in rig["pivots"].items():     # the trailing parts: the same motion, a moment late
            if part.startswith("arm"):
                side = "right" if part.endswith("right") else "left"
                pivot.rotation_euler.z = math.radians(ARM_SIGN * arm_pose(t - ARM_LAG * (1.15 if side == "right" else 1.0), side))
                continue
            if ANTENNA_LAG <= 0:
                pivot.rotation_euler.z = 0
                continue
            late = ANTENNA_LAG * (1.25 if part.endswith("right") else 1.0)
            speed = max(-1.0, min(1.0, head_speed(t - late, head_height, step) / fastest))
            side = next((v for key, v in sides.items() if part.endswith(key)), -1.0)
            pivot.rotation_euler.z = math.radians(ANTENNA_SWING) * speed * side
        p = smooth(t / SECONDS)                   # the camera: drift round a few degrees, creep in a little
        cam_rig.rotation_euler.z = math.radians(CAMERA_MOVE) * (p - 0.5)
        cam.location.y = -dist * (1 - CAMERA_DOLLY * p * (1 if CAMERA_MOVE else 0))

    return set_frame


def main():
    global TONGUE, TONGUE_AT, TONGUE_LENGTH, ARM_RAISE, ARM_WAVE, ARM_LAG, MOVE, HOP_HEIGHT, SQUASH, ANTENNA_LAG, ANTENNA_SWING, CAMERA_MOVE, SECONDS, FLOAT_HEIGHT, FLOAT_BOBS
    extra = {"move": MOVE, "hop_height": HOP_HEIGHT, "squash": SQUASH, "antenna_lag": ANTENNA_LAG,
             "antenna_swing": ANTENNA_SWING, "camera_move": CAMERA_MOVE, "thickness": THICKNESS,
             "seed": SEED, "at": 0.0, "arm_raise": float(ARM_RAISE), "tongue": TONGUE, "tongue_at": TONGUE_AT, "tongue_length": TONGUE_LENGTH, "arm_wave": ARM_WAVE, "arm_lag": ARM_LAG, "float_height": FLOAT_HEIGHT, "float_bobs": FLOAT_BOBS}
    opt = base.read_options({**{"seconds": SECONDS, "fps": FPS, "engine": ENGINE, "samples": SAMPLES,
                                "res": RESOLUTION, "out": os.path.join(HERE, "out/hop.mp4")}, **extra})
    # command-line options replace the settings above (turntable.py reads its settings the same way)
    MOVE, HOP_HEIGHT, SQUASH = opt["move"], opt["hop_height"], opt["squash"]
    ANTENNA_LAG, ANTENNA_SWING, CAMERA_MOVE = opt["antenna_lag"], opt["antenna_swing"], opt["camera_move"]
    SECONDS, FLOAT_HEIGHT, FLOAT_BOBS = opt["seconds"], opt["float_height"], opt["float_bobs"]
    TONGUE, TONGUE_AT, TONGUE_LENGTH = opt["tongue"], opt["tongue_at"], opt["tongue_length"]
    ARM_RAISE, ARM_WAVE, ARM_LAG = opt["arm_raise"], opt["arm_wave"], opt["arm_lag"]
    base.THICKNESS, base.SEED = opt["thickness"], opt["seed"]

    rise = (FLOAT_HEIGHT if MOVE == "float" else HOP_HEIGHT) + 0.15       # room above the character for the move
    rig = base.prepare(opt, LAG_PARTS, rise)
    set_frame = make_poser(rig, opt["fps"])
    frames = int(round(SECONDS * opt["fps"]))
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, frames
    bpy.app.handlers.frame_change_pre.append(set_frame)       # Blender calls this before every frame it renders

    if opt["still"]:
        scene.frame_set(1 + int(round(opt["at"] * opt["fps"])))
        set_frame(scene)
        base.render_still(opt)
        return
    base.render_and_join(opt, frames)


main()
