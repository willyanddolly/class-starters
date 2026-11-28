"""Every knob in one place. Change one, run it again."""
# ---- the ink (lesson 1)
DRAWING = "stand"            # which drawing in drawings/ to use for a still (no .jpg)
INK = "light"                # "light": light pen on dark paper. "dark": dark pen on light paper
BLUR = 30                    # how blurry the copy is that we take away (bigger: keeps fatter lines)
THRESHOLD = 17               # percent. Higher keeps less: raise it if the paper shows
SPECKS = 60                  # anything smaller than this many dots is thrown away
# ---- the fill (lesson 2)
GAP = 14                     # how far the lines grow to close gaps. Too small: the color leaks out. Too big: corners fill in
WINDOWS = []                 # holes in the color, as (left, top, right, bottom) in percent of the drawing: [(40, 30, 55, 60)]
# ---- the world (lesson 3)
WORDS = "draw something and show it to somebody "
LINE = "#FFFFFF"             # the line before anyone has seen it
COLOR = "#FF8A1F"            # the line and the fill after
CITY = ["#19E3FF", "#FF2FB4", "#8A5BFF", "#19E3FF", "#FF8A1F"]
CITY_LIGHT = 1.0             # turn the city down if you don't look at the drawing first
GLOW = 0.8                   # 0: none
# ---- the hop (lesson 5)
POSES = ("stand", "air", "land")
SECONDS = 4.0
LIT_AT = 1.6                 # when it hops, and lights up (lesson 4)
RES, PREVIEW_RES = (1920, 1080), (640, 360)
FPS = 24                     # drawn on twos: a new picture every 2nd frame
