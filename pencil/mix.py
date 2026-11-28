"""mix.py: the clean look, and four ways to put two worlds in one picture (class 2, "Two Worlds").

Everything starts from pictures of the SAME scene and the SAME camera, so they line up exactly:
    pencil  : post.make_drawing() (class 1)
    clean   : flat colors, one dark outline, a soft shadow
and a MASK decides which one you see at every dot: 0 (black) = pencil, 1 (white) = clean.
    wipe    : the mask's edge moves, and an eraser is drawn on it
    keep    : the mask is one thing in the scene, and it doesn't move (your color that stays)
    split   : the mask is one side of the picture
Run render.py to use this file; you rarely call it yourself.
"""
import math
import numpy as np
import post
import settings as S


def rgb(c): return np.array(c, np.float32)[None, None, :]

def smooth(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


# ---- the clean look -------------------------------------------------------------------
def make_clean(color_path, lines_path, shade_path, noshadow_path):
    """Flat color x soft shadow, with a steady dark outline. No paper, no wobble."""
    img = post.read_rgb(color_path)
    # The same light drawn with and without shadows: dividing one by the other leaves ONLY the cast shadow.
    # (Nothing here compares against the whole picture, so an empty background can't turn everything gray.)
    lit = np.maximum(post.read_gray(noshadow_path), 0.03)
    shadow = np.clip(post.read_gray(shade_path) / lit, 0, 1)
    shadow = post.box_blur(shadow, post.px(S.CLEAN_SHADOW_BLUR_PX))
    img = img * (1 - S.CLEAN_SHADOW * (1 - shadow))[..., None]
    line = np.clip((1 - post.read_gray(lines_path)) * 1.3, 0, 1)[..., None]
    return img * (1 - line) + rgb(S.CLEAN_LINE) * line


# ---- the masks ------------------------------------------------------------------------
def grow(mask, n):
    """Make a mask a little bigger: the pencil outline wobbles past the edge of the clean one."""
    return np.clip(post.box_blur(mask, post.px(n)) * 4, 0, 1)

def on_paper(clean, thing_path, lines_path):
    """Cut one thing out of the clean picture and lay it on paper, outline and all, so no table color shows round its edge."""
    raw = post.read_gray(thing_path)[..., None]
    line = np.clip((1 - post.read_gray(lines_path)) * 1.3, 0, 1)[..., None]
    return clean * raw + (post.paper() * (1 - line) + rgb(S.CLEAN_LINE) * line) * (1 - raw)

def wipe_edge(t, idx):
    """The x of the wipe's edge on every row at time t. Clean is to its right; it travels right to left."""
    x = min(1.0, max(0.0, (t - S.WIPE_START) / S.WIPE_SECONDS))
    go = 0.5 * x + 0.5 * smooth(x)                                  # nearly steady, eased at both ends
    begin = post.W * 1.12
    stop = post.W * S.WIPE_STOP if S.WIPE_STOP > 0 else -post.W * 0.3
    y = np.arange(post.H, dtype=np.float32)
    settle = 1 - smooth((t - S.WIPE_START - S.WIPE_SECONDS + 0.7) / 0.7)    # the bulge flattens as it finishes
    bulge = settle * post.px(S.ERASER_BULGE_PX) * np.exp(-((y - eraser_y(t)) / post.px(230)) ** 2)
    jag = post.px(6) * post.value_noise(4000 + idx, 28)[:, 0]
    return begin + (stop - begin) * go - bulge + jag

def wipe_mask(t, idx):
    if t < S.WIPE_START: return np.zeros((post.H, post.W), np.float32)
    xx = np.arange(post.W, dtype=np.float32)[None, :]
    return np.clip(xx - wipe_edge(t, idx)[:, None] + 0.5, 0, 1)

def split_mask():
    xx = np.arange(post.W, dtype=np.float32)[None, :]
    return np.repeat((xx >= post.W * S.SPLIT_AT).astype(np.float32), post.H, axis=0)


# ---- the eraser -----------------------------------------------------------------------
def eraser_y(t):
    """The eraser zig-zags up and down the picture while it works."""
    t = min(t, S.WIPE_START + S.WIPE_SECONDS)
    return post.H / 2 + post.H * 0.34 * math.sin(2 * math.pi * (t - S.WIPE_START) * 0.8 + 0.6)

def draw_eraser(img, t):
    """A flat pink block, rubbing back and forth on the wipe's edge, then lifted off the top when it's done."""
    end = S.WIPE_START + S.WIPE_SECONDS
    if t < S.WIPE_START or t > end + 0.8: return
    lift = smooth((t - end) / 0.8) * post.H * 1.3
    cy = eraser_y(t)
    rub = 2 * math.pi * 3.0 * (min(t, end) - S.WIPE_START)
    edge = wipe_edge(min(t, end), 0)
    cx = float(edge[int(min(post.H - 1, max(0, cy)))]) + post.px(70) * math.sin(rub)
    cy -= lift
    ang = math.radians(16 + 7 * math.sin(rub + 1.2))
    hw, hh, rr = post.px(115), post.px(62), post.px(18)
    yy, xx = np.mgrid[0:post.H, 0:post.W].astype(np.float32)
    lx = (xx - cx) * math.cos(ang) + (yy - cy) * math.sin(ang)
    ly = -(xx - cx) * math.sin(ang) + (yy - cy) * math.cos(ang)
    qx, qy = np.abs(lx) - (hw - rr), np.abs(ly) - (hh - rr)
    dist = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rr   # <0 inside
    inside = np.clip(0.5 - dist, 0, 1)[..., None]
    outline = np.clip(dist + post.px(5), 0, 1)[..., None]
    body = np.where((lx > hw * 0.35)[..., None], rgb(S.ERASER_BAND), rgb(S.ERASER_PINK))
    col = body * (1 - outline) + rgb(S.CLEAN_LINE) * outline
    img[:] = img * (1 - inside) + col * inside

def draw_crumbs(img, t):
    """Little crumbs left on the pencil side; they drop away as the eraser passes."""
    end = S.WIPE_START + S.WIPE_SECONDS
    if t < S.WIPE_START or t > end + 0.8: return
    rng = np.random.default_rng(77)
    for _ in range(S.ERASER_CRUMBS):
        born = S.WIPE_START + S.WIPE_SECONDS * rng.uniform(0.02, 0.95)
        oy, ox, r, dx = rng.uniform(-70, 70), rng.uniform(40, 150), rng.uniform(3, 7), rng.uniform(-25, 25)
        if t < born: continue
        y0 = eraser_y(born)
        x = float(wipe_edge(born, 0)[int(min(post.H - 1, max(0, y0)))]) - post.px(ox) + post.px(dx) * (t - born)
        y = y0 + post.px(oy) + post.px(300) * (t - born) ** 2
        r = post.px(r)
        a, b, c, d = int(max(0, x - r - 2)), int(min(post.W, x + r + 3)), int(max(0, y - r - 2)), int(min(post.H, y + r + 3))
        if a >= b or c >= d: continue
        yy, xx = np.mgrid[c:d, a:b].astype(np.float32)
        k = np.clip(r + 0.5 - np.hypot(xx - x, yy - y), 0, 1)[..., None]
        img[c:d, a:b] = img[c:d, a:b] * (1 - k) + rgb(S.ERASER_BAND) * k


# ---- put two worlds together ----------------------------------------------------------
def make_mask(look, t, idx, thing_path=None):
    """0 = pencil, 1 = clean, for every dot."""
    if look == "keep": return grow(post.read_gray(thing_path), 5)
    if look == "split": return split_mask()
    m = wipe_mask(t, idx)
    return m * grow(post.read_gray(thing_path), 5) if thing_path else m     # WIPE_ONLY: one thing turns clean

def mix(look, pencil, clean, mask, t):
    m = mask[..., None]
    img = pencil * (1 - m) + clean * m
    if look == "wipe":
        draw_crumbs(img, t)
        draw_eraser(img, t)
    elif look == "split" and S.SPLIT_LINE_PX:
        w = max(1, int(round(post.px(S.SPLIT_LINE_PX)))); x = int(post.W * S.SPLIT_AT)
        img[:, max(0, x - w // 2):x - w // 2 + w] = S.CLEAN_LINE
    return img
