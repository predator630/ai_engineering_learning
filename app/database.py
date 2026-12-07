from sqlalchemy import create_engine, event, text
from app.config import settings

# Whoever owns the EMPLOYEE / DEPARTMENT tables.
# Change this if the owner query shows something other than SYSTEM.
TABLE_OWNER = "SYSTEM"

engine = create_engine(settings.database_url)        # SYSTEM, for /tables etc.
ro_engine = create_engine(settings.ro_database_url)  # chat_ro, read-only

@event.listens_for(ro_engine, "connect")
def set_default_schema(dbapi_conn, _):
    # Makes "employee" mean "TABLE_OWNER.employee" for the chat_ro login
    cur = dbapi_conn.cursor()
    cur.execute(f"ALTER SESSION SET CURRENT_SCHEMA = {TABLE_OWNER}")
    cur.close()
    dbapi_conn.call_timeout = 5000

def test_connection():
    with ro_engine.connect() as connection:
        result = connection.execute(
            text("SELECT 'Oracle Connected' FROM dual")
        )
        print(result.scalar())