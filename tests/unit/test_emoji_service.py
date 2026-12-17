from __future__ import annotations

import pytest
from stealamoji.services.emoji_service import EmojiService

def test_emoji_name_sanitization():
    _, emoji_id, emoji_name, _, _ = EmojiService.parse_emoji_input("123456789012345678")
    assert emoji_id == 123456789012345678
    assert emoji_name == "stealamoji_123456789012345678"

def test_emoji_url_parsing():
    _, emoji_id, emoji_name, direct_urls, is_animated = EmojiService.parse_emoji_input("https://cdn.discordapp.com/emojis/987654321098765432.png")
    assert emoji_id == 987654321098765432
    assert is_animated is False
    assert len(direct_urls) == 1
