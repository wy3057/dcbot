from __future__ import annotations

import logging

import aiohttp
import discord
from discord import app_commands
from discord.ext import tasks

from bot.config import Settings
from bot.models import RepoSubscription
from bot.providers.github import GitHubProvider
from bot.providers.registry import ProviderRegistry
from bot.services.change_detector import ChangeDetector
from bot.services.dispatcher import DiscordChangeDispatcher
from bot.services.subscriptions import JsonStateStore


logger = logging.getLogger(__name__)


class RepoWatcherBot(discord.Client):
    def __init__(self, settings: Settings):
        intents = discord.Intents.default()
        super().__init__(intents=intents)

        self.settings = settings
        self.tree = app_commands.CommandTree(self)
        self.store = JsonStateStore(settings.state_file)
        self.store.load()

        self.http_session: aiohttp.ClientSession | None = None
        self.registry = ProviderRegistry()
        self.detector = ChangeDetector(self.registry, self.store)
        self.dispatcher = DiscordChangeDispatcher(self)

    async def setup_hook(self) -> None:
        self.http_session = aiohttp.ClientSession()
        self.registry.register(GitHubProvider(self.http_session, self.settings.github_token))
        self.register_commands()
        guild = discord.Object(id=self.settings.discord_guild_id)
        await self.tree.sync(guild=guild)
        self.poll_changes.start()

    async def close(self) -> None:
        self.poll_changes.cancel()
        if self.http_session and not self.http_session.closed:
            await self.http_session.close()
        await super().close()

    def register_commands(self) -> None:
        guild = discord.Object(id=self.settings.discord_guild_id)

        @self.tree.command(name="subscribe_repo", description="订阅仓库变更", guild=guild)
        @app_commands.describe(provider="来源平台，默认 github", owner="仓库 owner", repo="仓库名", branch="分支，默认 main")
        async def subscribe_repo(
            interaction: discord.Interaction,
            owner: str,
            repo: str,
            branch: str = "main",
            provider: str = "github",
        ):
            if interaction.channel_id is None or interaction.guild_id is None:
                await interaction.response.send_message("只能在服务器频道中使用该命令", ephemeral=True)
                return
            if self.registry.get(provider) is None:
                providers = ", ".join(self.registry.names()) or "(none)"
                await interaction.response.send_message(
                    f"不支持的 provider: `{provider}`。可用: {providers}",
                    ephemeral=True,
                )
                return

            sub = RepoSubscription(
                guild_id=interaction.guild_id,
                channel_id=interaction.channel_id,
                provider=provider,
                owner=owner,
                repo=repo,
                branch=branch,
            )
            self.store.add(sub)
            await interaction.response.send_message(
                f"已订阅 `{sub.provider}:{sub.full_name}` 分支 `{sub.branch}` 到当前频道。",
                ephemeral=True,
            )

        @self.tree.command(name="unsubscribe_repo", description="取消订阅仓库", guild=guild)
        @app_commands.describe(provider="来源平台", owner="仓库 owner", repo="仓库名", branch="分支")
        async def unsubscribe_repo(
            interaction: discord.Interaction,
            owner: str,
            repo: str,
            branch: str = "main",
            provider: str = "github",
        ):
            if interaction.channel_id is None or interaction.guild_id is None:
                await interaction.response.send_message("只能在服务器频道中使用该命令", ephemeral=True)
                return
            key = f"{interaction.guild_id}:{interaction.channel_id}:{provider}:{owner}/{repo}:{branch}"
            removed = self.store.remove(key)
            text = "已取消订阅。" if removed else "未找到对应订阅。"
            await interaction.response.send_message(text, ephemeral=True)

        @self.tree.command(name="list_repos", description="列出当前服务器订阅", guild=guild)
        async def list_repos(interaction: discord.Interaction):
            if interaction.guild_id is None:
                await interaction.response.send_message("只能在服务器中使用", ephemeral=True)
                return

            subs = self.store.list_by_guild(interaction.guild_id)
            if not subs:
                await interaction.response.send_message("当前没有订阅。", ephemeral=True)
                return

            lines = [f"- `{s.provider}:{s.full_name}` ({s.branch}) -> <#{s.channel_id}>" for s in subs]
            await interaction.response.send_message("\n".join(lines), ephemeral=True)

    @tasks.loop(seconds=30)
    async def poll_changes(self) -> None:
        self.poll_changes.change_interval(seconds=self.settings.poll_interval_seconds)
        changes = await self.detector.poll_once()
        for key, change in changes:
            sub = self.store.subscriptions.get(key)
            if sub is None:
                continue
            await self.dispatcher.publish(sub, change)
            self.store.set_last_seen(key, change.latest_sha)

    @poll_changes.before_loop
    async def before_poll(self) -> None:
        await self.wait_until_ready()
