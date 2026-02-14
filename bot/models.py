from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class RepoSubscription:
    guild_id: int
    channel_id: int
    provider: str
    owner: str
    repo: str
    branch: str = "main"
    enabled: bool = True

    @property
    def full_name(self) -> str:
        return f"{self.owner}/{self.repo}"

    @property
    def key(self) -> str:
        return f"{self.guild_id}:{self.channel_id}:{self.provider}:{self.full_name}:{self.branch}"


@dataclass(slots=True)
class RepoChange:
    provider: str
    full_name: str
    branch: str
    previous_sha: str
    latest_sha: str
    compare_url: str
    latest_commit_message: str
    latest_commit_url: str
    latest_commit_author: str
    latest_commit_time: datetime
