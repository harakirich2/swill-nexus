# SWILL NEXUS MVP Phase 1

This is the MVP for SWILL NEXUS, a Telegram bot with adaptive onboarding.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up PostgreSQL database and update DATABASE_URL in config.py.

3. Get a Telegram bot token from @BotFather and set BOT_TOKEN in config.py or environment variables.

## Running

1. Run the bot:
   ```bash
   python main.py
   ```

2. Run the admin panel:
   ```bash
   python admin.py
   ```

   Then visit http://localhost:8000/leads to view leads.

## Features

- Adaptive onboarding with FSM
- PostgreSQL storage
- Simple proposal generation
- Admin panel to view leads