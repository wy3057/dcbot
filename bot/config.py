from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass(slots=True)
class Settings:
    discord_token: str
    discord_guild_id: int
    github_token: str | None
    poll_interval_seconds: int
    state_file: str
    log_level: str

    @classmethod
    def from_env(cls) -> "Settings":
        token = os.getenv("DISCORD_TOKEN", "")
        guild_id = os.getenv("DISCORD_GUILD_ID", "0")
        if not token:
            raise ValueError("DISCORD_TOKEN is required")
        if guild_id == "0":
            raise ValueError("DISCORD_GUILD_ID is required")

        return cls(
            discord_token=token,
            discord_guild_id=int(guild_id),
            github_token=os.getenv("GITHUB_TOKEN"),
            poll_interval_seconds=int(os.getenv("POLL_INTERVAL_SECONDS", "60")),
            state_file=os.getenv("STATE_FILE", "state/subscriptions.json"),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )
