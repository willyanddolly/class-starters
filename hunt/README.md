# hunt: Make a Terminal Treasure Hunt

Rooms are folders. Things are files. First you play a short treasure hunt in your terminal, and then you build one for somebody else.

New to the terminal? Do `../start` (First Steps) first: it shows how to open a terminal and move between folders.

## What's here
| File | What it is |
|---|---|
| `start-here/` | The hunt. Somebody lost their pencil. |
| `check.sh` | Says whether the hunt is done. It looks at where the pencil ended up, not at what you typed, so any way you got there counts. |
| `reset.sh` | Starts the hunt over. It's also the recipe for the hunt: every room and clue is written in it. |
| `build-your-own/` | An empty hunt for you to build, with its own `check.sh`. |
| `play/play.html` | A practice terminal: open it in your browser to try the hunt before you've set up a terminal. It works on pretend folders inside the page; it doesn't touch your files or use the internet. |
| `tests/run.sh` | The kit's own tests (for the curious; you don't need them to play). |
| `AGENTS.md` | Rules for an AI helper working with you here. |

These are plain shell scripts. They only read and change files inside this folder, nothing is downloaded, and they never ask for your password. A script is a program, so read it before you run it, these ones included.

**No terminal set up yet?** Open `play/play.html` in your browser (double-click it). It's the same hunt in a practice terminal that knows a few commands. When you're ready, play the real one here.

**Open a terminal in this folder:**
- **Linux:** open a terminal (Super + Enter on Omarchy; Ctrl + Alt + T on many others, like Ubuntu). Type `cd` and a space, drag the `hunt` folder onto the terminal window, and press Enter. Or right-click the folder and choose "Open in Terminal", if your desktop has it.
- **Mac:** open Terminal (in Applications, Utilities), type `cd` and a space, drag the `hunt` folder onto the Terminal window, and press Enter.
- **No dragging?** Type the folder's path instead, for example `cd ~/Downloads/class-starters/hunt` (yours may be somewhere else).
- **Windows:** install Git for Windows (free; it comes with Git Bash), right-click the `hunt` folder and choose "Open Git Bash here" (on Windows 11 it's under "Show more options"; some versions say "Git Bash Here"). WSL works too. Either way, the commands here work the same as on Linux and Mac. Plain PowerShell or Command Prompt won't: they don't have `grep`, `head` or `sh`.

**A typo?** The terminal says "No such file or directory". Check the spelling: capital letters count too. The Tab key finishes a name for you.

## 1. Play one
Go into the hunt and look around:
```
cd start-here
ls
cat README.txt
cat note.txt
```
| Type | What it does |
|---|---|
| `ls` | Lists what's in the room (the folder) you're in. |
| `cat FILE` | Shows what's in a file. |
| `cd NAME` | Walks into a room. `cd ..` walks back out, one room up. |
| `pwd` | Says where you are. |

Lost? `pwd` tells you where you are, and `cd ..` takes you up a room.

## 2. Search like a detective
Some files are too long to read. Let the terminal search for you:
| Type | What it does |
|---|---|
| `grep WORD FILE` | Shows every line in FILE that has WORD in it. |
| `find . -name NAME` | Finds a file called NAME in this room and every room inside it. |
| `head FILE`, `tail FILE` | The first ten lines, the last ten lines. |
| `wc -l FILE` | Counts the lines. |
| `A \| B` | The pipe: hands what A prints to B. `cat cookbook.txt \| grep box` is the same search as `grep box cookbook.txt`. |

When you've found the pencil, move it home with `mv` ("move"): `mv pencil.txt` and then where it goes. `..` means "the room above", so `../../pencil-cup/` is two rooms up, then into the pencil cup.

Then check, from `start-here`:
```
sh ../check.sh
```
"Not yet" means keep going; it says what's missing. "You made it!" means you did. Want to play again? From the hunt folder: `sh reset.sh`.

## 3. Build your own
```
cd build-your-own
cat README.txt
```
You make the rooms with `mkdir`, write the clues in any editor (VSCodium, Kate, Geany, nano: all free) and hide a treasure. `cp` copies a file, `mv` moves or renames one.

Save each clue as plain text, with a name like `clue.txt`, right inside its room's folder. Two things to watch for:
- **Mac TextEdit** saves rich text at first. Choose Format, Make Plain Text before you save.
- **Windows** can hide the end of a name, so `clue.txt` turns into `clue.txt.txt`. Type `ls` in the room to see the real name.

## 4. Write the check first
Before you build any rooms, open `build-your-own/check.sh` and decide what "done" looks like: which file is the treasure, and which room it has to come back to. If your treasure has another name, change it there. Run it:
```
sh check.sh
```
It says "Not yet", because nothing's built. That's the point: now you know what you're building toward. Build rooms, hide the treasure, then play your own hunt until it says "You made it!". Then put the treasure back where you hid it, for the next player.

Programmers call this test-first: write the check, watch it say no, then build until it says yes.

## Sharing your hunt
Zip the `build-your-own` folder and send it. When someone sends you a hunt, open its `check.sh` in an editor and read it before you run it. A check is a program. Read it like one. Words to look for: `rm` deletes, `curl` and `wget` download, `sudo` runs a command with full power over your computer (that's why it asks for your password). Our `reset.sh` has one `rm`: it clears `start-here` before it builds it fresh, and it never touches `build-your-own`. You're in charge of your own computer: only run files you trust.

## Other ways to do this
- **Other shells:** bash, zsh (Mac's default), fish, and PowerShell on Windows all have their own way of doing `ls`, `cd`, `grep` and `find`. The scripts here are written for plain `sh`, which bash and zsh both run.
- **Other places to practice, free:** OverTheWire's Bandit (a beginner game you play over SSH), bashcrawl (a dungeon where rooms are folders), Command Line Murders (a mystery in plain files), and Terminus (a text adventure from MIT). Links are in the class description.

If you already have a way of making things that works for you, keep it.
