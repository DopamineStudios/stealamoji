from __future__ import annotations

import discord

def create_success_view(new_emoji: discord.Emoji, include_invite: bool = False, include_website: bool = False) -> discord.ui.LayoutView:
    view = discord.ui.LayoutView()
    container = discord.ui.Container()
    container.add_item(discord.ui.TextDisplay("## <:robber:1537842844340064287> Emoji Heist Successful"))
    container.add_item(discord.ui.TextDisplay(f"Successfully stole {new_emoji} as `:{new_emoji.name}:`"))
    
    invite_btn = discord.ui.Button(label="Invite", style=discord.ButtonStyle.link,
                                   url="https://stealamoji.dopaminestudios.in/invite")
    website_btn = discord.ui.Button(label="Website", style=discord.ButtonStyle.link,
                                    url="https://stealamoji.dopaminestudios.in/")
    
    if include_invite:
        row = discord.ui.ActionRow()
        row.add_item(invite_btn)
        container.add_item(row)
    elif include_website:
        row = discord.ui.ActionRow()
        row.add_item(website_btn)
        container.add_item(row)

    view.add_item(container)
    return view
