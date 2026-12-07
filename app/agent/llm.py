import json

from groq import Groq
from app.config import settings

from app.tools.db_tools import (
    get_tables_tool,
    get_database_columns,
    execute_sql
)

from app.tool_schmeas.tool_definitions import tools

client = Groq(
    api_key=settings.groq_api_key,
    timeout=30.0
)

available_functions = {
    "get_database_tables": get_tables_tool,
    "get_database_columns": get_database_columns,
    "execute_sql": execute_sql
}

MAX_ROUNDS = 6


def run_tool(tool_call):
    name = tool_call.function.name
    func = available_functions.get(name)

    if not func:
        return {"success":False,"error":"The Requested Tool is not available"}
    try:
        args=json.loads(tool_call.function.arguments or '{}')
        return func(**args)
    except json.JSONDecodeError:
        return {"success": False, "error": "Tool arguments were not valid JSON."}
    except Exception as e:
        return {"success": False, "error": f"Tool call failed ({type(e).__name__})."}


def ask_groq(user_message: str, history: list | None = None):
    messages = [
        {
            "role": "system",
            "content": """
            You are an Oracle SQL database assistant.

            Follow these rules:

                Use get_database_tables to discover available tables
                when necessary.
                
                Use get_database_columns to inspect table columns
                before generating SQL when necessary.
                
                Never invent table names or column names.
                
                Generate Oracle-compatible SELECT queries.
                
                Use execute_sql to execute queries and retrieve
                actual database results.
                
                Never claim a query succeeded unless execute_sql
                returns success=True.
                
                Explain the returned results clearly to the user.

                Never generate INSERT, UPDATE, DELETE or DDL statements.
                
                 For follow-up questions, run a new query instead of relying on numbers
                 from earlier answers, because the data may have changed.
                                                                   """
        },
        *(history or []),
        {
            "role": "user",
            "content": user_message
        }
    ]

    for _ in range(MAX_ROUNDS):
        response = client.chat.completions.create(
            model=settings.groq_model,
            messages=messages,
            tools=tools,
            tool_choice="auto",
            temperature=0.2
        )

        assistant_message = response.choices[0].message

        if not assistant_message.tool_calls:
            return assistant_message.content

        messages.append(assistant_message.model_dump(exclude_none=True))

        for tool_call in assistant_message.tool_calls:
            result = run_tool(tool_call)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result, default=str)
            })

    return (
        "I couldn't finish answering within the allowed number of steps. "
        "Please try rephrasing or asking something simpler."
    )
