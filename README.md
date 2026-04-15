# RSS to Telegram

Poll RSS feeds (and optionally Truth Social profiles) and forward new entries
to a Telegram chat or channel.

## Requirements

- Python 3.13
- [`uv`](https://github.com/astral-sh/uv) for dependency management

## Setup

```bash
# 1. Install dependencies (incl. dev extras)
make init

# 2. Configure
cp .env.example .env
# edit .env: at minimum set TELEGRAM_TOKEN and TELEGRAM_CHAT_ID

# 3. Run
make run
```

See [CONFIG.md](CONFIG.md) for the full list of environment variables.

## Development

```bash
make test   # run the test suite
make build  # build a single-file executable with PyInstaller
make clean  # remove build artifacts and caches
make help   # list available targets
```

## Sources

- **RSS** — any feed URL parsed by [`feedparser`](https://pypi.org/project/feedparser/).
- **Truth Social** — via [`truthbrush`](https://pypi.org/project/truthbrush/).
  Requires `TRUTHSOCIAL_USERNAME` / `TRUTHSOCIAL_PASSWORD` to authenticate.

## License

AGPL-3.0-or-later. See [LICENSE](LICENSE).
