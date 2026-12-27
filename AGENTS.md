# Working on sputnik itself

These apply only when changing the sputnik repo, not when working in an app that includes it.

- This repo is public. Keep personal details (hostnames, names, addresses) out of it.
- Write a rule as a default plus its reason, so an agent can tell when it doesn't fit.
- Add a rule once a second app needs it. Prefer a skill to `core.md` unless it applies to nearly every session.
- Every app gets `core.md`, `skills/` and `setup.py`, so `setup.py` must stay safe to run again on an app set up by an older version.
- Run the tests with `python3 -m unittest discover tests`.
- `decisions/` is a decision log, in the format `core.md` describes.
