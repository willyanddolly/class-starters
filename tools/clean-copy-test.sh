#!/usr/bin/env bash
# clean-copy-test.sh: copy the kit to a fresh temp folder and run each starter
# the way its README says. Doesn't play or open anything.
# Usage: tools/clean-copy-test.sh [--with-voice]   (voice needs kokoro + soundfile and a model download)
#   voice2 runs its parts when kokoro is available (voice2/.venv, or VOICE2_PY=path/to/python) and skips the rest.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
cp -r "$KIT"/. "$T"/; rm -rf "$T/.git"
cd "$T"
echo "== start"; cd start
python3 hello.py | grep -q "greeting 3 of 3" && echo "start: hello.py prints 3 greetings"
sed -i 's/^NAME = "friend"/NAME = "Sam"/;s/^TIMES = 3 /TIMES = 2 /' hello.py
python3 hello.py | grep -q "Hello, Sam! (greeting 2 of 2)" && echo "start: changing the settings changes the output"
err=$(python3 oops.py 2>&1 >/dev/null || true)
[[ "$err" == *'line 14, in <module>'* && "$err" == *"NameError: name 'nmae' is not defined"* ]] || { echo "FAIL: oops.py didn't fail as intended: $err"; exit 1; }
sed 's/nmae/NAME/' oops.py > oops-fixed.py; python3 oops-fixed.py | grep -q "All done, friend." && echo "start: oops.py fails with a NameError on line 14, and the fix works"; cd ..
echo "== hunt"; (cd hunt && sh tests/run.sh) | tail -2
echo "== svg"; python3 tools/check-svg.py svg/*.svg
for f in svg/*.svg; do rsvg-convert "$f" -o "${f%.svg}.png"; done; echo "svg: all render"
echo "== sound"; grep -q 'createOscillator' sound/tone.html && echo "sound: tone.html present (click-test in a browser by hand)"
(cd sound && ffmpeg -v error -f lavfi -i "sine=frequency=660:duration=0.5" -af "afade=t=out:st=0.1:d=0.4" yours.wav && ffmpeg -v error -i yours.wav -ar 48000 clip.wav \
  && ffmpeg -v error -i clip.wav -af "asetrate=48000*0.7,aresample=48000" big.wav && ffmpeg -v error -i clip.wav -af "atempo=0.7" slow.wav && ffmpeg -v error -i clip.wav -af "lowpass=f=600" muffled.wav \
  && ffmpeg -i big.wav -af volumedetect -f null - 2>&1 | grep -q max_volume && echo "sound: the recording lines run (plop, tape, tempo, muffle, loudness)") || { echo "FAIL: sound recording lines"; exit 1; }
echo "== move"; cd move; python3 flip.py
for f in frames/*.svg; do rsvg-convert "$f" -o "${f%.svg}.png"; done
ffmpeg -v error -y -framerate 30 -i frames/f%04d.png -pix_fmt yuv420p flip.mp4
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 flip.mp4); echo "move: flip.mp4 ${d}s"; cd ..
echo "== act"; cd act; python3 ../tools/check-svg.py pumpkin.svg
for s in blink wave hop; do python3 $s.py
  for f in $s/*.svg; do rsvg-convert "$f" -o "${f%.svg}.png"; done
  ffmpeg -v error -y -framerate 30 -i $s/f%04d.png -pix_fmt yuv420p $s.mp4
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $s.mp4); echo "act: $s.mp4 ${d}s"; done; cd ..
echo "== act2"; cd act2; python3 ../tools/check-svg.py doodlebug.svg ghost.svg
python3 sheet.py; python3 stage.py; python3 push.py; python3 appeal.py; python3 ../tools/check-svg.py sheet.svg sheet-blank.svg stage.svg push.svg appeal.svg
for s in ease lag straight; do python3 $s.py
  for f in $s/*.svg; do rsvg-convert "$f" -o "${f%.svg}.png"; done
  ffmpeg -v error -y -framerate 30 -i $s/f%04d.png -pix_fmt yuv420p $s.mp4
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $s.mp4); echo "act2: $s.mp4 ${d}s"; done
sed -i 's/CHARACTER = "doodlebug.svg"/CHARACTER = "ghost.svg"/' look.py; python3 sheet.py; python3 ease.py; echo "act2: ghost swap runs"; cd ..
echo "== punch"; cd punch; python3 ../tools/check-svg.py before.svg after.svg after-front.svg after-back.svg
out=$(python3 facing.py); [[ "$out" == *"pages 45-59 (0.5 s): moves left, faces right"* && "$out" == *"1 stretch"* ]] || { echo "FAIL: facing.py: $out"; exit 1; }
sed 's/^OK = \[(90, 104)\]/OK = []/' facing.py > facing-none.py; python3 facing-none.py | grep -q "2 stretch" && rm facing-none.py && echo "punch: facing.py finds the late turn, and the moonwalk only when it isn't OK"
python3 turnaround.py; python3 ../tools/check-svg.py turnaround.svg; sed -i 's/^NAME = "after"/NAME = "before"/' turnaround.py; python3 turnaround.py; cd ..
echo "== web"; cd web; python3 ../tools/check-svg.py ../act2/ghost.svg ../act2/doodlebug.svg
python3 make_jingle.py >/dev/null; python3 -c "import json; b=json.load(open('beats.json')); assert len(b)==16 and b[1]==0.5"
grep -q "window.render" hop.js && grep -q "window.render" beat.js && echo "web: pages define render(t)"
if python3 -c "import playwright" 2>/dev/null; then CH=$(command -v chromium || true); python3 capture.py hop.html --seconds 0.2 --fps 10 ${CH:+--chromium $CH} >/dev/null && ffprobe -v error -show_entries stream=width,height -of csv=p=0 out/hop.mp4
else echo "web: playwright not installed here, capture skipped (see web/README.md)"; fi; cd ..
echo "== music"; cd music
(cd vendor && sha256sum -c --quiet <<'SUMS'
e290952fa43d9a7a780182a83c6fccf44d79cb7ae2cba102ef1f2b9d98124e22  tone/Tone.js
6095a6358e654bc3ffd55d9ccecf694f187953d78b1391ee2823a6fcb92551c5  jsfxr/sfxr.js
ab3cea2bd157746d7b01b440a38d1eefc0c7b3bcb464b5aa80ccbd66be4daaec  jsfxr/riffwave.js
SUMS
) && echo "music: vendored libraries match vendor/README.md"
python3 -m py_compile capture.py compare.py && grep -q "window.render" page.js && grep -q "connect-src 'none'" page.html && ! grep -qE 'src="https?:' page.html && echo "music: page defines render(t), loads nothing from the internet"
PY=python3; [[ -x "$KIT/web/.venv/bin/python" ]] && PY="$KIT/web/.venv/bin/python"; [[ -x "$KIT/music/.venv/bin/python" ]] && PY="$KIT/music/.venv/bin/python"
if $PY -c "import playwright" 2>/dev/null; then CH=$(command -v chromium || true)
  out=$($PY capture.py page.html --sound --fps 5 ${CH:+--chromium $CH} 2>/dev/null); echo "$out" | head -1
  [[ "$out" == *"loudest point -"* && "$out" != *"too loud"* && "$out" != *"very loud"* ]] || { echo "FAIL: music peak: $out"; exit 1; }
  cp out/page.wav out/first.wav; $PY capture.py page.html --sound --fps 1 ${CH:+--chromium $CH} >/dev/null 2>&1
  python3 compare.py out/first.wav out/page.wav | grep -q '^same' && echo "music: the same score makes the same sound twice (compare.py)" || { echo "FAIL: music sound changed between runs"; exit 1; }
  sed -i 's/\[4.5, "sfx", "coin"\]/[2.0, "sfx", "coin"]/' score.js; $PY capture.py page.html --sound --fps 1 ${CH:+--chromium $CH} >/dev/null 2>&1
  r=$(python3 compare.py out/first.wav out/page.wav 2>&1 || true); [[ "$r" == "different:"*"from 2.0"* ]] && echo "music: moving the coin to 2.0 shows up in compare.py ($r)" || { echo "FAIL: compare.py missed the moved coin: $r"; exit 1; }
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 out/page.mp4); echo "music: page.mp4 ${d}s with sound"
else echo "music: playwright not installed here, capture skipped (see music/README.md)"; fi; cd ..
echo "== 3d"; cd 3d; python3 ../tools/check-svg.py ../act2/doodlebug.svg ../act2/ghost.svg
grep -q "window.render" stage.js && grep -q "window.render" switch.js && test -f vendor/three/three.module.js && python3 -m py_compile capture.py embed.py stills.py && echo "3d: pages define render(t), Three.js vendored"
grep -q SWITCH_AT switch.js && grep -q CAMERA_ORBIT stage.js && grep -q LIGHT_ANGLE stage.js && grep -q WOBBLE stage.js && echo "3d: settings present"
python3 embed.py doodlebug doodlebug.svg >/dev/null && echo "3d: embed.py runs"
# the web kit's .venv holds playwright (a copied .venv has the wrong paths, so use the original one if it exists)
PY=python3; [[ -x "$KIT/web/.venv/bin/python" ]] && PY="$KIT/web/.venv/bin/python"
if $PY -c "import playwright" 2>/dev/null; then CH=$(command -v chromium || true)
  $PY capture.py stage.html --seconds 0.2 --fps 10 ${CH:+--chromium $CH} >/dev/null && ffprobe -v error -show_entries stream=width,height -of csv=p=0 out/stage.mp4
  $PY capture.py switch.html --seconds 3.3 --fps 10 ${CH:+--chromium $CH} >/dev/null && ffprobe -v error -show_entries stream=width,height -of csv=p=0 out/switch.mp4
else echo "3d: playwright not installed here, capture skipped (see 3d/README.md)"; fi; cd ..
echo "== flat3d"; cd flat3d
grep -q "window.render" check.js && grep -q "window.render" hop.js && grep -q "window.render" cookie.js && python3 -m py_compile capture.py cookie.py && echo "flat3d: pages define render(t)"
cmp -s vendor/three/three.module.js ../3d/vendor/three/three.module.js && cmp -s vendor/three/three.core.js ../3d/vendor/three/three.core.js && echo "flat3d: Three.js matches the 3d kit's copy"
! grep -qE 'src="https?:' check.html hop.html cookie.html && echo "flat3d: pages load nothing from the internet"
python3 cookie.py yours.svg | grep -q "filled shapes" && echo "flat3d: cookie.py reads yours.svg"
for b in ../tools/bad-svgs/*.svg; do python3 cookie.py "$b" >/dev/null 2>&1 && { echo "FAIL: cookie.py accepted $b"; exit 1; }; done; echo "flat3d: cookie.py stops on every bad SVG"
PY=python3; [[ -x "$KIT/web/.venv/bin/python" ]] && PY="$KIT/web/.venv/bin/python"
if $PY -c "import playwright" 2>/dev/null; then CH=$(command -v chromium || true)
  $PY capture.py check.html --still 0 ${CH:+--chromium $CH} >/dev/null && test -f out/check-0s.png && echo "flat3d: one still"
  $PY capture.py hop.html --seconds 0.3 --fps 10 --clear ${CH:+--chromium $CH} >/dev/null && ffprobe -v error -show_entries stream=codec_name -of csv=p=0 out/hop.webm
  $PY capture.py cookie.html --seconds 0.2 --fps 10 ${CH:+--chromium $CH} >/dev/null && ffprobe -v error -show_entries stream=width,height -of csv=p=0 out/cookie.mp4
else echo "flat3d: playwright not installed here, capture skipped"; fi; cd ..
echo "== pencil"; cd pencil
python3 -m py_compile settings.py render.py post.py mix.py check.py scene.py && echo "pencil: scripts compile"
if command -v blender >/dev/null || [[ -n "${BLENDER:-}" ]]; then
  python3 render.py --preview --still 2 >/dev/null && test -f out/still.png && echo "pencil: one preview still"
  python3 render.py --preview --look clean --still 2 >/dev/null && test -f out/clean.png && echo "pencil: the clean world (Two Worlds)"
else echo "pencil: blender not found, renders skipped"; fi; cd ..
echo "== skills (helpers find them by themselves: .agents/skills, and the same files in .claude/skills for Claude Code)"
for d in music web 3d flat3d; do
  test -d "$d/.agents/skills" && test -d "$d/.claude/skills" || { echo "FAIL: $d has no .agents/skills or .claude/skills"; exit 1; }
  diff -r "$d/.agents/skills" "$d/.claude/skills" >/dev/null || { echo "FAIL: $d/.claude/skills differs from $d/.agents/skills (run python3 tools/sync-skills.py)"; exit 1; }
  test ! -e "$d/skills" || { echo "FAIL: $d/skills is back; the skills live in $d/.agents/skills"; exit 1; }
  for f in "$d"/.agents/skills/*/SKILL.md; do
    n=$(basename "$(dirname "$f")")
    head -1 "$f" | grep -qx -- "---" && grep -qx "name: $n" "$f" && grep -q "^description: ." "$f" && grep -qx "license: MIT" "$f" \
      || { echo "FAIL: $f needs frontmatter with name: $n, a description and license: MIT"; exit 1; }
  done
