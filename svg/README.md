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

## Your drawing on paper, as an SVG (tracing)
Drew something with a pen? A tracer turns a photo of it into SVG directions: it follows the edges of the dark parts and writes them down as paths.

1. **Take a photo or scan,** straight on, in good light, with the drawing filling most of the picture.
2. **Make it plain black and white.** With ImageMagick (free): `magick drawing.jpg -threshold 50% drawing.pbm` (on older versions, `convert` instead of `magick`). If lines go missing, try `40%`; if the paper gets speckled, try `60%`.
3. **Trace it.** With potrace (free): `potrace -s drawing.pbm -o drawing.svg`. Open `drawing.svg` in your browser.

Three things that catch everyone:
- **The white parts aren't white. They're nothing.** The tracer only writes down the ink, so anything the color of the paper becomes a hole. On a white page you can't tell; put it on a colored background and the background shows through the face. To see it, open the SVG in Inkscape on a dark page color, or add `<rect width="100%" height="100%" fill="magenta"/>` as the first line inside `<svg>` for a moment. If a part should be solid, fill it in: color it on paper before you trace, or add a filled shape behind it in the SVG.
- **The opposite: a gap you wanted stays filled.** A space between an arm and a body, drawn closed with ink, is traced as one solid shape. Leave a real gap in the drawing, or cut it out afterwards in Inkscape.
- **Thin lines vanish when you shrink it.** The lines shrink with the drawing, so a fine pen line at full size turns into a hair at sticker size. Draw with a thicker pen than you think you need, and photograph it big.

**Our checker will refuse a traced file, and that's expected.** potrace starts its file with a `DOCTYPE` line, and Inkscape's usual save adds its own editor notes; the checker refuses both, because they're places code can hide. A drawing you traced yourself isn't SVG from outside. To make a potrace file pass, open it in a text editor and delete two things near the top: the `<!DOCTYPE` line (and the line under it, which ends in `svg10.dtd">`), and everything from `<metadata>` to `</metadata>`. From Inkscape, use **File, Save As, Plain SVG**, which leaves out most of the editor notes; if the checker still names a tag, delete that tag the same way. Then `python3 check-svg.py drawing.svg` should say ok.

Other free tracers: **Inkscape** (Path, Trace Bitmap, with a preview; https://inkscape.org), **vtracer** (keeps colors, not just black and white; https://github.com/visioncortex/vtracer). potrace: https://potrace.sourceforge.net

## Tools
**We used:** a web browser and a text editor; for tracing, ImageMagick and potrace.
**Others that do the same job (free):** Inkscape (draw and edit SVG), `rsvg-convert` (turns SVG into a PNG from the command line).

## Make it count
*Rough is fine. Make it with care.* Draw something only you would draw. Before opening an SVG someone else sent you, run `python3 check-svg.py their.svg`.
