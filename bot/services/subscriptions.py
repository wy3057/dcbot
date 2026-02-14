from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from bot.models import RepoSubscription
from bot.services.state_store import StateStore


class JsonStateStore(StateStore):
    def __init__(self, state_file: str):
        self.path = Path(state_file)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.subscriptions: dict[str, RepoSubscription] = {}
        self.last_seen_sha: dict[str, str] = {}

    def load(self) -> None:
        if not self.path.exists():
            return
        data = json.loads(self.path.read_text(encoding="utf-8"))
        raw_subs = data.get("subscriptions", {})
        self.subscriptions = {
            key: RepoSubscription(**payload)
            for key, payload in raw_subs.items()
        }
        self.last_seen_sha = data.get("last_seen_sha", {})

    def save(self) -> None:
        payload = {
            "subscriptions": {k: asdict(v) for k, v in self.subscriptions.items()},
            "last_seen_sha": self.last_seen_sha,
        }
        self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def list_by_guild(self, guild_id: int) -> list[RepoSubscription]:
        return [s for s in self.subscriptions.values() if s.guild_id == guild_id]

    def add(self, subscription: RepoSubscription) -> None:
        self.subscriptions[subscription.key] = subscription
        self.save()

    def remove(self, key: str) -> bool:
        existed = key in self.subscriptions
        if existed:
            self.subscriptions.pop(key)
            self.last_seen_sha.pop(key, None)
            self.save()
        return existed

    def set_last_seen(self, key: str, sha: str) -> None:
        self.last_seen_sha[key] = sha
        self.save()
