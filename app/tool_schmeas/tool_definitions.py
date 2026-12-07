tools = [
    {
        "type": "function",
        "function": {
            "name": "get_database_tables",
            "description": "Get all available business tables in Oracle.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_database_columns",
            "description": "Get columns and data types of an Oracle table.",
            "parameters": {
                "type": "object",
                "properties": {
                    "table_name": {
                        "type": "string",
                        "description": "The Oracle table name."
                    }
                },
                "required": ["table_name"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "execute_sql",
            "description": (
                "Execute a validated, read-only Oracle SQL SELECT query "
                "and return the query results. Use this tool when the user "
                "asks for actual database records, counts, or other data."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The Oracle SELECT query to execute."
                    }
                },
                "required": ["query"]
            }
        }
    }

]
