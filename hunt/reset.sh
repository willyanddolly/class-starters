#!/bin/sh
# reset.sh: puts the hunt back the way it started. Your hunt progress goes away; nothing else does.
# Run it from the hunt folder:   sh reset.sh
# It only changes the start-here folder next to it, and it refuses to run anywhere that isn't a hunt folder.
# This file also builds the hunt: every room and clue is written below, so you can read how it's made.

HERE=$(cd "$(dirname "$0")" && pwd)
if [ ! -f "$HERE/.hunt" ]; then
  echo "This only works inside the hunt folder (the one with check.sh, reset.sh and .hunt in it)."
  exit 1
fi
cd "$HERE" || exit 1

# the old hunt goes, a fresh one is built
rm -rf start-here
mkdir start-here start-here/pencil-cup start-here/kitchen start-here/attic start-here/garden start-here/garden/shed

cat > start-here/README.txt <<'END'
Welcome to the hunt!

Somebody lost their pencil. Find it, and put it back in the pencil cup.

  ls              shows what's in the room you're in
  cat note.txt    reads the note
  cd kitchen      walks into the kitchen
  cd ..           walks back out, one room up
  pwd             says where you are

Start by reading note.txt.
When you think you're done, check from here with:   sh ../check.sh
END

echo "Last time I had my pencil, I was baking. Try the kitchen." > start-here/note.txt
echo "The pencil lives here. Right now the cup is empty." > start-here/pencil-cup/README.txt

cat > start-here/kitchen/note.txt <<'END'
I wrote down where I put the pencil, somewhere in the cookbook.
It's a long book. You don't have to read every page:
grep can search a file for a word. Search the cookbook for the word box.
END

# the cookbook: 320 pages of recipes, with one line that says where the pencil is
i=1
while [ $i -le 320 ]; do
  case $((i % 8)) in
    0) dish="pancakes: flour, milk, one egg, a pinch of salt" ;;
    1) dish="tomato soup: tomatoes from the garden, an onion, a little butter" ;;
    2) dish="toast: bread, and patience" ;;
    3) dish="lemonade: lemons, water, sugar, lots of ice" ;;
    4) dish="rice: one cup of rice, two cups of water, a lid" ;;
    5) dish="banana bread: three old bananas, flour, sugar, an egg" ;;
    6) dish="scrambled eggs: eggs, a fork, a low flame" ;;
    7) dish="popcorn: corn, a pot with a lid, a shake now and then" ;;
  esac
  echo "Page $i. $dish" >> start-here/kitchen/cookbook.txt
  if [ $i -eq 213 ]; then
    echo "Note to self: I put my pencil in the attic, in the box: crayon" >> start-here/kitchen/cookbook.txt
  fi
  i=$((i + 1))
done

echo "So many boxes up here. Which one did the cookbook say?" > start-here/attic/note.txt
for b in button feather marble ribbon teacup; do
  mkdir "start-here/attic/box-$b"
  echo "Just a $b. No pencil in this box." > "start-here/attic/box-$b/$b.txt"
done
mkdir start-here/attic/box-crayon
echo "A yellow pencil, a little chewed at one end. Found it!" > start-here/attic/box-crayon/pencil.txt
cat > start-here/attic/box-crayon/note.txt <<'END'
Found it? The pencil goes back in the pencil cup, in start-here.
mv moves a file. End the room's name with / to move it into that room:
  mv pencil.txt ../../pencil-cup/
.. is one room up, so ../.. is two rooms up: the attic, then start-here.
END

echo "Just tomatoes out here. The pencil isn't in the garden." > start-here/garden/note.txt
echo "A rake and a watering can. To get back, type cd .. twice." > start-here/garden/shed/note.txt

echo "The hunt is ready. Type:  cd start-here"
