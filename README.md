# Steal a 'Moji

Steal a 'Moji is a free, open-source Discord bot for stealing emojis from any server on Discord. It utilises the Discord API PartialEmoji feature which allows you to fetch ANY emoji from anywhere as long as you have its emoji ID.

A **Dopamine Studios** Project.

---

## Invite Steal-a-moji

Add Steal-a-moji to your server from the [official website](https://stealamoji.dopaminestudios.in/).

---

## Quick Setup

Follow these steps to set up and run Steal-a-moji locally:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/DopamineStudios/stealamoji.git
   cd Stealamoji
   ```

2. **Configure environment variables:**
   Copy [`.env.example`](.env.example:1) to `.env` and configure your credentials:
   ```bash
   cp .env.example .env
   ```
   Open `.env` and set your `DISCORD_TOKEN`.
3. **Build and run with Docker Compose:**
   ```bash
   docker compose up --build -d
   ```

---

## Commands

* `/steal [emoji] [name]` — Steal a custom emoji from any server or URL.
* `/ls` — List servers the bot is in (bot owner only).

---

## License

This project is open source under the **GNU Affero General Public License v3.0 (AGPL-3.0)**. If you modify Steal a 'Moji and run it as a network service, you must share your modified source under the same license.
