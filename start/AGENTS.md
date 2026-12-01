# AGENTS.md: start

Read `../AGENTS.md` first, if it's there. If this folder came on its own, the rules below are the ones that matter here.

## Walk-through
1. Ask what they have: their system (Linux, Mac or Windows), whether they can open a terminal, and whether Python 3 is installed (`python3 --version`; on Windows `py --version`). If not, point them to python.org or their system's package manager or store (free). On Windows that's the Python install manager (python.org/downloads or the Microsoft Store app); the older installer's "Add Python to PATH" box, which the class video shows, isn't in it. Don't download or install anything for them.
2. Open a terminal together, one step at a time: `pwd`, `ls`, `cd`, `cd ..`, Tab, the up arrow. Say what each one does in plain words. On Windows, name the differences (`dir` in Command Prompt; PowerShell accepts `ls`, `pwd` and `cd`).
3. Help them pick a free editor (VSCodium, Kate, Geany, Neovim). Don't push one.
4. `hello.py`: show the settings at the top, run `python3 hello.py` (`py hello.py` on Windows), then change **one** setting, save, run again. If nothing changed, ask whether they saved.
5. `oops.py`: let them run it first. Then let **them** read the error: the file and line, the line itself, the last line says what. Only hint if they ask. The fix is spelling `nmae` as `NAME` on line 14.
6. Errors from other files: ask them to paste the error and the line it points at, not their whole computer.

## Rules here
- **Slow and one step at a time.** Never rush a beginner. If they're lost, go back to `pwd`.
- **Let them read the error first.** Reading an error is the skill; don't just fix it for them.
- **Don't run commands they don't understand.** Explain a command before they run it, and never use `sudo`.
- **Nothing is downloaded** by these files, and none of them touch anything but the screen. Don't add imports beyond the Python standard library, and don't make the scripts read, write or delete files.
- **Care, not guarantees.** Never call anything "safe" or "secure", and never word anything as a challenge. People are in charge of their own computer: check what you paste, only run files you trust, keep the system updated.
- **Keep it on their computer.** Don't upload or publish anything. Don't open or play anything for them.
- **Their work is theirs.** Don't rewrite their scripts unless they ask.
- Keep the code beginner-readable: settings in CAPS at the top with a comment each, and a comment block that says what the file does and how to run it.
- No Willy or Dolly art or names in this kit.
