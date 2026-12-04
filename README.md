# Python Me Muse Discord (Beta)

Python Me maintains this self-hosted Discord bridge for Muse-compatible workers. The monitor reads messages from Discord, queues work locally, and sends validated replies back to Discord. A separate worker drafts the replies.

## Privacy defaults

- The Discord API and Gateway receive the bot token over TLS. Setup reads the token from a hidden local prompt and saves it in a private file. Keep it out of Discord, AI chats, shell commands and Git.
- The bot has no usage-reporting client. Automatic upstream checks, external media downloads, third-party plugins, shared Muse memory, web watches and the Muse chat export hooks require explicit local opt-in.
- A fresh installation enables owner DMs and starts with server replies disabled. Give the bot access to a dedicated Discord channel and enable replies for that channel when you are ready.
- Discord messages, recent history and attachments can be stored on your host. An enabled Muse worker receives selected messages, context and the configured persona. The worker service's access and retention rules then apply.

## Start locally

Follow [SETUP.md](SETUP.md) to connect a Discord bot and verify the monitor. Read [PROTOCOL.md](PROTOCOL.md) before connecting a reply worker and [UPDATING.md](UPDATING.md) before upgrading an existing installation.

## License

MIT. [LICENSE](LICENSE) preserves the upstream copyright notice. This beta is based on upstream commit `7bd0706621b791a5adc72a94d06725ed993f406f`.
