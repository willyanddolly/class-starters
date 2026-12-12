---
name: check-3d
description: The checks that caught our real 3D mistakes, and the kit's MISTAKE switches that show each one on purpose. Use before any long recording, after any change to a scene, and when something "looks off".
license: MIT
metadata:
  kit: class-starters
  version: "1.0.0"
---

# Check a 3D scene

Take stills (`--still`), at the start, the middle and the end of every camera move, and look at each one.

| Look for | Why it happens | Fix | See it on purpose |
|---|---|---|---|
| A black screen | No light, or the camera inside a model | Add light; move the camera | `MISTAKE = "nolight"` in `check.js` |
| Dark, muddy colors, no outline | The shading ramp darkened everything | Compare a still with the drawing's colors side by side | `"soft"` |
| Shadows like black holes | Nothing lights the shadow side | A soft fill (ambient) light | `"nofill"` |
| Flicker where two things touch | Two surfaces in the same plane (z-fighting) | Move one a little in front | `MISTAKE = "wall"` in `onemore.js` |
| Feet or wheels through the floor | The lowest point is under the floor | Stand everything on the floor | `"sunk"` |
| A face hidden behind a prop | Props placed by their own look | Check every face in every shot | `"hidden"`, `"behind"` |
| Old props still peeking out | The new one popped up in front of the old one | Hide or remove the old one | `"leftover"` |
| The camera dives through the set | Its path goes through a wall or roof | A still at each stop; plan the path around the set | |
| Your drawing's soft shadow becomes a solid black slab | `cookie.py` makes every filled shape solid; it doesn't read see-through (opacity) | Ask first, then take the shadow out of a copy of the drawing (never their original); the stage makes its own shadow | |
| An outline flickers for a moment | A piece pokes outside its own outline | Take stills a frame apart near the moment and look at each one | |
| A hard line where the floor ends | The floor's edge shows against the background | Make the floor bigger, and fade it into the background color with fog | |
| Text under something else on screen | A title placed before the overlay was | Check where every overlay sits; leave room | |
| A whole line of code silently not running | A note added at the end of a code line commented out the rest | Put every note on its own line | |

Set `MISTAKE` back to `""` after. Pictures can differ slightly on another graphics chip: say so rather than promising identical files.
