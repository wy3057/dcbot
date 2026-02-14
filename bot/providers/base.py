from __future__ import annotations

from abc import ABC, abstractmethod

from bot.models import RepoChange, RepoSubscription


class ChangeProvider(ABC):
    name: str

    @abstractmethod
    async def fetch_latest_sha(self, subscription: RepoSubscription) -> str:
        raise NotImplementedError

    @abstractmethod
    async def build_change(
        self,
        subscription: RepoSubscription,
        previous_sha: str,
        latest_sha: str,
    ) -> RepoChange:
        raise NotImplementedError
