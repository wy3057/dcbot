from __future__ import annotations

import logging

from bot.config import Settings
from bot.discord_bot import RepoWatcherBot


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    )


def main() -> None:
    settings = Settings.from_env()
    configure_logging(settings.log_level)

    bot = RepoWatcherBot(settings)
    bot.run(settings.discord_token)


if __name__ == "__main__":
    main()
