# start: First Steps

The first folder to try if you've never used a terminal. Two small Python files, and a README that walks you through the four moves every other folder in this kit asks for: **open** a terminal, **find** your way to a folder, **change** a file in an editor, **run** it, and read the error if it complains.

You don't need to be a programmer. You need those four moves.

## What's here
| File | What it is |
|---|---|
| `hello.py` | Prints a friendly greeting. **Its settings are at the top** (`NAME`, `TIMES`). Read the comment block first. |
| `oops.py` | Broken on purpose, by one small mistake. Run it, read the error, fix the line. |
| `AGENTS.md` | Rules for an AI helper working with you here. |

Both scripts use only what comes with Python 3. Nothing is downloaded, nothing goes on the internet, and they only print words on the screen.

## 1. Open a terminal
**A terminal** is the window where you type commands and press Enter. To open one:
- **Linux:** your app menu's "Terminal" (on many desktops, Ctrl+Alt+T).
- **Mac:** Applications → Utilities → Terminal.
- **Windows:** the Start menu, then "Terminal" (or "Windows PowerShell").

You'll see a **prompt**: a short line that ends where you type, often with a `$`, a `%` or a `>`. It's waiting for you. Type a command, press Enter, and read what comes back. Nothing happens until you press Enter.

Try it:
```
pwd
```
`pwd` means "print working directory": it prints the folder the terminal is in right now. (A *directory* is just a folder.)

## 2. Find your way around
Folders sit inside folders, like a tree. The terminal is always "standing" in one of them. These commands move you around:

| Type | What it does |
|---|---|
| `pwd` | Shows the folder you're standing in. |
| `ls` | Lists what's in it. |
| `cd NAME` | Goes into the folder called NAME. (`cd` means "change directory".) |
| `cd ..` | Goes up one folder, back out. (The two dots mean "the folder above".) |

Two shortcuts that save a lot of typing:
- **Tab** finishes a name for you. Type `cd cla`, press Tab, and it fills in `class-starters` if that's the only match. Press Tab twice to see the choices.
- **The up arrow** brings back the last command you typed. Press it again for the one before. Change it if you like, then press Enter.

**On Windows:** PowerShell (the "Terminal" or "Windows PowerShell" above) understands `ls`, `pwd` and `cd` the same way, so everything above works. The older Command Prompt (`cmd`) doesn't have `ls` or `pwd`: use `dir` to list a folder and `cd` alone to show where you are. Folder names there use backslashes (`C:\Users\you\class-starters`), and `cd ..` still goes up one.

Now go to this folder. Copy the kit somewhere of your own first, then:
```
cd class-starters
cd start
ls
```
You should see `README.md`, `hello.py`, `oops.py` and `AGENTS.md`. (On Windows Command Prompt, use `dir` instead of `ls`.) If you went too far, `cd ..` takes you back. Every command below is run from inside `start`. If you're not sure where you are, `pwd`.

If you'd rather not type the path, many terminals let you drag the folder onto the window to fill it in.

