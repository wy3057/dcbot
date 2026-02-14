from __future__ import annotations

from abc import ABC, abstractmethod

from bot.models import RepoSubscription


class StateStore(ABC):
    subscriptions: dict[str, RepoSubscription]
    last_seen_sha: dict[str, str]

    @abstractmethod
    def load(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def save(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def list_by_guild(self, guild_id: int) -> list[RepoSubscription]:
        raise NotImplementedError

    @abstractmethod
    def add(self, subscription: RepoSubscription) -> None:
        raise NotImplementedError

    @abstractmethod
    def remove(self, key: str) -> bool:
        raise NotImplementedError

    @abstractmethod
    def set_last_seen(self, key: str, sha: str) -> None:
        raise NotImplementedError
