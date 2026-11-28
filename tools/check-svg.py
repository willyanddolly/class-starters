#!/usr/bin/env python3
"""check-svg.py: is this SVG safe to open or paste?

Usage: python3 tools/check-svg.py FILE.svg [MORE.svg ...]

An SVG is text, and that text can carry a program. This checker works like a
guest list: it only lets through plain shapes and text (circles, paths, text,
gradients and so on) with plain drawing settings (fill, stroke, transform and
so on). Anything it doesn't know by name is refused, so a trick nobody thought
of yet is refused too. It never opens or draws the file; it only reads it.
Python standard library only.

Exit code: 0 = every file passed, 1 = at least one file was refused,
2 = no file given or a file could not be read.
"""
import re
import sys
import xml.etree.ElementTree as ET

SVG_NS = "http://www.w3.org/2000/svg"
XLINK_NS = "http://www.w3.org/1999/xlink"
XML_NS = "http://www.w3.org/XML/1998/namespace"

# The elements allowed. Everything else is refused.
ELEMENTS = {
    "svg", "g", "path", "circle", "ellipse", "rect", "line", "polyline", "polygon",
    "text", "tspan", "defs", "linearGradient", "radialGradient", "stop", "clipPath",
    "mask", "title", "desc",
    # Widened 2026-11-14: svg/breathe.svg uses <animate attributeName="r"> to
    # make a circle breathe. Allowed only with a harmless attributeName (below).
    "animate",
}

# Drawing and shape settings allowed on any element.
ATTRIBUTES = {
    # geometry
    "x", "y", "width", "height", "cx", "cy", "r", "rx", "ry", "x1", "y1", "x2", "y2",
    "d", "points", "pathLength", "dx", "dy", "rotate", "textLength", "lengthAdjust",
    "viewBox", "preserveAspectRatio", "transform", "gradientTransform", "gradientUnits",
    "spreadMethod", "offset", "fx", "fy", "fr", "clipPathUnits", "maskUnits",
    "maskContentUnits", "version", "transform-origin",
    # presentation
    "fill", "fill-opacity", "fill-rule", "stroke", "stroke-width", "stroke-linecap",
    "stroke-linejoin", "stroke-miterlimit", "stroke-dasharray", "stroke-dashoffset",
    "stroke-opacity", "opacity", "display", "visibility", "clip-path", "clip-rule",
    "mask", "font-family", "font-size", "font-weight", "font-style", "text-anchor",
    "dominant-baseline", "letter-spacing", "word-spacing", "text-decoration",
    "stop-color", "stop-opacity", "color", "vector-effect", "paint-order", "style",
    # names (links are checked separately: they must start with "#")
    "id", "class",
}
# Extra settings only <animate> may have (widened together with the animate element).
ANIMATE_ATTRIBUTES = {"attributeName", "values", "dur", "repeatCount", "begin", "from",
                      "to", "by", "calcMode", "keyTimes", "keySplines", "additive"}
# What <animate> may change: plain shape and paint numbers. Never a link, never "style".
ANIMATE_TARGETS = {"r", "cx", "cy", "rx", "ry", "x", "y", "width", "height", "opacity",
                   "fill", "stroke", "fill-opacity", "stroke-opacity", "stroke-width",
                   "x1", "y1", "x2", "y2", "offset", "stop-color", "stop-opacity"}

DATA_ATTR = re.compile(r"^data-[a-z0-9_.-]+$")
URL_OK = re.compile(r"""url\(\s*(['"]?)#[^)'"\s]*\1\s*\)""", re.I)
# ids the kit's own pages use; a pasted shape must not borrow one (it could take over the page's stage, floor, ...)
PAGE_IDS = {"stage", "flat", "floor", "shadow", "bugbox", "three", "mine", "doodlebug", "ghost"}
MAX_DEPTH = 40
BAD_CSS = ("@import", "expression", "\\", "behavior", "-moz-binding")


class Refused(Exception):
    pass


def show(text, limit=60):
    """Make text safe to print: printable characters only (a file can't hide a message with escape codes)."""
    s = "".join(c if c.isprintable() else "?" for c in str(text))
    return s if len(s) <= limit else s[:limit] + "..."


def bare(name):
    """Split '{namespace}local' into (namespace, local)."""
    if name.startswith("{"):
        ns, _, local = name[1:].partition("}")
        return ns, local
    return "", name


def check_value(value, where, is_style=False):
    low = value.lower()
    if any(not c.isprintable() and c not in "\t\n\r" for c in value):
        raise Refused(f"{where} has hidden control characters")
    if "javascript:" in re.sub(r"\s+", "", low):
        raise Refused(f"{where} has a javascript: link")
    # every url( must point inside the file (url(#something)); anything else reaches out
    stripped = URL_OK.sub("", value)
    if "url(" in re.sub(r"\s+", "", stripped).lower():
        raise Refused(f"{where} has a url( that points outside the file")
    flat = re.sub(r"\s+", "", low)
    if "image-set(" in flat or "-webkit-image-set(" in flat:
        raise Refused(f"{where} has an image-set( , which can pull in a picture from outside")
    if is_style and ("https:" in flat or "http:" in flat or "//" in flat):
        raise Refused(f"{where} has a web address (https: or //) in a style")
    for bad in BAD_CSS:
        if bad in low:
            raise Refused(f"{where} has '{bad}', which can pull in or hide outside code")


