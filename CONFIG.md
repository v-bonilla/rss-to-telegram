# RSS-to-Telegram Configuration Guide

All configuration is supplied via environment variables. A `.env` file in the
project root is loaded automatically at startup; real environment variables
override `.env` entries.

## Quick start

```bash
cp .env.example .env
# edit .env, fill in the required values
make run
```

## Environment variables

### Telegram (required)
- `TELEGRAM_TOKEN` — bot token from [@BotFather](https://t.me/BotFather).
- `TELEGRAM_CHAT_ID` — numeric chat/channel ID messages are sent to.

### RSS sources (optional)
- `RSS_FEED_URLS` — comma-separated list of feed URLs.
- `RSS_POLL_INTERVAL` — seconds between polls. Default `97`.

### Truth Social sources (optional)
- `TRUTH_SOCIAL_USERS` — comma-separated list of Truth Social usernames to follow.
- `TRUTH_SOCIAL_POLL_INTERVAL` — seconds between polls. Default `60`.
- `TRUTH_SOCIAL_LOOKBACK_SECONDS` — how far back to fetch on first run. Default `86400`.
- `TRUTHSOCIAL_USERNAME` / `TRUTHSOCIAL_PASSWORD` — credentials required by
  `truthbrush` to scrape Truth Social. Only needed when `TRUTH_SOCIAL_USERS`
  is set.

### Logging (optional)
- `LOG_DIRECTORY` — log file directory. Default `log`.
- `LOG_LEVEL` — one of `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`. Default `DEBUG`.
- `LOG_BACKUP_COUNT` — rotated log files kept. Default `7`.

### Internal (optional)
- `MESSAGE_SERVICE_SLEEP_INTERVAL` — loop sleep in seconds. Default `1`.

## Security notes

- **Never commit `.env`.** It is in `.gitignore`. `.env.example` is the only
  env file that should ever be tracked.
- **Do not bake secrets into the PyInstaller binary.** The executable produced
  by `make build` reads the same environment variables at runtime — deploy the
  `.env` alongside it or export the variables in the process that launches it.
- If a token is ever committed by accident, revoke it via @BotFather
  immediately; rotation is the only reliable fix.
