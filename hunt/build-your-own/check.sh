#!/bin/sh
# check.sh for your own hunt. Write this part first: decide what "done" looks like, before you build any rooms.
# Then build until a player can make it say "You made it!".
# Run it from this folder:   sh check.sh
# It only reads files; it doesn't change anything.

# --- what has to be true when someone plays your hunt to the end (change these two to fit your hunt) ---
# the file the player has to find
TREASURE="treasure.txt"
# the room it has to go back to (the first room of your hunt)
GOAL="start"
# ---

HERE=$(cd "$(dirname "$0")" && pwd)

if [ ! -d "$HERE/$GOAL" ]; then
  echo "Not yet: there's no $GOAL room. Make it with: mkdir $GOAL"
  exit 1
fi

if [ -f "$HERE/$GOAL/$TREASURE" ]; then
  echo "You made it! The $TREASURE is back in $GOAL."
  exit 0
fi

if [ -z "$(find "$HERE/$GOAL" -name "$TREASURE")" ]; then
  echo "Not yet: there's no $TREASURE hidden anywhere in $GOAL."
  exit 1
fi

echo "Not yet: the $TREASURE is hidden, but it isn't back in $GOAL."
exit 1
