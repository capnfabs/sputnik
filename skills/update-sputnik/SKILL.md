---
name: update-sputnik
description: Update this app to the latest sputnik house style, and bring the app in line with what changed. Use when the user asks to update, upgrade or pull in sputnik or the house style.
---

# Update sputnik

1. If `git -C sputnik status --short` shows changes, stop and ask the user what to do with them.
2. Note the current version: `git -C sputnik rev-parse HEAD`.
3. Run `git submodule update --remote sputnik`, then `python3 sputnik/setup.py`.
4. Read what changed: `git -C sputnik log -p <old>..HEAD -- core.md skills decisions`. If nothing did, say so and stop.
5. Compare the app with each changed rule. Tell the user which changes affect it and what you'd do about each, and ask before changing the app's code. Where the app should stay different, record why in its `decisions/`.
