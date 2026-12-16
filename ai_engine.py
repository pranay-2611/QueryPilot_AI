
import os
import re

from google import genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing in .env file")

client = genai.Client(api_key=api_key)

MODEL = "gemini-2.5-flash"

def generate_sql(question, schema):

    prompt = f"""
You are an expert SQLite database assistant.

DATABASE SCHEMA:
{schema}

USER QUESTION:
{question}

RULES:
1. Generate only SQLite SELECT queries.
2. Never generate INSERT, UPDATE, DELETE or DROP.
3. Use only the tables and columns in the schema.
4. Use proper SQL syntax.
5. Do not invent columns.
6. Return only the SQL query.
7. Do not include Markdown code blocks.
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    sql = response.text.strip()

    # Remove Markdown code fences if present.
    sql = re.sub(r"^```(?:sql)?\s*", "", sql, flags=re.I)
    sql = re.sub(r"\s*```$", "", sql)

    return sql.strip()

def explain_sql(query):

    prompt = f"""
Explain this SQL query in simple English.

SQL QUERY:
{query}

Explain:
1. What the query does.
2. Which table it accesses.
3. What conditions it uses.
4. What result it returns.

Keep the explanation simple and short.
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    return response.text