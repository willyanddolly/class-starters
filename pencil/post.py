"""post.py: turns the two Blender passes into a pencil drawing. Needs Python 3, numpy and ffmpeg.

You give it two pictures of the same moment:
    lines pass : black outlines on white         (from Blender's Line Art)
    shade pass : grey shadows on a lighter table (from Blender's Workbench)
and it builds, in this order:
    1. PAPER    - an off-white sheet with a soft, bumpy texture
    2. HATCHING - diagonal pencil strokes wherever the shade pass is darker than the table
    3. LINE     - the outline, wobbled ("boiled"), speckled like graphite, heavier in some places
Every picture here is a numpy array of numbers: height x width x 3 (red, green, blue), each 0..1.
Run render.py to use this file; you rarely call it yourself.
"""
import math, os, subprocess
import numpy as np
import settings as S

W, H = S.RES          # the size we are working at; render.py calls configure() to change it
K = 1.0               # W / 1920: scales every "px" setting so a preview looks like a small final


def configure(w, h):
    """Set the picture size. All pixel settings from settings.py scale with it."""
    global W, H, K, _paper, _grain
    W, H, K = w, h, w / 1920
    _paper = _grain = None


# ---- small tools --------------------------------------------------------------------------
def px(n):
    """A setting in 1920-wide pixels, converted to this picture's pixels."""
    return n * K

def value_noise(seed, cell):
    """A smooth random wobbly field, values about -1..1, with blobs roughly `cell` pixels across.
    Same seed = same field every time, which is how a "random" paper stays the same paper."""
    cell = max(1, int(round(cell * K)))
    rng = np.random.default_rng(seed)
    g = rng.uniform(-1, 1, (H // cell + 3, W // cell + 3)).astype(np.float32)   # random values on a coarse grid
    y = np.arange(H, dtype=np.float32) / cell; x = np.arange(W, dtype=np.float32) / cell
    y0 = y.astype(int); x0 = x.astype(int)
    fy = y - y0; fx = x - x0
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)                     # ease between grid points
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    top = a + (b - a) * fx[None, :]; bottom = c + (d - c) * fx[None, :]
    return top + (bottom - top) * fy[:, None]

def box_blur(a, r):
    """Average every pixel with its neighbours r pixels around (a cheap blur)."""
    r = max(1, int(round(r)))
    k = 2 * r + 1
    for ax in (0, 1):
        pad = [(r + 1, r) if i == ax else (0, 0) for i in range(2)]
        c = np.cumsum(np.pad(a, pad, mode="edge"), axis=ax)
        a = (np.take(c, np.arange(k, c.shape[ax]), axis=ax) - np.take(c, np.arange(0, c.shape[ax] - k), axis=ax)) / k
    return a

def warp(a, dx, dy):
    """Move each pixel by (dx, dy): sample the picture from a slightly different place."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sx = np.clip(xx + dx, 0, W - 1.001); sy = np.clip(yy + dy, 0, H - 1.001)
    x0 = sx.astype(int); y0 = sy.astype(int); fx = sx - x0; fy = sy - y0
    return (a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x0 + 1] * fx * (1 - fy)
            + a[y0 + 1, x0] * (1 - fx) * fy + a[y0 + 1, x0 + 1] * fx * fy)

def read_gray(path):
    """Read a PNG as numbers 0..1, black..white (ffmpeg does the decoding)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W).astype(np.float32) / 255

