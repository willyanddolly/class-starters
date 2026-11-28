"""Every knob for the pencil kit lives here. Change one number, run render.py again, look.

Pixel sizes below are for a 1920x1080 picture. At --preview (960x540) they shrink to match,
so a preview looks like a small version of the final, not a different drawing.
"""

# ---- picture and time ----------------------------------------------------------------
RES = (1920, 1080)          # final size in pixels (width, height)
PREVIEW_RES = (960, 540)    # used when you add --preview (about 4x quicker)
FPS = 24                    # frames per second of the finished video
SECONDS = 10                # length of the clip
FRAMES = FPS * SECONDS      # (don't change) total frames

# ---- "on twos" -----------------------------------------------------------------------
# Hand-drawn animation usually draws a NEW picture every 2nd frame and holds it for 2.
# That is what gives pencil its "boiling" look, and it halves the render time.
ON_TWOS = True              # True = new drawing every 2nd frame; False = every frame ("on ones")
SHOT_ON_ONES = False        # set True for THIS shot only, when something moves fast (see README)
# (render.py --ones does the same thing for one run, without editing this file)
# On ones, should the wobble still change only every 2nd frame? True keeps the line breathing at the
# same speed as your shots on twos (what our film does); False makes it shimmer twice as fast.
BOIL_ON_TWOS = True

# ---- the pencil line -----------------------------------------------------------------
LINE_THICKNESS = 3.5          # how thick Blender's Line Art draws the outline (bigger = bolder)
LINE_CREASE_DEG = 35        # edges sharper than this angle get a line (smaller = more lines)
GRAPHITE = (0.24, 0.235, 0.23)   # pencil color (red, green, blue, 0..1): warm grey
LINE_GRAIN = 0.25           # 0 = solid line, 1 = very speckled (graphite catching on paper)
LINE_VARY = 1.0             # 0 = every line the same weight; 1 = heavier and lighter patches
FAR_FADE = 0.6              # lines high in the picture (far away) get this much of full strength
SMUDGE_PX = 5               # how far graphite smears next to a line
SMUDGE_OPACITY = 0.18       # 0 = no smudge

# ---- boil: how the line wobbles from drawing to drawing --------------------------------
BOIL_AMOUNT_PX = 2.6        # how far the line wanders (0 = a perfectly steady line)
BOIL_SCALE_PX = 45          # size of the slow waves in that wander
BOIL_FINE_PX = 0.9          # a small fast tremble on top

# ---- hatching: the shaded parts --------------------------------------------------------
HATCH_STRENGTH = 0.45       # how dark the strokes are (0 = no hatching)
HATCH_ANGLE_DEG = 52        # direction of the strokes
HATCH_SPACING_PX = 11       # gap between strokes (bigger = airier)
HATCH_THRESHOLD = 0.16      # only areas this much darker than the table get hatched
HATCH_JITTER_PX = 3         # strokes slide a little between drawings

# ---- paper -----------------------------------------------------------------------------
PAPER = (0.957, 0.925, 0.855)   # paper tone (warm off-white); (1, 1, 1) is plain white
PAPER_TEXTURE = 1.0         # 0 = flat color, 1 = normal tooth, 2 = rough
PAPER_SEED = 7              # change it for a different sheet of paper

# ---- the 3D scene (read by scene.py) ---------------------------------------------------
CAMERA_ELEVATION_DEG = 40   # how far above the table the camera looks down (35-45 works)
CAMERA_DISTANCE = (5.4, 4.4)    # camera distance at the start and the end: the slow push-in
CAMERA_DRIFT_DEG = (-7, 7)  # sideways swing around the table, start and end
LENS_MM = 50                # 35 = wider, 85 = tighter
LIGHT_DIRECTION = (0.5, 0.6, -0.62)   # where the "sun" is, for the shade pass (shadows fall away from it)
SHADOW_STRENGTH = 0.7       # 0..1, how dark the shadows are in the shade pass

# ---- class 2, "Two Worlds": the clean look (render.py --look clean) ----------------------
# A color for each thing, by the start of its name in scene.py (red, green, blue, 0..1).
COLORS = {
    "table": (0.89, 0.74, 0.52),
    "paper": (0.97, 0.97, 0.95),
    "mug": (0.85, 0.27, 0.22),          # the mug and its handle
    "forearm": (0.25, 0.47, 0.70),      # a sleeve
    "": (0.66, 0.45, 0.33),             # everything else: the hand
}
CLEAN_LINE = (0.07, 0.10, 0.17)     # outline color of the clean world
CLEAN_SHADOW = 0.35                 # 0 = no shadow, 1 = very dark
CLEAN_SHADOW_BLUR_PX = 4            # softer edge = bigger number

# ---- the wipe (--look wipe) --------------------------------------------------------------
WIPE_START = 2.0                    # seconds into the clip
WIPE_SECONDS = 4.0                  # how long the eraser works
WIPE_STOP = 0.0                     # where the edge stops: 0 = wipe everything, 0.5 = stop halfway across
WIPE_ONLY = ""                      # "" = the whole picture; "mug" or "paper" = only that thing turns clean
ERASER_PINK = (0.98, 0.60, 0.68)
ERASER_BAND = (0.90, 0.42, 0.52)
ERASER_BULGE_PX = 130               # how far the clean world leads where the eraser is rubbing
ERASER_CRUMBS = 90

# ---- color that stays (--look keep) ------------------------------------------------------
KEEP = "mug"                        # the thing that keeps its color (the start of its name in scene.py)

# ---- two worlds on one screen (--look split) ---------------------------------------------
SPLIT_AT = 0.46                     # where the line sits: 0.5 = the middle (which cuts our mug in two)
SPLIT_LINE_PX = 6                   # how thick it is (0 = none)

# ---- speed -----------------------------------------------------------------------------
BLENDERS = 2                # how many Blenders run at once (1 if memory is tight)
WORKERS = 4                 # how many drawings the post makes at once (lower it if memory is tight)


def use_twos(ones_flag=False):
    """True when this run should draw on twos."""
    return ON_TWOS and not SHOT_ON_ONES and not ones_flag
