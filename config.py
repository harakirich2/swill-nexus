import os

# Telegram Bot Token
BOT_TOKEN = os.getenv("BOT_TOKEN", "8263919955:AAFU8Yq3FLdvgQkaywREeotNqx1B-iwvDVU")

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://botuser:securepassword@localhost/swill_nexus")

# Admin panel
ADMIN_HOST = "0.0.0.0"
ADMIN_PORT = 8000