from __future__ import annotations

import logging

from bot.models import RepoChange
from bot.providers.registry import ProviderRegistry
from bot.services.state_store import StateStore


logger = logging.getLogger(__name__)


class ChangeDetector:
    def __init__(self, registry: ProviderRegistry, store: StateStore):
        self.registry = registry
        self.store = store

    async def poll_once(self) -> list[tuple[str, RepoChange]]:
        changes: list[tuple[str, RepoChange]] = []
        for key, sub in list(self.store.subscriptions.items()):
            if not sub.enabled:
                continue

            provider = self.registry.get(sub.provider)
            if provider is None:
                logger.warning("Provider '%s' not found for subscription %s", sub.provider, key)
                continue

            try:
                latest_sha = await provider.fetch_latest_sha(sub)
                previous_sha = self.store.last_seen_sha.get(key)
                if previous_sha is None:
                    self.store.set_last_seen(key, latest_sha)
                    continue
                if previous_sha == latest_sha:
                    continue
                change = await provider.build_change(sub, previous_sha, latest_sha)
                changes.append((key, change))
            except Exception as exc:  # noqa: BLE001
                logger.exception("Failed polling %s (%s): %s", sub.full_name, sub.provider, exc)

        return changes
