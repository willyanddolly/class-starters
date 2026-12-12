#!/bin/sh
# run.sh: the hunt kit's tests (W&D Q1608, PRD 58 section 4.1). Written before the kit, so they fail first.
# Each test works in a fresh temp copy of the hunt folder; nothing outside that copy is touched.
# Usage: sh tests/run.sh                 (uses every shell it can find: bash, dash, busybox sh)
#        SHELLS="dash" sh tests/run.sh   (just these; busybox means its sh)
# Doesn't play or open anything, and doesn't use the network.

KIT=$(cd "$(dirname "$0")/.." && pwd)
PASS=0
FAIL=0
SKIP=""

ok() { PASS=$((PASS + 1)); echo "  ok   $1"; }
bad() { FAIL=$((FAIL + 1)); echo "  FAIL $1"; }

# a fresh copy of the hunt in a temp folder; prints the copy's path
fresh() {
  t=$(mktemp -d)
  mkdir "$t/outside"
  echo "keep me" > "$t/outside/neighbor.txt"
  cp -R "$KIT" "$t/hunt"
  rm -rf "$t/hunt/tests"
  echo "$t"
}

# every file under a folder with its checksum, sorted, so two snapshots can be compared
snap() { (cd "$1" && find . -type f | LC_ALL=C sort | while read -r f; do cksum "$f"; done) }

# the scripted solution: the way lesson 1 and 2 play it (cd, cat, grep, mv)
solve_by_rooms() {
  (cd "$1/start-here" && word=$(grep -h "box:" kitchen/cookbook.txt | sed 's/.*box: *//') \
    && cd attic && cd "box-$word" && mv pencil.txt ../../pencil-cup/) >/dev/null 2>&1
}

# another route to the same result: find it by name, move it from the top
solve_by_find() {
  (cd "$1/start-here" && p=$(find . -name pencil.txt) && mv "$p" pencil-cup/) >/dev/null 2>&1
}

