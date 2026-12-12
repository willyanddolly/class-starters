#!/usr/bin/env python3
"""Copy each class folder's skills from .agents/skills/ to .claude/skills/, so every helper finds the same steps.

    python3 tools/sync-skills.py          (from the kit's top folder)
    python3 ../tools/sync-skills.py       (from inside a class folder)

Most helpers (Codex, Gemini CLI, OpenCode, Copilot, Cursor, Pi) read .agents/skills/; Claude Code reads .claude/skills/.
Both are real folders, not links, because links often arrive on Windows as plain text files.
Change a skill in .agents/skills/, then run this. It only copies inside the kit; nothing else is touched.
"""
import shutil
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent

for src in sorted(KIT.glob("*/.agents/skills")):
    dst = src.parent.parent / ".claude" / "skills"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    print(f"{dst.relative_to(KIT)}: {len(list(dst.glob('*/SKILL.md')))} skills, same as {src.relative_to(KIT)}")