def read_rgb(path):
    """Read a PNG in color: height x width x 3, each 0..1."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255

def to_bytes(img):
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()

def write_png(path, img):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-i", "-",
                    "-frames:v", "1", path], input=to_bytes(img), check=True)


# ---- 1. paper -----------------------------------------------------------------------------
_paper = None
def paper():
    """Off-white paper: the PAPER color, with big soft patches, small bumps and fine tooth added on top."""
    global _paper
    if _paper is None:
        s = S.PAPER_SEED
        n = (0.015 * value_noise(s, 400) + 0.012 * value_noise(s + 1, 90)
             + 0.02 * value_noise(s + 2, 16) + 0.03 * value_noise(s + 3, 3)) * S.PAPER_TEXTURE
        _paper = np.clip(np.array(S.PAPER, np.float32)[None, None, :] * (1 + n)[..., None], 0, 1).astype(np.float32)
    return _paper

_grain = None
def grain():
    """Fine speckle (0..1) that graphite 'catches' on: lines get gaps where this is low."""
    global _grain
    if _grain is None:
        _grain = np.clip(0.5 + 0.5 * value_noise(99, 2), 0, 1)
    return _grain


# ---- 2. hatching --------------------------------------------------------------------------
def darkness(shade_path):
    """0 = as bright as the table, 1 = deep shadow. The table is most of the picture, so its brightness is the median."""
    s = read_gray(shade_path)
    return np.clip((float(np.median(s)) - s) / 0.3, 0, 1)

def hatching(dark, idx):
    """Diagonal strokes, thicker where it is darker. `idx` is the drawing number: each drawing slides the strokes a little."""
    d = np.clip((dark * 0.3 - S.HATCH_THRESHOLD) / 0.2, 0, 1)         # how much hatching is wanted here, 0..1
    d = box_blur(d, px(3))
    ang = math.radians(S.HATCH_ANGLE_DEG)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    shift = px((idx * 5.3) % S.HATCH_SPACING_PX) + px(S.HATCH_JITTER_PX) * 0.3 * value_noise(3000 + idx, 60)
    along = (xx * math.cos(ang) + yy * math.sin(ang) + shift + px(1.2) * value_noise(2000 + idx, 80))
    period = px(S.HATCH_SPACING_PX)
    u = (along % period) / period                                      # 0..1 across one stroke gap
    width = np.clip(d * 0.6, 0, 0.55)                                  # darker = wider stroke
    stroke = np.clip((width - u) * period / px(1.5), 0, 1)             # 1 inside a stroke, soft edge
    return stroke * (d > 0.04)


# ---- 3. the boiled graphite line ----------------------------------------------------------
def boil(idx):
    """How far to move each pixel for drawing number idx. The same idx always gives the same wobble."""
    amp = px(S.BOIL_AMOUNT_PX)
    dx = amp * value_noise(1000 + idx * 4, S.BOIL_SCALE_PX) + px(S.BOIL_FINE_PX) * value_noise(1001 + idx * 4, 9)
    dy = amp * value_noise(1002 + idx * 4, S.BOIL_SCALE_PX) + px(S.BOIL_FINE_PX) * value_noise(1003 + idx * 4, 9)
    return dx, dy

def line_strength(lines_path, idx):
    """0..1 'how much graphite' at every pixel."""
    a = 1 - read_gray(lines_path)                       # the lines pass is black on white
    a = warp(a, *boil(idx))                             # wobble it
    a = box_blur(a, 1)                                  # soften the hard computer edge
    down = (np.arange(H, dtype=np.float32) / H)[:, None]            # 0 at the top, 1 at the bottom
    threshold = 0.15 - 0.07 * S.LINE_VARY * value_noise(5, 70)       # blotchy: some places draw more easily
    a = np.clip((a - np.clip(threshold, 0.03, 0.5)) * 3.0, 0, 1)
    pressure = 1 + 0.22 * S.LINE_VARY * value_noise(6, 25)          # press harder here, lighter there
    far = S.FAR_FADE + (1 - S.FAR_FADE) * np.clip(down * 1.5, 0, 1) # lines nearer the top (farther away) are fainter
    a = np.clip(a * pressure * far, 0, 1)
    return a * (1 - S.LINE_GRAIN * (1 - grain()))       # speckle: graphite skips the paper's tooth


# ---- put it together ----------------------------------------------------------------------
def make_drawing(lines_path, shade_path, idx, with_hatch=True, with_lines=True):
    """One finished picture (height x width x 3, 0..1). idx = the drawing number (changes the wobble)."""
    img = paper().copy()
    graphite = np.array(S.GRAPHITE, np.float32)[None, None, :]
    if with_hatch:
        h = S.HATCH_STRENGTH * hatching(darkness(shade_path), idx)
        img *= 1 - h[..., None] * (1 - graphite)                      # darken the paper where a stroke lies
    if with_lines:
        la = line_strength(lines_path, idx)
        smear = np.roll(box_blur(la, px(S.SMUDGE_PX)), (3, 4), axis=(0, 1)) * S.SMUDGE_OPACITY
        img *= 1 - smear[..., None] * (1 - graphite) * 0.7            # a faint smudge beside the line
        img *= 1 - la[..., None] * (1 - graphite)                     # the line itself
    return img

def encode_video(path, fps):
    """Start ffmpeg waiting for raw frames on its stdin; write bytes to .stdin, then close() and wait()."""
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                             "-movflags", "+faststart", path], stdin=subprocess.PIPE)
