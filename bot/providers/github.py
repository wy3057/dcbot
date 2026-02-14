from __future__ import annotations

from datetime import datetime

import aiohttp

from bot.models import RepoChange, RepoSubscription
from bot.providers.base import ChangeProvider


class GitHubProvider(ChangeProvider):
    name = "github"
    api_base = "https://api.github.com"

    def __init__(self, session: aiohttp.ClientSession, token: str | None = None):
        self.session = session
        self.token = token

    @property
    def headers(self) -> dict[str, str]:
        headers = {"Accept": "application/vnd.github+json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    async def fetch_latest_sha(self, subscription: RepoSubscription) -> str:
        url = (
            f"{self.api_base}/repos/{subscription.owner}/{subscription.repo}/commits"
            f"/{subscription.branch}"
        )
        async with self.session.get(url, headers=self.headers, timeout=15) as response:
            response.raise_for_status()
            data = await response.json()
        return data["sha"]

    async def build_change(
        self,
        subscription: RepoSubscription,
        previous_sha: str,
        latest_sha: str,
    ) -> RepoChange:
        compare_url = (
            f"{self.api_base}/repos/{subscription.owner}/{subscription.repo}/compare"
            f"/{previous_sha}...{latest_sha}"
        )
        async with self.session.get(compare_url, headers=self.headers, timeout=20) as response:
            response.raise_for_status()
            data = await response.json()

        latest_commit = data["commits"][-1] if data.get("commits") else data["base_commit"]
        commit_data = latest_commit["commit"]
        author = commit_data["author"]["name"]
        commit_time = datetime.fromisoformat(commit_data["author"]["date"].replace("Z", "+00:00"))

        return RepoChange(
            provider=self.name,
            full_name=subscription.full_name,
            branch=subscription.branch,
            previous_sha=previous_sha,
            latest_sha=latest_sha,
            compare_url=data["html_url"],
            latest_commit_message=commit_data["message"],
            latest_commit_url=latest_commit["html_url"],
            latest_commit_author=author,
            latest_commit_time=commit_time,
        )
