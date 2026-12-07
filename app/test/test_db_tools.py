from app.tools.db_tools import execute_sql

# Test 1: Valid SELECT
query1 = """
SELECT NAME, AGE
FROM EMPLOYEE
WHERE AGE > 25
"""

result1 = execute_sql(query1)
print("Test 1:", result1)


# Test 2: Invalid DELETE
query2 = "DELETE FROM EMPLOYEE"

result2 = execute_sql(query2)
print("Test 2:", result2)


# Test 3: Unauthorized table
query3 = "SELECT * FROM USERS"

result3 = execute_sql(query3)
print("Test 3:", result3)