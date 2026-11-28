# hello.py: your first script. It prints a greeting.
#
# How to run it (in a terminal, from inside this folder):
#     python3 hello.py
# On Windows, if "python3" isn't found, "py hello.py" does the same thing.
#
# A script is a plain text file of instructions that the computer follows from the
# top to the bottom. Python reads this one line at a time.
#
# The two lines in capitals below are SETTINGS. They come first so you can find them.
# A setting is a name with a value after the = sign:
#     NAME = "friend"      words go inside quotes
#     TIMES = 3            a number has no quotes
# Change a value, save the file, run it again, and the output changes. That's the whole method.
#
# Anything after a # on a line is a comment: a note for people. Python skips it.

NAME = "friend"       # who to greet. Try your own name (keep the quotes).
TIMES = 3             # how many greetings. Try 1, or 10.

# ---- Everything below uses the settings. You can read it, and you don't have to change it. ----

for count in range(TIMES):                            # do the next line once for each number: 0, 1, 2...
    print("Hello,", NAME + "!", "(greeting", count + 1, "of", str(TIMES) + ")")   # print puts words on the screen
