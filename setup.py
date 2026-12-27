#!/usr/bin/env python3
"""Connect an app to its sputnik submodule. Safe to run again.

Run from anywhere: `python3 sputnik/setup.py`. The app is the folder that contains the submodule.
See decisions/2026-12-27-share-as-git-submodule.md.
"""

import json
import sys
from pathlib import Path

SPUTNIK = Path(__file__).resolve().parent

INSTRUCTIONS = """\
This app follows the sputnik house style. If `{name}/` is empty, run `git submodule update --init {name}`.

@{name}/core.md
"""

# Runs when the submodule may be missing, so it can't call a script inside it.
HOOK = """\
cd "$CLAUDE_PROJECT_DIR" || exit 0; [ -e {name}/core.md ] && exit 0; \
if git submodule update --init {name} >&2; \
then m='{name}/ was empty and has just been checked out. Read {name}/core.md now and follow it.'; \
else m='The house style in {name}/ is missing and could not be checked out. Tell the user before doing anything else.'; fi; \
printf '{{"hookSpecificOutput":{{"hookEventName":"SessionStart","reloadSkills":true,"additionalContext":"%s"}}}}' "$m"\
"""

STARTERS = {
    "spec.md": "",
    "tasks/index.md": "# Tasks\n",
    "tasks/done/index.md": "# Done\n",
    "decisions/.gitkeep": "",
}


def add_instructions(app, name):
    claude, agents = app / "CLAUDE.md", app / "AGENTS.md"
    # Claude Code ignores AGENTS.md when there's a CLAUDE.md that doesn't import it.
    uses_claude = claude.exists() and "@AGENTS.md" not in claude.read_text()
    target = claude if uses_claude else agents
    old = target.read_text() if target.exists() else ""
    if f"@{name}/core.md" not in old.splitlines():
        block = INSTRUCTIONS.format(name=name)
        target.write_text(block + ("\n" + old if old else ""))


def link_skills(app, name):
    links = app / ".claude" / "skills"
    links.mkdir(parents=True, exist_ok=True)
    prefix = f"../../{name}/skills/"
    for link in links.iterdir():
        # A skill that sputnik no longer has.
        if link.is_symlink() and str(link.readlink()).startswith(prefix) and not link.exists():
            link.unlink()
    for skill in sorted(SPUTNIK.glob("skills/*/SKILL.md")):
        link = links / skill.parent.name
        if link.is_symlink() and str(link.readlink()) == prefix + link.name:
            continue
        if link.exists() or link.is_symlink():
            print(f"Skipped skill {link.name}: the app has its own.", file=sys.stderr)
            continue
        link.symlink_to(prefix + link.name)


def add_hook(app, name):
    path = app / ".claude" / "settings.json"
    settings = json.loads(path.read_text()) if path.exists() else {}
    groups = settings.setdefault("hooks", {}).setdefault("SessionStart", [])
    command = HOOK.format(name=name)
    marker = f"git submodule update --init {name} "
    for group in groups:
        for hook in group.get("hooks", []):
            if marker in hook.get("command", ""):
                hook["command"] = command
                break
        else:
            continue
        break
    else:
        groups.append({"hooks": [{"type": "command", "command": command}]})
    path.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n")


def add_starters(app):
    for file, content in STARTERS.items():
        path = app / file
        if path.name == ".gitkeep" and path.parent.exists():
            continue
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)


def main():
    app, name = SPUTNIK.parent, SPUTNIK.name
    if not (SPUTNIK / ".git").is_file():
        sys.exit("Run this from an app that has sputnik as a git submodule; see README.md.")
    link_skills(app, name)
    add_hook(app, name)
    add_instructions(app, name)
    add_starters(app)
    print(f"Set up {app.name}. Now read {name}/core.md and follow it.")


if __name__ == "__main__":
    main()
