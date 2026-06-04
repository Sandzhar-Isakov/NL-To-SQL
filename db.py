"""Database connection + schema introspection for the NL-to-SQL service."""
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect

# грузим .env рядом с этим файлом, независимо от рабочей папки
load_dotenv(Path(__file__).with_name(".env"))

DATABASE_URL = os.environ.get("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set. Add it to your .env file.")

engine = create_engine(DATABASE_URL, future=True)


def get_schema_description() -> str:
    """Читает таблицы и колонки прямо из базы и отдаёт их модели."""
    insp = inspect(engine)
    lines = []
    for table in insp.get_table_names():
        cols = insp.get_columns(table)
        col_str = ", ".join(f"{c['name']} {str(c['type'])}" for c in cols)
        lines.append(f"Table {table}({col_str})")
    return "\n".join(lines)