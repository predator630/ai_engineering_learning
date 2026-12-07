
from app.validators.sql_validator import validate_sql

test_cases = [
    # 1. Valid single-table query
    "SELECT * FROM EMPLOYEE",

    # 2. Valid columns
    "SELECT NAME, AGE FROM EMPLOYEE",

    # 3. Invalid column
    "SELECT SALARY FROM EMPLOYEE",

    # 4. Valid alias
    "SELECT e.NAME FROM EMPLOYEE e",

    # 5. Valid JOIN
    """
    SELECT e.NAME, d.NAME
    FROM EMPLOYEE e
    JOIN DEPARTMENT d
        ON e.DEP_ID = d.ID
    """,

    # 6. Invalid column for table
    "SELECT d.AGE FROM DEPARTMENT d",

    # 7. Ambiguous unqualified column
    """
    SELECT ID
    FROM EMPLOYEE e
    JOIN DEPARTMENT d
        ON e.DEP_ID = d.ID
    """,

    # 8. Valid unqualified column
    "SELECT AGE FROM EMPLOYEE",

    # 9. Invalid table
    "SELECT * FROM USERS",

    # 10. Non-SELECT statement
    "DELETE FROM EMPLOYEE"
]

for index, query in enumerate(test_cases, start=1):
    print(f"Test {index}: {validate_sql(query)}")
