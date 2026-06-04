"""English question -> SQL. Real mode (Google Gemini, free tier) + demo fallback."""
import os

MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

SYSTEM_PROMPT = """You are a text-to-SQL assistant for a MySQL database.
Given the database schema and a question in English, return exactly ONE
read-only SQL SELECT query that answers the question.

Rules:
- Output ONLY the SQL query. No explanation, no markdown, no code fences.
- Use SELECT only. Never modify data.
- Use standard MySQL syntax.
- Note: some columns (e.g. event_time) may be stored as text; parse with
  STR_TO_DATE only if the question needs dates.
"""


def generate_sql(question: str, schema: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return _demo_sql(question)

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    resp = client.models.generate_content(
        model=MODEL,
        contents=f"Schema:\n{schema}\n\nQuestion: {question}\n\nSQL:",
        config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
    )
    return _clean(resp.text)


def _clean(sql: str) -> str:
    sql = (sql or "").strip()
    if sql.startswith("```"):
        sql = sql.strip("`").strip()
        if sql.lower().startswith("sql"):
            sql = sql[3:]
    return sql.strip()


def _demo_sql(question: str) -> str:
    q = question.lower()
    if "purchase" in q and ("how many" in q or "count" in q or "number" in q):
        return "SELECT COUNT(*) AS purchases FROM events WHERE event_type = 'purchase'"
    if "revenue" in q or ("total" in q and "price" in q):
        return "SELECT SUM(price) AS revenue FROM events WHERE event_type = 'purchase'"
    if "top" in q and "product" in q:
        return ("SELECT product_id, COUNT(*) AS purchases FROM events "
                "WHERE event_type = 'purchase' GROUP BY product_id "
                "ORDER BY purchases DESC LIMIT 10")
    return "SELECT event_type, COUNT(*) AS n FROM events GROUP BY event_type"