done
echo "skills: $(ls -d */.agents/skills/*/ | wc -l) skills, each with name, description and license; .claude/skills matches in every folder"
echo "== copies that let a folder stand alone"
for d in svg act2 punch web 3d flat3d blender; do cmp -s tools/check-svg.py $d/check-svg.py || { echo "FAIL: $d/check-svg.py differs from tools/check-svg.py"; exit 1; }; done
cmp -s svg/yours.svg flat3d/yours.svg && cmp -s act2/doodlebug.svg blender/doodlebug.svg && cmp -s act2/doodlebug.svg 3d/doodlebug.svg && cmp -s act2/ghost.svg 3d/ghost.svg && cmp -s act2/ghost.svg blender/ghost.svg && cmp -s act/pumpkin.svg blender/pumpkin.svg || { echo "FAIL: a copied drawing differs from its original"; exit 1; }
echo "copies: the checker in 7 folders and the drawings in flat3d, blender and 3d match their originals"
echo "== svg checker"
# every SVG in the kit (and every one the steps above wrote) must PASS
python3 tools/check-svg.py $(find . -name '*.svg' -not -path './node_modules/*' -not -path '*/node_modules/*' -not -path '*/.venv/*' -not -path '*/frames/*' -not -path './act/blink/*' -not -path './act/wave/*' -not -path './act/hop/*' -not -path './act2/ease/*' -not -path './act2/lag/*' -not -path './act2/straight/*' -not -path '*/build/*' -not -path './tools/bad-svgs/*') | grep -v ': ok, only plain' || true
# (anything printed above was refused; the next line stops the test if so)
! python3 tools/check-svg.py $(find . -name '*.svg' -not -path '*/node_modules/*' -not -path '*/.venv/*' -not -path '*/frames/*' -not -path './act/blink/*' -not -path './act/wave/*' -not -path './act/hop/*' -not -path './act2/ease/*' -not -path './act2/lag/*' -not -path './act2/straight/*' -not -path '*/build/*' -not -path './tools/bad-svgs/*') | grep -q 'not safe' || { echo 'FAIL: a kit SVG was refused'; exit 1; }
# a few known-bad SVGs must be REFUSED (exit code 1)
mkdir bad; S='xmlns="http://www.w3.org/2000/svg"'
printf '<svg %s><script>alert(1)</script></svg>' "$S" > bad/script.svg
printf '<svg %s><circle r="5" onload/onerror="x()"/></svg>' "$S" > bad/slash-handler.svg
printf '<svg %s><circle r="5" onclick\n="x()"/></svg>' "$S" > bad/split-handler.svg
printf '<svg %s><foreignObject><iframe srcdoc="x"/></foreignObject></svg>' "$S" > bad/foreign.svg
printf '<svg %s><image href="https://example.com/a.png"/></svg>' "$S" > bad/image.svg
printf '<svg %s><use href="https://example.com/a.svg#a"/></svg>' "$S" > bad/remote-use.svg
printf '<svg %s><rect style="fill:u\\72l(http://x)"/></svg>' "$S" > bad/css-escape.svg
printf '<!DOCTYPE svg [<!ENTITY x "javascript:1">]><svg %s/>' "$S" > bad/entity.svg
printf '<svg %s/>' "$S" | iconv -t UTF-16 > bad/utf16.svg
printf '<svg %s><circle r="5" fill="url(https://example.com/a)"/></svg>' "$S" > bad/remote-url.svg
printf '<?xml-stylesheet href="https://example.com/s.css"?><svg %s/>' "$S" > bad/stylesheet.svg
# the reviewer's files (tools/bad-svgs/: the original tricks and the n_* re-check ones) must all be REFUSED too
python3 -c "
d=8000; open('bad/n_deep.svg','w').write('<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 10 10\" data-ground=\"5,10\">'+'<g>'*d+'</g>'*d+'</svg>')"
cp tools/bad-svgs/*.svg bad/
# a legitimate SVG whose text merely LOOKS like markup (escaped) must still pass
printf '<svg %s viewBox="0 0 10 10" data-ground="5,10"><text>&lt;img src=x onerror=alert(1)&gt;</text></svg>' "$S" > ok-escaped-text.svg
python3 tools/check-svg.py ok-escaped-text.svg >/dev/null && rm ok-escaped-text.svg || { echo "FAIL: escaped text was refused"; exit 1; }
# friendly message for a missing xmlns
printf '<svg><circle r="5"/></svg>' > bad/no-xmlns.svg
msg=$(python3 tools/check-svg.py bad/no-xmlns.svg || true)
[[ "$msg" == *'add xmlns="http://www.w3.org/2000/svg" to the <svg> line and check again'* ]] || { echo "FAIL: no friendly xmlns message"; exit 1; }
for b in bad/*.svg; do if python3 tools/check-svg.py "$b" >/dev/null; then echo "FAIL: $b was let through"; exit 1; fi; done
echo "svg checker: every kit SVG passes, all $(ls bad | wc -l) known-bad SVGs refused"; rm -rf bad
echo "== page safety (a booby-trapped SVG pasted UNCHECKED into the mine box must not run)"
if $PY -c "import playwright" 2>/dev/null && command -v chromium >/dev/null; then
  # three attacks go straight into the real "mine" box (the one near the bottom, not the comment that names it),
  # pasted without the checker. A fourth is a <script src> pointing at a file in another folder.
  E="$(mktemp -d)"; echo 'window.__pwned = "elsewhere"' > "$E/evil.js"
  $PY - "$E/evil.js" <<'PYE'
import pathlib, re, sys
evil = pathlib.Path(sys.argv[1]).resolve().as_uri()
t = pathlib.Path("web/hop.html").read_text()
attacks = {
  "onerror":  '</template><img src=x onerror="window.__pwned=1"><template>',
  "inline":   '</template><script>window.__pwned=1</script><template>',
  "nonce":    '</template><script nonce="kit">window.__pwned=1</script><template>',
  "elsewhere": '</template><script src="%s"></script><template>' % evil,
  "none":     '',
}
for name, A in attacks.items():
    out, n = re.subn(r'<template id="mine">.*?</template>', lambda m: '<template id="mine">' + A + '</template>', t, count=1, flags=re.S)
    assert n == 1 and ('mine">' + A) in out, "the real mine box was not found"
    pathlib.Path(f"web/_attack-{name}.html").write_text(out)
PYE
  $PY - <<'PYE'
import pathlib
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/chromium", chromium_sandbox=True)
    ran = {}
    for name in ["none", "onerror", "inline", "nonce", "elsewhere"]:
        pg = b.new_page(); pg.goto(pathlib.Path(f"web/_attack-{name}.html").resolve().as_uri()); pg.wait_for_timeout(800)
        assert pg.evaluate("typeof window.render") == "function", f"{name}: the page itself is broken (no window.render)"
        ran[name] = pg.evaluate("window.__pwned") is not None
        pg.close()
    b.close()
assert not ran["none"], "the clean page set the marker"
for name in ["onerror", "inline", "nonce"]:
    assert not ran[name], f"the unchecked pasted {name} attack RAN!"
    print(f"page safety: the unchecked pasted {name} attack did not run")
print("page safety: a <script src> to a file in another folder " + ("RAN on file:// (the remaining limit: only a file already on this computer; the checker refuses any </template)" if ran["elsewhere"] else "did not run"))
PYE
  rm -rf web/_attack-*.html "$E"
  # captures must be identical run to run
  (cd web && for i in 1 2; do $PY capture.py hop.html --seconds 0.5 --fps 10 --chromium /usr/bin/chromium >/dev/null; (cd build/frames && md5sum *.png | md5sum); done | uniq | wc -l | grep -qx 1 && echo "web: two captures of hop.html have the same md5") || { echo "FAIL: web captures differ"; exit 1; }
  (cd 3d && $PY capture.py switch.html --seconds 3.3 --fps 10 --chromium /usr/bin/chromium >/dev/null 2>&1 && echo "3d: switch.html captures" && ! $PY capture.py stage.html --seconds 0.1 --fps 10 --flag=--no-sandbox --chromium /usr/bin/chromium >/dev/null 2>&1 && echo "3d: --flag=--no-sandbox is refused") || { echo "FAIL: 3d capture check"; exit 1; }
else echo "page safety: playwright or chromium missing here, skipped"; fi
echo "== blender"; cd blender; python3 -m py_compile turntable.py hop.py && echo "blender: turntable.py and hop.py compile"
if command -v blender >/dev/null && command -v ffmpeg >/dev/null; then
  blender -b -P hop.py -- --still build/clean.png --at 1.4 --res 320x180 >/dev/null 2>&1 && test -s build/clean.png && echo "blender: hop.py renders a still" || { echo "FAIL: blender still"; exit 1; }
else echo "blender: not installed here, render skipped (optional; see blender/README.md)"; fi; cd ..
echo "== voice"
if [[ "${1:-}" == "--with-voice" ]]; then (cd voice && python3 speak.py && ls -la line0.wav)
else python3 -m py_compile voice/speak.py && echo "voice: speak.py compiles (run with --with-voice for the real thing)"; fi
echo "== voice2"
# voice2 needs kokoro (see voice2/README.md). Use voice2/.venv if there is one, else python3 if it can import kokoro.
V2=""; [[ -x "$KIT/voice2/.venv/bin/python" ]] && V2="$KIT/voice2/.venv/bin/python"; [[ -z "$V2" && -n "${VOICE2_PY:-}" ]] && V2="$VOICE2_PY"
[[ -z "$V2" ]] && python3 -c "import kokoro" 2>/dev/null && V2=python3
python3 -m py_compile voice2/kit.py voice2/card.py voice2/sounds.py voice2/listen.py voice2/golden.py voice2/takes.py && echo "voice2: scripts compile"
python3 -c "import json,glob; [json.load(open(f)) for f in glob.glob('voice2/cards/*.json')]" && echo "voice2: cards are valid JSON"
(cd voice2 && mkdir -p _t && printf a > _t/a.wav && printf b > _t/b.wav && python3 takes.py save _t >/dev/null && python3 takes.py check _t | grep -q "all match" \
  && printf x >> _t/b.wav && ! python3 takes.py check _t >/dev/null && { python3 takes.py check _t || true; } | grep -q "different  b.wav" && rm -rf _t takes.sha256) && echo "voice2: takes.py says all match, then catches a changed take" || { echo "FAIL: voice2 takes.py"; exit 1; }
if [[ -n "$V2" ]]; then
  # the real Kokoro planner: the two-word tag [P Y] gets an extra "pˈi" and loses its full stops; the one-word tag [py] doesn't
  (cd voice2 && T='To run the script, type python3 hello dot %s(/pˈiː wˈaɪ/). On Windows, it'"'"'s %s(/pˈiː wˈaɪ/), hello dot %s(/pˈiː wˈaɪ/).'
    one=$($V2 sounds.py "$(printf "$T" '[py]' '[py]' '[py]')" | tail -1) && two=$($V2 sounds.py "$(printf "$T" '[P Y]' '[P Y]' '[P Y]')" | tail -1)
    [[ "$two" == *"pˈi pˈiː wˈaɪ"* && "$one" != *"pˈi pˈiː wˈaɪ"* && "$one" == *"wˈaɪ."* ]] && echo "voice2: sounds.py shows [P Y] gets an extra pee and loses its stops, [py] doesn't" || { echo "FAIL: voice2 sounds.py demo changed: [$one] [$two]"; exit 1; })
  # speaking needs the model files already on this computer (the test never downloads them)
  M2="${VOICE2_MODELS:-$KIT/voice2/models}"
  if ls "$M2"/kokoro-*/.complete >/dev/null 2>&1; then
    (cd voice2 && export VOICE2_MODELS="$M2" && $V2 card.py cards/narrator.json "Hello there." >/dev/null && $V2 card.py cards/small-bird.json "Hello there." >/dev/null && test -s out/narrator.wav && test -s out/small-bird.wav \
      && $V2 golden.py check cards/narrator.json | grep -q '^same' && $V2 golden.py check cards/small-bird.json | grep -q '^same') && echo "voice2: both cards speak, and the golden lines are the same" || { echo "FAIL: voice2 card/golden"; exit 1; }
  else echo "voice2: model not downloaded here, card.py and golden.py skipped (see voice2/README.md)"; fi
else echo "voice2: kokoro not installed here, sounds.py/card.py/golden.py skipped (see voice2/README.md; set VOICE2_PY to a python that has it)"; fi
echo "ALL OK"
