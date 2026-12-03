#!/bin/sh
# check.sh: says whether the hunt is done. It looks at where the pencil is, not at what you typed,
# so any way you got it there counts.
# Run it from the hunt folder:   sh check.sh     (or from start-here:   sh ../check.sh)
# It only reads files; it doesn't change anything.

HERE=$(cd "$(dirname "$0")" && pwd)
if [ ! -f "$HERE/.hunt" ]; then
  echo "This only works inside the hunt folder (the one with check.sh, reset.sh and .hunt in it)."
  exit 2
fi

if [ -f "$HERE/start-here/pencil-cup/pencil.txt" ]; then
  echo "You made it! The pencil is back in the pencil cup."
  exit 0
fi

if [ ! -d "$HERE/start-here" ]; then
  echo "Not yet: the start-here folder is missing. Bring it back with: sh reset.sh"
  exit 1
fi

echo "Not yet: the pencil isn't back in the pencil cup."
echo "Hint: the note in the kitchen says where to look."
exit 1
