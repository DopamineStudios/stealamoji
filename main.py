from __future__ import annotations

import asyncio
import traceback
from stealamoji.core.config import TOKEN
from stealamoji.core.bot import create_bot

if not TOKEN:
    raise SystemExit("ERROR: Set DISCORD_TOKEN in a .env in root folder.")

bot = create_bot()

if __name__ == "__main__":
    async def main_async():
        try:
            async with bot:
                await bot.start(TOKEN)
        except Exception as e:
            print(f"ERROR: Failed to start the bot: {e}")
            traceback.print_exc()

    asyncio.run(main_async())
