# Set up Python Me Muse Discord (Beta)

Run the bot on a machine you control, using a dedicated Linux or Termux account where supported. Give the bot access only to Discord channels you want it to process. Keep the checkout and its runtime files private.

## 1. Install dependencies

From the directory containing this file, run:

```bash
chmod 700 .
bash bin/install.sh
```

Python 3.10 or later and `jq` are required. If the installer creates `.venv`, use `.venv/bin/python3` for the Python commands below.

## 2. Create and connect the Discord application

1. Open the [Discord Developer Portal](https://discord.com/developers/applications), create an application and choose a bot name.
2. In **Bot**, reset the bot token and copy it. If a token has ever been pasted into chat or committed to Git, reset it before continuing.
3. Run the command below in your own private terminal. Enter the token at its hidden prompt. Keep it out of chat, screenshots, terminal commands and editor logs.

```bash
python3 bin/connect-discord.py --name "Python Me Bot"
```

Setup verifies the token with Discord and saves it to `~/.config/muse-discord/bot_token` with mode 600. The token may also be supplied from a private local file using `--token-file PATH`. A valid drop-off file is consumed. `--saved` rechecks a token already stored.

Follow any `OWNER STEP` lines in the Developer Portal. Enable **Message Content Intent** when requested. Keep **Interactions Endpoint URL** empty so interactions reach this bot over its Discord Gateway session. Disable **Public Bot** if only you should be able to add it. Use the printed `INVITE` link for your chosen server and confirm the bot's channel permissions.

## 3. Start and verify the Discord connection

```bash
bash watchdog.sh
python3 bin/doctor.py --no-dm
```

The bot can connect and queue eligible messages before a reply worker is set up. Owner DMs are enabled in a fresh configuration. To enable server replies, grant the bot access to a dedicated channel in Discord and set `replies: when-addressed` for its ID in `config.yaml`. Use [SETTINGS.md](SETTINGS.md) for the configuration layout.

## 4. Choose where replies are drafted

The reply worker receives eligible message text and recent conversation context. Keep the monitor and bot credentials under their own OS account. For local processing, use a worker that follows [PROTOCOL.md](PROTOCOL.md) through a restricted queue/outbox bridge. Run that worker with a separate OS identity and allow it to read only the items it receives and submit replies for those items. The beta provides the bot and the integration protocol. A local language model and process isolation are configured on the deployment host.

The existing Muse hook is an optional outbound integration. Enable it only for Discord channels and DMs whose messages may be sent to the selected Muse account. Render the prompt with `python3 bin/render-worker-prompt.py --media none`. Register `hooks/mention-watch.sh` with a dedicated worker chat and set `MUSE_DISCORD_ENABLE_MUSE_WORKER=1` only in that hook's trusted runtime. Use a dedicated worker session with the narrowest tool access available. If it shares the bot's OS account and has shell access, it can read local credentials and state. For the strongest isolation, keep these hooks disabled.

A local scheduler can run `bash watchdog.sh` to maintain the monitor without shipping logs or messages to a chat. [UPDATING.md](UPDATING.md) covers migration and optional integrations.
