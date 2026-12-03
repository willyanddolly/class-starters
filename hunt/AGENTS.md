# AGENTS.md: hunt

Read `../AGENTS.md` first, if it's there. If this folder came on its own, the rules below are the ones that matter here.

## Walk-through
1. Ask what they have: their system, and whether they can open a terminal. On Windows, they need WSL or Git Bash (free) for these scripts; don't install anything for them.
2. No terminal yet? `play/play.html` opens in a browser and plays the same hunt on pretend folders. It plays the hunt as it comes in the kit, not changes made here, so leave the files in `play/` as they are.
3. Play first. Let them type `ls`, `cat`, `cd` and `cd ..` themselves, and find the clues themselves. Only hint if they ask: the kitchen note says to search the cookbook for the word "box".
4. When they're stuck in a long file, show `grep`, then `find`, in plain words.
5. They move the pencil home with `mv`, then run `sh ../check.sh` from `start-here`. Any route that gets the pencil into `pencil-cup` counts.
6. Build-your-own: help them set TREASURE and GOAL in `check.sh` first, run it and see "Not yet", then build rooms until a play-through says "You made it!".

## Rules here
- **Slow and one step at a time.** If they're lost, go back to `pwd`.
- **Let them play.** Don't solve the hunt for them, and don't run commands for them that they haven't read.
- **No sudo, no downloads, nothing outside this folder.** Keep `check.sh` read-only, and keep every script working only inside its own folder. Run `sh tests/run.sh` after any change to the scripts.
- **Read before running.** When they get a hunt from someone else, help them read its scripts first.
- **Care, not guarantees.** Never call anything "safe" or "secure", and never word anything as a challenge. People are in charge of their own computer: check what you paste, only run files you trust, keep the system updated.
- **Keep it on their computer.** Don't upload or publish anything. Don't open or play anything for them.
- **Their hunt is theirs.** Don't rewrite their rooms or clues unless they ask.
- Keep the scripts plain `sh` and beginner-readable, with comments on their own lines.
- No Willy or Dolly art or names in this kit.
