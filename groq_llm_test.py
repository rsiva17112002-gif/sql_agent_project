
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

# Load environment variables
load_dotenv()

# Read Groq API key
groq_api_key = os.getenv("GROQ_API_KEY")

if not groq_api_key:
    raise ValueError("GROQ_API_KEY not found in .env file")

# Initialize Groq LLM
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    groq_api_key=groq_api_key
)


# Database schema
schema = """
Table: employees

Columns:
employee_id INT
employee_name VARCHAR
department VARCHAR
designation VARCHAR
salary DECIMAL
city VARCHAR
joining_date DATE
"""

# System instruction
system_prompt = f"""
You are an expert MySQL query generator.

You have access to the following database schema:

{schema}

Rules:
1. Generate only valid MySQL SELECT queries.
2. Use only the available table and columns.
3. Do not generate INSERT, UPDATE or DELETE.
4. Return only the SQL query.
"""

# User requirement
user_prompt = "Find employee names starting with s."

# Send messages to LLM
response = llm.invoke([
    SystemMessage(content=system_prompt),
    HumanMessage(content=user_prompt)
])

print("\nGenerated SQL Query:")
print(response.content)

