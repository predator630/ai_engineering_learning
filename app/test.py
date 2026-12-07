from sqlalchemy import create_engine, text
from app.config import settings
from app.tools.db_tools import execute_sql

ro = create_engine(settings.ro_database_url)

# tests = {
#     "read employee (should WORK)":
#         "SELECT COUNT(*) FROM system.employee",
#     "read department (should WORK)":
#         "SELECT COUNT(*) FROM system.department",
#     "delete rows (should be REFUSED)":
#         "DELETE FROM system.employee WHERE 1 = 0",
#     "drop table (should be REFUSED)":
#         "DROP TABLE system.employee",
#     "read another table (should be REFUSED)":
#         "SELECT COUNT(*) FROM all_users",
# }
#
# for name, sql in tests.items():
#     try:
#         with ro.connect() as conn:
#             result = conn.execute(text(sql))
#             print(f"{name}: WORKED -> {result.scalar() if result.returns_rows else 'ok'}")
#     except Exception as e:
#         first_line = str(e).splitlines()[0]
#         print(f"{name}: REFUSED -> {first_line}")

# print(execute_sql("SELECT * FROM employee"))        # success, only ID, NAME, AGE, DEP_ID
# print(execute_sql("SELECT salary FROM employee"))   # error: column could not be resolved
# print(execute_sql("DELETE FROM employee"))


import secrets

print(secrets.token_urlsafe(32))