# Updating Python Me Muse Discord (Beta)

To migrate an older installation, stop its local watchdog and remove its active Muse hooks before switching code. Old processes and hooks keep the behavior of the version they started with. Copy your private config and persona into the new installation and check them before starting it. Preserve or transfer runtime data only if you need existing reminders or conversation state.

- If the Discord bot token has been shared in chat, reset it in the Discord Developer Portal and enter the new value at the hidden local setup prompt in [SETUP.md](SETUP.md).
- Run `python3 bin/settings.py validate` and review existing server, channel, DMs and reply settings. The fresh-install defaults apply to a new config. Older settings are loaded for compatibility.
- Keep the token, config with Discord IDs, local logs, state, queue files and backups out of Git. If an older install left usage-stat files, you can delete those files locally after stopping it.
- If you enabled the Muse worker deliberately, regenerate its prompt with `python3 bin/render-worker-prompt.py --media none` before starting the reviewed hooks again.

Use commits or releases you have reviewed from your Python Me repository. Keep the update check disabled for a deployment that should communicate only with Discord.

For an update you initiate locally, verify that `origin` points to the Python Me repository first. List stable releases:

```bash
git ls-remote --tags --refs origin 'v*' | sed 's#.*refs/tags/##' \
  | grep -E '^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$' \
  | sort -V | tail -1
```

Fetch a specific tag and inspect it before applying it:

```bash
TAG=vX.Y.Z
git fetch --no-tags origin tag "$TAG"
git describe --tags --match 'v[0-9]*' --abbrev=0 2>/dev/null || echo unreleased
git log --oneline HEAD.."$TAG"
git diff --stat HEAD "$TAG"
```

When the changes have been reviewed, use `git merge --ff-only "$TAG"` in a clean checkout. A deployment with local commits should review the merge separately.

## Optional integrations

These switches are read from the local process environment. Only the exact value `1` enables a switch, and Discord users cannot set them.

| Switch | Effect |
| --- | --- |
| `MUSE_DISCORD_ENABLE_MUSE_WORKER` | Allows configured Muse hooks to export work and watchdog alerts to their configured chat. |
| `MUSE_DISCORD_ENABLE_WEB_WATCHES` | Allows the monitor to publish owner-DM web watch requests and the checker hook to hand their text to the external checker. Set it in both processes only for this feature. |
| `MUSE_DISCORD_ENABLE_SHARED_MEMORY` | Allows the worker's memory controls and, when `memory.save_dms` is on, allows owner-DM facts to be saved into the configured Muse memory file. |
| `MUSE_DISCORD_ENABLE_EXTERNAL_MEDIA` | Adds a short allowlist of external media providers to the Discord CDN download policy. |
| `MUSE_DISCORD_ENABLE_PLUGINS` | Allows locally installed, configured plugins to run in the monitor process with its permissions. |
| `MUSE_DISCORD_ENABLE_UPSTREAM_CHECKS` | Allows the watchdog to contact the configured Git origin when `updates.notify` is on. Use it only with a reviewed Python Me origin. |
