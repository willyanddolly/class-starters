# Intent: class-starters

*What this kit is for, what it must never become, and how people and agents use it. Read this first.*

*Last approved: 2026-11-28, names removed for the public release (W&D Q1518); first written 2026-11-11.*

## Purpose
The starter files from the Willy and Dolly training classes, in one place: one folder per class, each file small enough to read in a minute and change in another. Anyone who watched a class (or didn't) can copy the folder, change one number, and see what happens, on the computer they already have, for free.

## Non-goals
- No Willy or Dolly characters, strips or art. The kit uses its own plain shapes (W&D Q828).
- No paid services, accounts or cloud steps in the default path.
- No build system, no npm, no GPU. Python 3 standard library, a browser, and free command-line tools.
- Not a course on its own. The classes explain; the kit is where you try.
- Not a tool pitch. Commercial products stay unnamed unless the maintainers approve a specific mention.

## Invariants
1. Every starter file runs as shown in its folder's README, from a clean copy.
2. Nothing in the kit uploads or publishes anything.
3. Every SVG in the kit passes `tools/check-svg.py`.
4. Each folder names the tools it uses and a few free alternatives.
5. Private until the maintainers' go. A public repo is a separate decision (W&D Q828).

## Sources of truth
- **The classes** (`~/Projects/wd-classes`): what each starter teaches and the exact try-it lines.
- **W&D research files** (`research19b`, `research20b`, `research22`): licenses and alternatives.
- **This file:** purpose and boundaries. The maintainers edit it.

## Working rules
- Read this file before proposing work.
- When a class's starter file changes, change it here too, and re-run the clean-copy test (`tools/clean-copy-test.sh`).
- Mark plans DECIDED or OPEN; only the maintainers decide.