## 3. Get Python 3 (once)
Python is a free programming language, and the scripts here are written in it. Check whether you already have it:
```
python3 --version
```
It should print something like `Python 3.12.3`. Any 3.x is fine. If the terminal says `python3` isn't found:
- **Linux:** it's very likely there already. If not, your system's package manager or software store has it (look for "python3").
- **Mac:** download it from python.org, or install it with a package manager such as Homebrew.
- **Windows:** get the **Python install manager**, free from python.org/downloads or the Microsoft Store app (they're the same). Install it, then open a **new** terminal and type `python --version` (or `py --version`). On Windows the command is `python` or `py`, not `python3`. If neither is found, the "Troubleshooting" part of Python's Windows page helps: https://docs.python.org/3/using/windows.html. (Older Python installers asked you to tick "Add Python to PATH"; the class video shows that one. If yours asks, tick it.)

Python is free and open source (the Python Software Foundation license, which allows free use). You're in charge of your computer: install it from python.org or your system's own store, not from a link someone sent you.

## 4. An editor (once)
A **code editor** is a program for changing text files, with a few helpers for code (colors, line numbers). You can use any plain text editor, but these are made for it, and they're free and open source:

- **VSCodium** (what we use, from vscodium.com; MIT license): a community build of the same editor engine many people know, without the extras that send usage data. It runs on Linux, Mac and Windows.
- **Kate** (kate-editor.org; LGPL/GPL): friendly, and on Linux, Mac and Windows.
- **Geany** (geany.org; GPL): small and quick.
- **Neovim** (neovim.io; Apache 2.0): runs inside the terminal. Powerful, but it takes a little learning, so it's one for later.

Any of them will do for this folder. To open the folder in VSCodium: File → Open Folder, and choose `start`. The files appear on the left; click `hello.py` to open it. In other editors, File → Open and pick the file.

## 5. Run it, change a setting, run it again
In the terminal, inside `start`:
```
python3 hello.py
```
(On Windows, `py hello.py` also works.) You should see three lines:
```
Hello, friend! (greeting 1 of 3)
Hello, friend! (greeting 2 of 3)
Hello, friend! (greeting 3 of 3)
```
Now open `hello.py` in your editor. Near the top are the two settings:
```
NAME = "friend"
TIMES = 3
```
Change `friend` to your own name (keep the quotes) and `3` to `2`. **Save the file** (Ctrl+S, or Cmd+S on a Mac). Saving matters: the terminal runs what's on disk, not what's on your screen. Then run it again. A quick way: press the up arrow in the terminal to bring back `python3 hello.py`, then Enter.

If nothing changed, you probably didn't save.

## 6. Break it, read the error, fix it
`oops.py` has one mistake on purpose. Run it:
```
python3 oops.py
```
It prints two greetings, then stops with this:
```
Traceback (most recent call last):
  File "/path/to/start/oops.py", line 14, in <module>
    print("All done, " + nmae + ".")
                         ^^^^
NameError: name 'nmae' is not defined
```
(The path on the second line will be your own. Newer Python versions add the `^^^^` marker under the word; older ones leave it out.)

An error looks scary and is actually a helpful note. Read it in three steps:
1. **The file and line:** `File ".../oops.py", line 14`. That's where Python got stuck.
2. **The line itself,** printed just below.
3. **The last line says what:** `NameError: name 'nmae' is not defined`. Python is telling you it has never heard of a name `nmae`.

Look at line 14. Higher up, the script made a name called `NAME`. Here it was typed `nmae`, with the letters swapped. Open `oops.py` in your editor, fix the spelling to `NAME`, save, and run it again. This time it ends with `All done, friend.`

Mistakes like this are normal. Everyone who writes code makes them every day, and reading the last line first is how people fix them. (To try again, put the typo back. The error will come back too.)

## 7. Asking a helper about an error
If you use a helper, like an AI assistant, you can paste an error into it and ask what it means. A few habits help:
- **Paste the error, and the one line it points at. Not your whole computer.** Don't paste passwords, keys, private files, or anything you wouldn't show a stranger.
- **Read what it suggests before you run anything.** If it tells you to run a command you don't understand, ask it to explain first. Helpers can be wrong, so check, and only run what you trust.
- Try reading the last line yourself first. You'll get faster.

If your helper reads this kit, point it at `AGENTS.md`.

## Try it
1. Change `NAME` to your own name. Save. Run.
2. Set `TIMES = 1`, then `TIMES = 10`. Save, run each.
3. Change the words inside the quotes in the `print` line (for example `Hello,` to `Welcome,`). Save, run.
4. Use `ls` to see the files, `cd ..` to go up, then `cd start` to come back, and run it again from there.
5. Run `oops.py`, fix it, then break it a different way (delete one quote mark) and read what the error says.
6. Press the up arrow three times. What do you get?

## Tools we used, and others
We used **Python 3** and **VSCodium**. Other free ones that do the same job: for the editor, Kate, Geany and Neovim (above); for the language, whatever Python 3 your system's package manager offers is fine.

## A note of care
You're in charge of your own computer. These files only print words, and we've set them up not to download or change anything, but that's one more layer of care, not a guarantee. A few good habits: check what you paste into a terminal before you press Enter, only run files you trust, and keep your system and your editor updated.
