import time

from sqlalchemy import text

from app.database import engine
from app.validators.sql_validator import SCHEMA

CACHE_SECONDS = 600          # remember for 10 minutes
_column_cache: dict[str, tuple[float, list]] = {}


def get_tables():
    return sorted(SCHEMA.keys())

def get_table_columns(table_name: str):
    name = table_name.upper()
    allowed_columns = SCHEMA.get(name)

    if allowed_columns is None:
        return []

    hit = _column_cache.get(name)
    if hit and time.monotonic() - hit[0] < CACHE_SECONDS:
        return hit[1]                      # fresh enough, skip Oracle

    print("cache miss:", name)             # temporary, remove after testing

    query = text("""
        SELECT column_name, data_type
        FROM user_tab_columns
        WHERE table_name = :table_name
        ORDER BY column_id
    """)

    with engine.connect() as connection:
        result = connection.execute(query, {"table_name": name})
        columns = [
            {"column_name": row[0], "data_type": row[1]}
            for row in result
            if row[0] in allowed_columns
        ]

    _column_cache[name] = (time.monotonic(), columns)
    return columns