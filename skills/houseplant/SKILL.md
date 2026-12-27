---
name: houseplant
description: How to design and build a "houseplant", or "home-cooked" app, one that lives on a Raspberry Pi in one home and is only reachable on the local network. Use when planning, building or changing a web app, service or scheduled job that runs on the Pi or home network, when the user says "houseplant" or "home-cooked", when a repo has a deploy.toml, or when the user wants to publish a read-only copy of such an app.
---

# Houseplant apps

A houseplant app lives in one home and stays there. It runs on a Raspberry Pi on the local network, with or without a UI: a scheduled job counts too.

## Defaults

- **One home, one instance.** Don't build for multiple households, user accounts or scale. Prefer simple local storage, such as SQLite or files.
- **Fixed location.** Set the timezone, coordinates and the like once, in config. Don't add location pickers or per-user timezones. Keep real addresses and coordinates out of a public repo.
- **Data stays home.** Keep data on the Pi. Don't add a hosted database, cloud storage, analytics or anything else that sends data out unless explicitly asked to do so.
- **Works without internet.** Bundle fonts, scripts and styles rather than loading them from a CDN, and leave `internet` off in `deploy.toml`. If the app's purpose needs the internet, turn it on, and keep everything else working when the connection is down. Treat 'internet' as an optional enhancement unless it really isn't.
- **No login.** Being on the network is enough. That includes guests and every other device on the wifi, so ask the user about protection if the app shows sensitive data or can do something risky, such as unlock a door.
- **Any stack that fits the Pi.** Everything must run on ARM64 Linux, without containers, and be light on memory because apps share the Pi.

## Deploying

Deploy with [n1](https://github.com/capnfabs/n1), following its `deploy-to-rpi` skill. Check that `n1 --help` works and that the skill is available. If either is missing, ask the user whether to install n1: clone the repo and run `make install` in it, which sets up both. The skill becomes available in the next session; until then, read `skill/deploy-to-rpi/SKILL.md` in the clone.

Backups and failure alerts are n1's job, so don't build them into each app. n1 has neither yet: tell the user if losing the app's data, or a job failing silently, would matter.

## Access from outside

Never expose an app to the internet through a port forward, public proxy or tunnel: it has no login. There are two acceptable routes:

- **Tailscale**, for the user's own devices. n1 doesn't properly support it yet. Don't work around that in an app.
- **A public read-only snapshot**, below.

## Public read-only snapshots

Only applies when the user says an app should be readable from outside. Don't bring it up yourself.

A separate tool will put the app in a temporary maintenance mode, fetch every path and publish the results as a static site. The tool doesn't exist yet, so its interface isn't settled: meet these requirements, but don't invent a protocol or build the tool inside the app.

- **The app can list all its paths**, including assets and pages that depend on data. Generate the list from the routes and data, because a hand-kept one goes stale.
- **The app can turn off writes temporarily**, including those from its scheduled jobs, so that all pages show the same state. Reads keep working. This makes atomicity / consistency easier.
- **The path alone decides the page.** A static site ignores query parameters, so use `/plants/fern` and `/log/page/2`, not `?id=fern` or `?page=2`. Pages can't depend on cookies or headers either. Search and filtering have to run in the browser, or have a path for each result.
- **Reading needs only GET, and GET never changes anything.** Pages must be usable without the server, so hide or disable editing controls in a snapshot.
- **The whole app becomes public.** There is no private part. If it holds anything the user wouldn't publish, tell them, and don't make it available as a snapshot.

Test these: fetch every listed path with writes off, and check that each succeeds, that internal links lead only to listed paths, and that nothing was written.
