Build your own treasure hunt.

1. Decide what "done" looks like first. Open check.sh in an editor:
   TREASURE is the file the player has to find, GOAL is the room it goes back to.
   Run it:   sh check.sh
   It says "Not yet", because nothing is built. Good: now you know the goal.

2. Make the rooms:   mkdir start      then      mkdir start/garden      and so on.
3. Write a clue in each room (any editor works), so a player knows where to go next.
4. Hide the treasure deep inside, in a file with the TREASURE name.
5. Play it yourself, and move the treasure back to the GOAL room. Run   sh check.sh   again.
   "You made it!" means your hunt works. Hide the treasure again before you share it.
