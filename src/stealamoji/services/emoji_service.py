from __future__ import annotations

import re
import os
import aiohttp
from urllib.parse import urlparse
import discord

class EmojiService:
    @staticmethod
    def parse_emoji_input(emoji: str) -> tuple[discord.PartialEmoji | None, int | None, str | None, list[str], bool]:
        partial_emoji = None
        emoji_id = None
        emoji_name = None
        cleaned_input = emoji.strip()
        direct_urls = []
        is_animated = False

        try:
            parsed = discord.PartialEmoji.from_str(emoji)
            if parsed and parsed.is_custom_emoji():
                partial_emoji = parsed
                emoji_id = partial_emoji.id
                is_animated = partial_emoji.animated
                emoji_name = partial_emoji.name or f"stealamoji_{emoji_id}"
        except Exception:
            pass

        if not emoji_id and cleaned_input.isdigit():
            emoji_id = int(cleaned_input)
            emoji_name = f"stealamoji_{emoji_id}"

        if not emoji_id and cleaned_input.lower().startswith(("http://", "https://")):
            direct_urls.append(cleaned_input)
            match = re.search(r"/emojis/(\d+)\.(png|gif|webp|jpeg)", cleaned_input, re.IGNORECASE)
            if match:
                emoji_id = int(match.group(1))
                if match.group(2).lower() == "gif":
                    is_animated = True

            path = urlparse(cleaned_input).path
            basename = os.path.basename(path)
            name_part, _ = os.path.splitext(basename)
            if name_part:
                emoji_name = name_part
            else:
                emoji_name = f"stealamoji_{emoji_id if emoji_id else 'media'}"

        if emoji_name:
            emoji_name = re.sub(r"[^a-zA-Z0-9_]", "", emoji_name)[:32]
            if len(emoji_name) < 2:
                emoji_name = f"stealamoji_{emoji_id if emoji_id else 'emoji'}"

        return partial_emoji, emoji_id, emoji_name, direct_urls, is_animated

    @staticmethod
    async def download_emoji_image(urls_to_try: list[str]) -> bytes | None:
        async with aiohttp.ClientSession() as session:
            for url in urls_to_try:
                try:
                    async with session.get(url) as resp:
                        if resp.status == 200:
                            return await resp.read()
                except Exception:
                    continue
        return None
