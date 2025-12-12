import os
from dotenv import load_dotenv
from pathlib import Path

# грузим .env из корня проекта
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

class Settings:
    def __init__(self):
        self.database_url = os.getenv("DATABASE_URL")
        self.bot_token = os.getenv("BOT_TOKEN")

settings = Settings()