import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TOKEN")
API_KEY = os.getenv("API_KEY")
API_URL = os.getenv("API_URL")

if not TOKEN or not API_KEY:
    raise ValueError("Криcritical Error: TOKEN или API_KEY не заданы в .env файле!")