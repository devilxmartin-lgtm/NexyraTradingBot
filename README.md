# NexyraTradingBot

This project contains a ready-to-deploy Telegram bot for NexyraTrading.
It uses **aiogram** and **SQLite** to store users and actions.
The bot is pre-configured to run on **Render** as a *worker* (background process).

## Files
- `bot.py` - main bot code
- `database.py` - sqlite helpers (data/bot.db will be created automatically)
- `config.py` - BOT_TOKEN is read from env var BOT_TOKEN or the placeholder
- `requirements.txt` - python packages
- `Procfile` - Render worker definition
- `assets/logo.jpg` - your logo used in /start
- `uploads/` - directory where uploaded screenshots will be stored after first upload

## Quick start (local)
1. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```
2. Edit `config.py` or set an environment variable before running (recommended):
   - Windows PowerShell:
     ```powershell
     $env:BOT_TOKEN = "YOUR_REAL_TOKEN_HERE"
     python bot.py
     ```
   - Or edit `config.py` and replace the placeholder (less secure)
3. Run:
   ```bash
   python bot.py
   ```
4. Open Telegram and send `/start` to your bot.

## Deploy to Render (worker)
1. Create an account at https://render.com and create a new **Worker** or **Background Worker** service.
2. Link your GitHub repo or upload this project (you can also drag & drop the ZIP in Render dashboard).
3. In Render service settings -> **Environment**, set:
   - `BOT_TOKEN` = your bot token (from BotFather)
4. Build command: (leave default - Render will run `pip install -r requirements.txt`)
5. Start command: `python bot.py` (Procfile is also present; Render recognizes worker type)
6. Deploy. The bot will start polling and run 24/7 as a worker.

## Security notes
- **Do not** share your BOT token with anyone.
- Revoke old tokens in @BotFather if they were exposed.
- For admin-only commands (like `/members`) add an ID check before execution.

## Customization
Edit text strings in `bot.py` to change wording, prices, or add new features.
