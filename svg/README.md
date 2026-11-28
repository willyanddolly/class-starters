# svg: Shapes That Remember

A photo is a grid of dots. An SVG is a list of directions: "a circle here, this big, this color." Directions stay sharp at any size, and you can read and change them.

## What's here
| File | What it is |
|---|---|
| `circle.svg` | One red circle. The smallest picture there is. |
| `breathe.svg` | A circle that grows and shrinks. One `animate` line changes a number for you. |
| `mug.svg` | A mug with steam: straight lines, a curve for the handle, wavy lines for steam. |
| `yours.svg` | A pumpkin built from a few paths. Make it yours. |

## Run it
Nothing to install. Open any file in a web browser (drag it onto a browser window). To see the directions, open the same file in a plain text editor.

## Try it
1. **Zoom way in** on `circle.svg` in your browser. Still sharp? That's directions.
2. In `circle.svg`, change `r="80"` to `r="40"`. Save, reload.
3. In `breathe.svg`, change `dur="2s"` to `dur="6s"`. Slow breath.
4. In `mug.svg`, change one number in the handle's `C` line and watch the curve bend.
5. In `yours.svg`, change `fill="orange"` to any color, or move the eyes.

## Tools
**We used:** a web browser and a text editor.
**Others that do the same job (free):** Inkscape (draw and edit SVG), `rsvg-convert` (turns SVG into a PNG from the command line).

## Make it count
*Rough is fine. Careless isn't.* Draw something only you would draw. Before opening an SVG someone else sent you, run `python3 ../tools/check-svg.py their.svg`.
