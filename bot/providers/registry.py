from __future__ import annotations

from bot.providers.base import ChangeProvider


class ProviderRegistry:
    def __init__(self):
        self._providers: dict[str, ChangeProvider] = {}

    def register(self, provider: ChangeProvider) -> None:
        self._providers[provider.name] = provider

    def get(self, name: str) -> ChangeProvider | None:
        return self._providers.get(name)

    def names(self) -> list[str]:
        return sorted(self._providers.keys())
