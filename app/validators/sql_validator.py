import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError
from sqlglot.optimizer.qualify import qualify

SCHEMA = {
    "EMPLOYEE":   {"ID": "NUMBER", "NAME": "VARCHAR", "AGE": "NUMBER", "DEP_ID": "NUMBER"},
    "DEPARTMENT": {"ID": "NUMBER", "NAME": "VARCHAR"},
}  # the types are placeholders; only the column names matter

class UnsafeSQL(ValueError):
    pass

def validate_sql(query: str) -> str:
    """Returns safe, rewritten SQL or raises UnsafeSQL with a reason."""
    try:
        trees = sqlglot.parse(query, read="oracle")
        if len(trees) != 1 or trees[0] is None:
            raise UnsafeSQL("Exactly one statement is allowed.")
        tree = trees[0]

        if not isinstance(tree, (exp.Select, exp.Union)):
            raise UnsafeSQL("Only SELECT is allowed.")
        if tree.find(exp.Lock) or tree.find(exp.Into):
            raise UnsafeSQL("FOR UPDATE / INTO is not allowed.")

        cte_names = {c.alias_or_name.upper() for c in tree.find_all(exp.CTE)}
        for t in tree.find_all(exp.Table):
            if t.name.upper() in cte_names and not t.db:
                continue
            if t.db or t.catalog:
                raise UnsafeSQL("Schema-qualified tables are not allowed.")
            if t.name.upper() not in SCHEMA:
                raise UnsafeSQL(f"Table not allowed: {t.name}")

        # sqlglot parses known functions (COUNT, UPPER, ...) as typed nodes;
        # anything it doesn't recognise (my_func, SLEEP) becomes Anonymous
        if tree.find(exp.Anonymous):
            raise UnsafeSQL("Unknown or custom functions are not allowed.")
        if tree.find(exp.Dot):
            raise UnsafeSQL("Package/schema-qualified calls are not allowed.")

        tree = qualify(tree, schema=SCHEMA, dialect="oracle",
                       validate_qualify_columns=True)
        return tree.sql(dialect="oracle")

    except UnsafeSQL:
        raise
    except SqlglotError as e:          # covers ParseError, TokenError, OptimizeError
        raise UnsafeSQL(f"Rejected: {e}")