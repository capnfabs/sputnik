# sputnik

fabian's rules as to how agents should build apps. Apps include this repo as a git submodule.

## Agents: add sputnik to an app

Do this when the user asks to build an app using sputnik, or to add sputnik to an existing one. From the root of the app's repo (for a new app, make a folder and run `git init` first):

```bash
git submodule add https://github.com/capnfabs/sputnik sputnik
python3 sputnik/setup.py
```

Then:

1. Read `sputnik/core.md` and follow it. It loads by itself from the next session on, but not in this one.
2. For a new app, ask the user to fill in a `spec.md`. interview the user about what it should do before writing code.

`setup.py` is safe to run again. It:

- imports `core.md` from `AGENTS.md` (or from `CLAUDE.md`, if that's what the app uses)
- links each of the `skills/` into `.claude/skills/`
- adds a Claude Code hook that checks out the submodule when it's missing, as in a new clone or worktree
- creates `spec.md`, `tasks/` and `decisions/` if they don't exist

## What's here

- `core.md`: rules loaded in every session. Keep it to about a page.
- `skills/`: guidance loaded only when it's relevant, such as how to build a web UI. Each is a folder with a `SKILL.md`.
- `decisions/`: why sputnik is the way it is.

To update an app, tell an agent there to "update sputnik".
