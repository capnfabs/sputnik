# Describe home-network apps in a `houseplant` skill

Decision-maker: human

Apps that run on a Raspberry Pi at home share defaults that don't suit other apps: one home, no login, data stays local. They're in a skill rather than `core.md` because most sessions don't need them. The skill covers how to design the app, and leaves deploying to n1's own `deploy-to-rpi` skill so that the two don't drift apart. Backups and failure alerts belong in n1, not in each app.

A 'houseplant app' is described here:
- https://hannahilea.com/blog/houseplant-programming/
- https://www.robinsloan.com/notes/home-cooked-app/

Some apps may be published externally as a read-only static copy. An app is published whole or not at all, which is simpler than tracking which pages are private. The tool that makes the copy doesn't exist yet, so the skill lists what an app must be able to do, and leaves the interface open until the tool is built.
