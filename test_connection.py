import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()                      # читает .env
url = os.environ["DATABASE_URL"]
engine = create_engine(url, future=True)

with engine.connect() as conn:
    n = conn.execute(text("SELECT COUNT(*) FROM events")).scalar()
    print("Подключились! Строк в events:", n)