def check_file(path):
    """Return True if safe, None if unreadable; raise Refused with the reason if not safe."""
    try:
        raw = open(path, "rb").read()
    except OSError as e:
        print(f"{show(path)}: can't read this file ({show(e.strerror or e)})")
        return None
    if raw.startswith(b"\xef\xbb\xbf"):
        raise Refused("it starts with a hidden byte-order mark; save it again as plain UTF-8 without one")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise Refused("it isn't plain UTF-8 text (a file in another encoding can hide things from checks)")
    if "\x00" in text:
        raise Refused("it contains hidden null characters")
    # Plain comments are fine (the kit's own drawings use them to teach). Refuse only the forms that an HTML page
    # reads differently from XML: a comment that HTML ends at once ("<!-->" or "<!--->"), or "--!>". Those let
    # markup hidden "inside a comment" escape into the page (security re-check N1, W&D Q1008).
    if re.search(r"<!--(?:>|->)", text) or "--!>" in text:
        raise Refused("it has a comment written in a way a web page reads differently \u2014 delete that comment and check again")
    if re.search(r"</\s*template", text, re.I):
        raise Refused("it has a </template tag, which could end the page's paste box early; delete it and check again")
    if re.search(r"<!\s*(doctype|entity)", text, re.I) or re.search(r"<!\s*\[", text):
        raise Refused("it has a DOCTYPE or ENTITY (a way to hide code or pull in other files)")
    if re.search(r"<\?(?!xml[\s?])", text, re.I):
        raise Refused("it has a processing instruction (such as a stylesheet link)")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        raise Refused(f"it isn't valid SVG text (it breaks near line {e.position[0]}); a file that browsers might read differently isn't safe")

    if root.tag == "svg":
        raise Refused('the <svg> line has no xmlns: add xmlns="http://www.w3.org/2000/svg" to the <svg> line and check again')
    def too_deep(el, depth=1):
        return depth > MAX_DEPTH or any(too_deep(c, depth + 1) for c in el)
    if too_deep(root):
        raise Refused(f"it nests shapes more than {MAX_DEPTH} levels deep, which can crash a browser")
    for el in root.iter():
        if not isinstance(el.tag, str):
            raise Refused("it has something that isn't a normal element")
        ns, tag = bare(el.tag)
        if ns != SVG_NS:
            raise Refused(f"it uses a tag from outside plain SVG: <{show(tag)}>")
        if tag not in ELEMENTS:
            raise Refused(f"it has a <{show(tag)}> tag, which isn't on the allowed list "
                          "(shapes, text and gradients only; no scripts, pictures, frames or styles)")
        if tag in ("title", "desc") and len(el):
            raise Refused(f"<{tag}> has tags inside it; it may only hold plain text")
        if el.attrib.get("id") in PAGE_IDS:
            raise Refused(f"it uses the id '{show(el.attrib['id'])}', which the kit's own pages use; rename it")
        for name, value in el.attrib.items():
            ns, local = bare(name)
            where = f"<{tag}> {show(local)}"
            if ns == "":
                if local == "href":
                    if not value.strip().startswith("#"):
                        raise Refused(f"<{tag}> has a link that goes outside the file ({show(value)})")
                elif local.lower().startswith("on"):
                    raise Refused(f"<{tag}> has an event handler ({show(local)}=), which runs code")
                elif local in ATTRIBUTES or DATA_ATTR.match(local):
                    pass
                elif tag == "animate" and local in ANIMATE_ATTRIBUTES:
                    pass
                else:
                    raise Refused(f"<{tag}> has a setting called '{show(local)}', which isn't on the allowed list")
            elif ns == XLINK_NS and local == "href":
                if not value.strip().startswith("#"):
                    raise Refused(f"<{tag}> has a link that goes outside the file ({show(value)})")
            elif ns == XML_NS and local == "space":
                pass
            else:
                raise Refused(f"<{tag}> has a setting from outside plain SVG ({show(local)})")
            check_value(value, where, is_style=(ns == "" and local == "style"))
        if tag == "animate":
            target = el.attrib.get("attributeName", "")
            if target not in ANIMATE_TARGETS:
                raise Refused(f"<animate> changes '{show(target)}', which isn't a plain shape or paint setting")
    return True


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__.strip())
        sys.exit(2)
    worst = 0
    for p in sys.argv[1:]:
        try:
            r = check_file(p)
        except Refused as why:
            print(f"{show(p)}: not safe to paste: {why}")
            worst = max(worst, 1)
            continue
        if r is None:
            worst = max(worst, 2)
        else:
            print(f"{show(p)}: ok, only plain shapes and text")
    sys.exit(worst)
