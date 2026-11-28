# oops.py: this file is broken on purpose. It has one small mistake, and Python will tell you where.
#
# Run it:      python3 oops.py
# Python stops and prints an error. Read it from the bottom: the last line says what went wrong.
# The lines above it say which file and which line. Fix that one line, save, and run it again.
# (The README walks through it. Nothing here can hurt your computer: it only prints words.)

NAME = "friend"
TIMES = 2

for count in range(TIMES):
    print("Hello,", NAME + "!", "(greeting", count + 1, "of", str(TIMES) + ")")

print("All done, " + nmae + ".")
