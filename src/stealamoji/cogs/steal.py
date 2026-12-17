from __future__ import annotations

import asyncio
import random
import traceback
import discord
from discord import app_commands
from discord.ext import commands
from beacon import beacon_commands, preconditions
from stealamoji.services.emoji_service import EmojiService
from stealamoji.ui.views import create_success_view


class EmojiStealer(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.emoji_index: dict[int, dict] = {}

    @commands.Cog.listener()
    async def on_ready(self):
        self.rebuild_index()

    @commands.Cog.listener()
    async def on_guild_join(self, guild: discord.Guild):
        self.add_guild_to_index(guild)

    @commands.Cog.listener()
    async def on_guild_remove(self, guild: discord.Guild):
        self.remove_guild_from_index(guild.id)

    @commands.Cog.listener()
    async def on_guild_emojis_update(
        self,
        guild: discord.Guild,
        before: list[discord.Emoji],
        after: list[discord.Emoji],
    ):
        self.remove_guild_from_index(guild.id)
        self.add_guild_to_index(guild)

    def rebuild_index(self):
        self.emoji_index.clear()
        for guild in self.bot.guilds:
            self.add_guild_to_index(guild)

    def add_guild_to_index(self, guild: discord.Guild):
        for emoji in guild.emojis:
            self.emoji_index[emoji.id] = {
                "id": emoji.id,
                "name": emoji.name,
                "animated": emoji.animated,
                "guild_id": guild.id,
                "guild_name": guild.name,
                "string_repr": str(emoji),
                "search_key": emoji.name.lower(),
            }

    def remove_guild_from_index(self, guild_id: int):
        to_remove = [
            eid
            for eid, data in self.emoji_index.items()
            if data["guild_id"] == guild_id
        ]
        for eid in to_remove:
            del self.emoji_index[eid]

    async def emoji_autocomplete(
        self, interaction: discord.Interaction, current: str
    ) -> list[app_commands.Choice[str]]:
        current = current.strip().lower()
        choices = []
        for emoji_info in self.emoji_index.values():
            if (
                not current
                or current in emoji_info["search_key"]
                or current in str(emoji_info["id"])
            ):
                display_name = f":{emoji_info['name']}: ({emoji_info['guild_name']})"[
                    :100
                ]
                choices.append(
                    app_commands.Choice(
                        name=display_name, value=emoji_info["string_repr"]
                    )
                )
                if len(choices) >= 25:
                    break
        return choices

    @beacon_commands.command(
        name="steal",
        description="Steal a custom emoji from any server on Discord.",
    )
    @app_commands.describe(
        emoji="Emoji or a raw Emoji ID",
        name="Optional custom name for the stolen emoji",
    )
    @app_commands.autocomplete(emoji=emoji_autocomplete)
    @preconditions.has_permissions(manage_emojis_and_stickers=True)
    async def steal(
            self,
            interaction: discord.Interaction,
            emoji: str,
            name: str | None = None,
    ):
        try:
            await interaction.response.defer(thinking=True)

            partial_emoji, emoji_id, emoji_name, direct_urls, is_animated = EmojiService.parse_emoji_input(emoji)
            if name:
                emoji_name = name

            if not emoji_id and not direct_urls:
                await interaction.followup.send(
                    "Invalid input. Please provide a valid custom emoji, numerical emoji ID, Discord emoji link, or media link."
                )
                return

            urls_to_try = []
            if direct_urls:
                urls_to_try.extend(direct_urls)
            elif partial_emoji:
                urls_to_try.append(str(partial_emoji.url))
            elif emoji_id:
                urls_to_try = [
                    f"https://cdn.discordapp.com/emojis/{emoji_id}.gif",
                    f"https://cdn.discordapp.com/emojis/{emoji_id}.png",
                ]

            image_bytes = await EmojiService.download_emoji_image(urls_to_try)

            if not image_bytes:
                await interaction.followup.send(
                    "Could not download the emoji image. Please verify the Emoji ID is valid."
                )
                return

            try:
                new_emoji = await asyncio.wait_for(
                    interaction.guild.create_custom_emoji(
                        name=emoji_name,
                        image=image_bytes,
                        reason=f"Stolen by {interaction.user.display_name} (ID: {interaction.user.id}) via /steal",
                    ),
                    timeout=5.0
                )

                num = random.randint(1, 3)
                include_invite = (num == 2)
                include_website = (num == 3)
                view = create_success_view(new_emoji, include_invite=include_invite, include_website=include_website)
                await interaction.followup.send(view=view)

            except asyncio.TimeoutError:
                await interaction.followup.send(
                    f"⚠️ **Rate Limit Exceeded:** Discord is currently rate-limiting emoji additions for this server. Please try again later."
                )

            except discord.HTTPException as e:
                if e.status == 429:
                    retry_after = getattr(e, "retry_after", 0)
                    minutes = int(retry_after // 60)
                    seconds = int(retry_after % 60)
                    time_str = f"{minutes}m {seconds}s" if minutes > 0 else f"{seconds}s"
                    await interaction.followup.send(
                        f"⚠️ **Rate Limit Exceeded:** Discord is rate-limiting emoji additions for this server.\n"
                        f"Please try again in **{time_str}**."
                    )
                elif e.code == 30008:
                    emoji_type = "animated" if is_animated else "static"
                    await interaction.followup.send(
                        f"Failed to add emoji: This server has reached its limit for {emoji_type} emojis!"
                    )
                else:
                    await interaction.followup.send(
                        f"Failed to add emoji to server: `{e.text}`"
                    )
        except Exception as e:
            if hasattr(self.bot, "logger") and self.bot.logger:
                self.bot.logger.critical(f"ERROR in /steal command\n{e}\n{traceback.format_exc()}")


async def setup(bot: commands.Bot):
    await bot.add_cog(EmojiStealer(bot))
