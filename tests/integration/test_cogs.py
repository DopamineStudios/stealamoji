from __future__ import annotations

import pytest
from stealamoji.core.bot import create_bot

def test_bot_creation():
    bot = create_bot()
    assert bot is not None
    assert bot.minimal_caching is True
