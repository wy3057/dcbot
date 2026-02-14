from __future__ import annotations

import logging

import discord

from bot.models import RepoChange, RepoSubscription


logger = logging.getLogger(__name__)


class DiscordChangeDispatcher:
    def __init__(self, client: discord.Client):
        self.client = client

    def build_embed(self, change: RepoChange) -> discord.Embed:
        embed = discord.Embed(
            title=f"🚀 [{change.provider}] {change.full_name} 有新提交",
            description=change.latest_commit_message,
            color=discord.Color.blue(),
        )
        embed.add_field(name="分支", value=change.branch, inline=True)
        embed.add_field(name="作者", value=change.latest_commit_author, inline=True)
        embed.add_field(name="变更区间", value=f"`{change.previous_sha[:7]}` → `{change.latest_sha[:7]}`", inline=False)
        embed.add_field(name="对比链接", value=change.compare_url, inline=False)
        embed.add_field(name="最新提交", value=change.latest_commit_url, inline=False)
        embed.timestamp = change.latest_commit_time
        return embed

    async def publish(self, subscription: RepoSubscription, change: RepoChange) -> None:
        channel = self.client.get_channel(subscription.channel_id)
        if not isinstance(channel, discord.abc.Messageable):
            logger.warning("Channel %s not found or not messageable", subscription.channel_id)
            return

        await channel.send(embed=self.build_embed(change))
