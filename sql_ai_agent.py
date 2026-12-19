
import os
import json

from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langchain.tools import tool

from sqlalchemy import inspect, text

from db_connection import engine
from sql_safety import validate_sql
from time import perf_counter
from sql_logger import log_sql_event
import json


load_dotenv()


llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    groq_api_key=os.getenv("GROQ_API_KEY")
)


@tool
def list_tables() -> str:
    """List the tables available in the MySQL database."""

    inspector = inspect(engine)

    tables = inspector.get_table_names()

    return ", ".join(tables)


@tool
def get_table_schema(table_name: str) -> str:
    """Get the column names and data types of the employees table."""

    if table_name.lower() != "employees":
        return "Access denied. Only employees table is available."

    inspector = inspect(engine)

    columns = inspector.get_columns("employees")

    schema = []

    for column in columns:
        schema.append(
            f"{column['name']} : {column['type']}"
        )

    return "\n".join(schema)


@tool
def execute_readonly_sql(query: str) -> str:
    """Execute a validated, read-only SELECT query on the employees table."""

    try:
        # Validate generated SQL
        safe_query = validate_sql(query)

        print("\nExecuting approved SQL:")
        print(safe_query)

        
        with engine.connect() as connection:

            result = connection.execute(text(safe_query))

            rows = result.mappings().fetchmany(100)

            return json.dumps(
                [dict(row) for row in rows],
                default=str
            )

    except Exception as e:
        return f"Query execution failed: {str(e)}"



tools = [
    list_tables,
    get_table_schema,
    execute_readonly_sql
]



agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt="""
    You are an expert MySQL database assistant.

    You can access only the employees table.

    Follow these instructions:

    1. For database questions, first inspect available tables.
    2. Inspect the employees table schema before querying.
    3. Generate valid MySQL SELECT queries.
    4. Use only the employees table and its columns.
    5. Never generate INSERT, UPDATE, DELETE, DROP or ALTER.
    6. Never attempt to modify database records.
    7. Execute queries only through execute_readonly_sql.
    8. If query execution fails, explain the error.
    9. Analyze the actual returned database records.
    10. Give a clear, simple answer to the user.
    11. Never invent database results.
    """
)



if __name__ == "__main__":

    try:

        user_question = input(
            "Ask your database question: "
        )

        response = agent.invoke({
            "messages": [
                {
                    "role": "user",
                    "content": user_question
                }
            ]
        })

        print("\nAI Agent Response:")

        print(response["messages"][-1].content)

    except Exception as e:
        print("\nAgent error:", e)

    finally:
        engine.dispose()
