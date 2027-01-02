# sputnik: house style

- These are defaults. The app's own `AGENTS.md`, `CLAUDE.md` and `decisions/` win where they differ. If you depart from a default, record why in the app's `decisions/`.
- `sputnik/` is a submodule shared by several apps. Don't edit it from inside an app; suggest the change to the user instead.

## Project management

- `spec.md` contains the core program specification.
- `tasks/` is a lightweight task tracker, use `tasks/index.md` as the hub and create _new_ tasks as separate markdown files there. The index exists as a means to give humans a way to prioritise and group tasks. Keep task descriptions extremely concise; prefer having to rediscover things to dumping agent-produced context. _Human-supplied_ context is invaluable and as much as possible should be included.
- `decisions/` contains a decision log, each entry is `yyyy-mm-dd-$summary.md`. Each shouldn't be more than two paragraphs long, but prefer to be concise. Tag each with a line that says "Decision-maker: human | agent (unreviewed) | agent (reviewed)" (choose one).
- Keep stale knowledge out of the way of search:
  - When a task is done, move its file to `tasks/done/`. Don't create a `tasks/done/index.md`, we don't need to prioritise or group done tasks.
  - When a decision replaces an earlier one, move the old entry to `decisions/superseded/` and end it with "Superseded by `<new entry>`". If it only changes part of one, fix that part in place and point to the new entry.
  - Link a decision from the code it governs, in a module or item doc comment.
- Always ask permission before editing `/README.md` or `/spec.md`.
- Never ask to commit.
