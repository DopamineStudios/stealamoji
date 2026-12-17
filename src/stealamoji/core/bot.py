from __future__ import annotations

from beacon import BeaconAutoShardedBot
import discord
import logging
from logging.handlers import RotatingFileHandler
import os
from stealamoji.core.config import TOKEN, LOGGING_DEBUG_MODE
from discord.gateway import DiscordWebSocket

_original_send_as_json = DiscordWebSocket.send_as_json

async def mobile_send_as_json(self, data):
    if isinstance(data, dict) and data.get('op') == 2:
        properties = data.setdefault('d', {}).setdefault('properties', {})
        properties['$browser'] = 'Discord Android'
        properties['$device'] = 'Discord Android'
        properties['$os'] = 'Android'
        properties['browser'] = 'Discord Android'
        properties['device'] = 'Discord Android'
        properties['os'] = 'Android'

    await _original_send_as_json(self, data)

DiscordWebSocket.send_as_json = mobile_send_as_json

def setup_logger() -> logging.Logger:
    logger = logging.getLogger("discord")
    if LOGGING_DEBUG_MODE:
        logger.setLevel(logging.DEBUG)
        print("Running logger in DEBUG mode")
    else:
        logger.setLevel(logging.INFO)
        print("Running logger in PRODUCTION mode")
    
    log_path = os.path.join(os.getcwd(), "discord.log")
    handler = RotatingFileHandler(
        filename=log_path,
        encoding="utf-8",
        mode="a",
        maxBytes=1 * 1024 * 1024,
        backupCount=5
    )
    log_format = '%(asctime)s||%(levelname)s: %(message)s'
    date_format = '%H:%M:%S %d-%m'
    formatter = logging.Formatter(log_format, datefmt=date_format)
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger

def create_bot(cogs_path: str = "src/stealamoji/cogs") -> BeaconAutoShardedBot:
    logger = setup_logger()
    bot = BeaconAutoShardedBot(
        cogs_path=cogs_path,
        intents=discord.Intents.default(),
        minimal_caching=True,
        accent_colour=discord.Colour(0xf7c22b),
        bot_logger=logger
    )
    return bot