run_tests() {
  SH=$1
  echo "== $SH"

  # T1 lifecycle: reset, check says not yet, solve, check says you made it
  t=$(fresh)
  if [ -f "$t/hunt/reset.sh" ] && [ -f "$t/hunt/check.sh" ]; then
    $SH "$t/hunt/reset.sh" >/dev/null 2>&1
    out=$($SH "$t/hunt/check.sh" 2>&1); rc=$?
    if [ $rc -eq 1 ] && echo "$out" | grep -q "^Not yet"; then ok "T1a check says Not yet before the solve"; else bad "T1a check before the solve (rc=$rc): $out"; fi
    solve_by_rooms "$t/hunt"
    out=$($SH "$t/hunt/check.sh" 2>&1); rc=$?
    if [ $rc -eq 0 ] && echo "$out" | grep -q "You made it"; then ok "T1b check says You made it after the solve"; else bad "T1b check after the solve (rc=$rc): $out"; fi
  else
    bad "T1 lifecycle: reset.sh and check.sh are missing"
  fi
  rm -rf "$t"

  # T2 by result: a different route also passes
  t=$(fresh)
  $SH "$t/hunt/reset.sh" >/dev/null 2>&1
  solve_by_find "$t/hunt"
  if $SH "$t/hunt/check.sh" >/dev/null 2>&1; then ok "T2 a different route (find) also passes"; else bad "T2 the find route didn't pass"; fi
  rm -rf "$t"

  # T3 door word: exactly one clue line in the long file, and it names a real box
  t=$(fresh)
  n=$(grep -c "box:" "$t/hunt/start-here/kitchen/cookbook.txt" 2>/dev/null || echo 0)
  lines=$(wc -l < "$t/hunt/start-here/kitchen/cookbook.txt" 2>/dev/null || echo 0)
  word=$(grep -h "box:" "$t/hunt/start-here/kitchen/cookbook.txt" 2>/dev/null | sed 's/.*box: *//')
  if [ "$n" = 1 ] && [ "$lines" -ge 300 ] && [ -f "$t/hunt/start-here/attic/box-$word/pencil.txt" ]; then
    ok "T3 one door word in a long cookbook ($lines lines), and it opens box-$word"
  else
    bad "T3 door word: $n clue lines, $lines lines, word '$word'"
  fi
  rm -rf "$t"

  # T4 reset: after a solve and some mess, reset puts every file back byte for byte
  t=$(fresh)
  $SH "$t/hunt/reset.sh" >/dev/null 2>&1
  before=$(snap "$t/hunt")
  solve_by_find "$t/hunt"
  echo "mess" > "$t/hunt/start-here/mine.txt"
  rm -f "$t/hunt/start-here/note.txt"
  $SH "$t/hunt/reset.sh" >/dev/null 2>&1
  after=$(snap "$t/hunt")
  if [ -n "$before" ] && [ "$before" = "$after" ]; then ok "T4 reset puts every file back"; else bad "T4 reset left the hunt different"; fi
  rm -rf "$t"

  # T5 stays home: copied out of the hunt, the scripts refuse; nothing outside the hunt changes
  t=$(fresh)
  out_before=$(snap "$t/outside")
  cp "$t/hunt/reset.sh" "$t/hunt/check.sh" "$t/outside/" 2>/dev/null
  r1=$($SH "$t/outside/reset.sh" 2>&1); c1=$?
  r2=$($SH "$t/outside/check.sh" 2>&1); c2=$?
  rm -f "$t/outside/reset.sh" "$t/outside/check.sh"
  (cd "$t/outside" && $SH ../hunt/reset.sh >/dev/null 2>&1 && $SH ../hunt/check.sh >/dev/null 2>&1)
  out_after=$(snap "$t/outside")
  if [ $c1 -ne 0 ] && [ $c2 -ne 0 ] && echo "$r1" | grep -qi "hunt folder" && echo "$r2" | grep -qi "hunt folder" && [ "$out_before" = "$out_after" ]; then
    ok "T5 outside the hunt the scripts refuse, and nothing outside changes"
  else
    bad "T5 stays home (reset rc=$c1, check rc=$c2): $r1"
  fi
  rm -rf "$t"

  # T6 care: no sudo, downloads, eval, or paths outside the hunt in any kit script
  t=$(fresh)
  hits=$(cd "$t/hunt" && find . -name "*.sh" -exec grep -nE "sudo|curl|wget|\beval\b|rm -rf /|nc |ssh |/hom[e]/|/User[s]/|~/" {} + 2>/dev/null)
  nsh=$(cd "$t/hunt" && find . -name "*.sh" | wc -l)
  if [ "$nsh" -ge 3 ] && [ -z "$hits" ]; then ok "T6 no sudo, downloads, eval or outside paths in $nsh scripts"; else bad "T6 care ($nsh scripts): $hits"; fi
  rm -rf "$t"

  # T7 messages: every Not yet line is plain words, one line, at most 80 characters
  t=$(fresh)
  msgs=$(grep -h "Not yet" "$t/hunt/check.sh" "$t/hunt/build-your-own/check.sh" 2>/dev/null)
  long=$(echo "$msgs" | sed 's/^[^"]*"//;s/".*$//' | awk 'length > 80')
  if [ -n "$msgs" ] && [ -z "$long" ] && ! echo "$msgs" | grep -qiE "exit code|error [0-9]|traceback|errno"; then
    ok "T7 Not yet messages are plain and short"
  else
    bad "T7 messages: ${long:-none found}"
  fi
  rm -rf "$t"

  # T10 hints fit the state (W&D Q1613, after the play-terminal blind test): a renamed pencil, a wrong name in the cup, untouched
  t=$(fresh)
  $SH "$t/hunt/reset.sh" >/dev/null 2>&1
  u=$($SH "$t/hunt/check.sh" 2>&1)
  (cd "$t/hunt/start-here/attic/box-crayon" && mv pencil.txt pencil-cup) >/dev/null 2>&1
  m=$($SH "$t/hunt/check.sh" 2>&1)
  (cd "$t/hunt/start-here/attic/box-crayon" && mv pencil-cup ../../pencil-cup/) >/dev/null 2>&1
  w=$($SH "$t/hunt/check.sh" 2>&1); wrc=$?
  if echo "$u" | grep -q "note in the kitchen" && echo "$m" | grep -q "the pencil has moved" && ! echo "$m" | grep -q "kitchen" \
     && [ $wrc -eq 1 ] && echo "$w" | grep -q "isn't called pencil.txt" && echo "$w" | grep -q "ls pencil-cup"; then
    ok "T10 the check's hint fits the state (untouched, moved, wrong name in the cup)"
  else
    bad "T10 hints: untouched [$u] moved [$m] wrong name [$w]"
  fi
  rm -rf "$t"

  # T11 the crayon box's note teaches mv into a room (with a /), and the command it shows really solves the hunt
  t=$(fresh)
  $SH "$t/hunt/reset.sh" >/dev/null 2>&1
  note="$t/hunt/start-here/attic/box-crayon/note.txt"
  cmd=$(grep -E "^ *mv pencil.txt [./]+pencil-cup/$" "$note" 2>/dev/null | sed 's/^ *//')
  (cd "$t/hunt/start-here/attic/box-crayon" && $SH -c "$cmd") >/dev/null 2>&1
  if [ -n "$cmd" ] && grep -q "\.\." "$note" && $SH "$t/hunt/check.sh" >/dev/null 2>&1; then
    ok "T11 the crayon box's note shows how to mv the pencil, and it works ($cmd)"
  else
    bad "T11 the crayon box's note: [$cmd]"
  fi
  rm -rf "$t"

  # T12 the practice page: play/play.html opens from the folder, keeps its own strict policy, and reaches for nothing outside it
  p="$KIT/play"
  if [ -f "$p/play.html" ] && [ -f "$p/shell.js" ] && [ -f "$p/play.js" ] && [ -f "$p/hunt.js" ] && [ -f "$p/play.css" ] \
     && grep -q "connect-src 'none'" "$p/play.html" && ! grep -qE "https?://|fetch *\(|XMLHttpRequest|WebSocket|localStorage|innerHTML" "$p"/*.html "$p"/*.js; then
    ok "T12 play/play.html is there, with its own strict policy and nothing that reaches outside"
  else
    bad "T12 play/: missing files, or something that reaches outside"
  fi

  # T8 template: the build-your-own check fails on the empty template and passes on a built sample
  t=$(fresh)
  b="$t/hunt/build-your-own"
  if [ -f "$b/check.sh" ]; then
    out=$($SH "$b/check.sh" 2>&1); rc=$?
    if [ $rc -eq 1 ] && echo "$out" | grep -q "^Not yet"; then ok "T8a the empty template says Not yet"; else bad "T8a empty template (rc=$rc): $out"; fi
    # a sample hunt, built the way lesson 3 and 4 build one: rooms, a hidden treasure, then played to the end
    mkdir -p "$b/start/garden/shed"
    echo "Look in the garden." > "$b/start/clue.txt"
    echo "a gold star" > "$b/start/garden/shed/treasure.txt"
    out=$($SH "$b/check.sh" 2>&1); rc=$?
    if [ $rc -eq 1 ]; then ok "T8b built but not played: still Not yet"; else bad "T8b built, not played (rc=$rc): $out"; fi
    mv "$b/start/garden/shed/treasure.txt" "$b/start/"
    out=$($SH "$b/check.sh" 2>&1); rc=$?
    if [ $rc -eq 0 ] && echo "$out" | grep -q "You made it"; then ok "T8c played to the end: You made it"; else bad "T8c played (rc=$rc): $out"; fi
  else
    bad "T8 template: build-your-own/check.sh is missing"
  fi
  rm -rf "$t"
}

# T9 shells: everything above under each shell we can find
for s in ${SHELLS:-bash dash busybox}; do
  if ! command -v "$s" >/dev/null 2>&1; then SKIP="$SKIP $s"; continue; fi
  # busybox runs its shell as "busybox sh"
  if [ "$s" = busybox ]; then run_tests "busybox sh"; else run_tests "$s"; fi
done

echo
[ -n "$SKIP" ] && echo "SKIPPED (not installed):$SKIP"
echo "$PASS passed, $FAIL failed"
[ $FAIL -eq 0 ]
