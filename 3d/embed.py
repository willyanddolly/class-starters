# embed.py: put an SVG into skins.js (the stage's picture list) as a data URL, so the page needs no other files.
# Run:  python3 embed.py doodlebug ../punch/after.svg     (name, then the svg file)
# The name is what CHARACTERS in stage.js calls "skin". A new name gets added; an old one is replaced.
# The SVG needs a viewBox and data-ground="x,y" (between the feet) on its <svg> line, like the ones in ../act2/.
# Check an SVG that came from anywhere else first:  python3 ../tools/check-svg.py yours.svg
import base64, json, pathlib, re, sys
if len(sys.argv) != 3:
    sys.exit("Usage: python3 embed.py NAME FILE.svg")
name, svg = sys.argv[1], pathlib.Path(sys.argv[2])
if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
    sys.exit("The name can only use letters, numbers, - and _ (for example: mine).")
text = svg.read_text(encoding="utf-8")
if "viewBox" not in text or "data-ground" not in text:
    sys.exit("This SVG needs a viewBox and data-ground=\"x,y\" on its <svg> line.")
url = "data:image/svg+xml;base64," + base64.b64encode(text.encode("utf-8")).decode()
page = pathlib.Path(__file__).with_name("skins.js")
html = page.read_text(encoding="utf-8")
block = f'// SKIN-BEGIN {name}\nSKIN[{json.dumps(name)}] = {json.dumps(url)};\n// SKIN-END\n'
pat = re.compile(rf'// SKIN-BEGIN {re.escape(name)}\n.*?// SKIN-END\n', re.S)
if pat.search(html):
    html = pat.sub(lambda m: block, html)
else:
    marker = "export { SKIN };"
    if marker not in html:
        sys.exit("Couldn't find the place in skins.js where skins go (the end of the list). Nothing was changed.")
    html = html.replace(marker, block + marker)
page.write_text(html, encoding="utf-8")
print(f"embedded {svg} as skin \"{name}\" ({len(url)} characters)")
