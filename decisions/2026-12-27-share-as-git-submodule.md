# Share sputnik with apps as a git submodule

Decision-maker: human

Apps include sputnik as a submodule, so each pins a version and takes on new rules deliberately, and all apps work the same way. We passed over `git subtree`, where local edits are easy to miss, and importing from a shared folder on one machine, which can't be pinned and doesn't reach other machines.

The cost is that new clones and worktrees start with an empty `sputnik/`, and an agent would carry on without the rules. `setup.py` therefore adds a session-start hook that checks out the submodule. Agents other than Claude Code only get a note in `AGENTS.md`.
