import time

from sqlalchemy.exc import SQLAlchemyError

from app.audit import audit
from app.schema import get_tables, get_table_columns
from app.database import ro_engine  # changed: read-only login
from app.validators.sql_validator import validate_sql, UnsafeSQL

MAX_ROWS = 100


def to_json_value(value):
    # keep NULLs and basic types as they are; turn dates, decimals etc. into text
    if value is None or isinstance(value, (int, float, bool, str)):
        return value
    return str(value)


def get_tables_tool():
    return get_tables()


def get_database_columns(table_name: str):
    return get_table_columns(table_name)


def execute_sql(query: str):
    try:
        safe_sql = validate_sql(query)
    except UnsafeSQL as e:
        audit("sql_rejected", sql=query, reason=str(e))  # NEW
        return {"success": False, "error": str(e)}

    start = time.perf_counter()  # NEW
    try:
        with ro_engine.connect() as connection:
            result = connection.exec_driver_sql(safe_sql)
            columns = list(result.keys())
            rows = result.fetchmany(MAX_ROWS + 1)
    except SQLAlchemyError as e:
        message = str(getattr(e, "orig", e)).splitlines()[0]
        audit("sql_error", sql=safe_sql, error=message)  # NEW
        return {"success": False, "error": message}

    data = [
        {col: to_json_value(val) for col, val in zip(columns, row)}
        for row in rows[:MAX_ROWS]
    ]

    audit(  # NEW
        "sql_executed",
        sql=safe_sql,
        rows=len(data),
        truncated=len(rows) > MAX_ROWS,
        ms=round((time.perf_counter() - start) * 1000),
    )

    return {
        "success": True,
        "rows": data,
        "row_count": len(data),
        "truncated": len(rows) > MAX_ROWS,
    }
