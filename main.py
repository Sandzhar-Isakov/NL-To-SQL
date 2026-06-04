from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import text

from db import engine, get_schema_description
from text_to_sql import generate_sql
from safety import is_safe_select

app = FastAPI(title="Natural Language to SQL API")


class AskRequest(BaseModel):
    question: str


@app.get("/")
def health():
    return {"status": "ok", "usage": 'POST /ask with {"question": "..."}'}


@app.get("/schema")
def schema():
    return {"schema": get_schema_description()}


@app.post("/ask")
def ask(req: AskRequest):
    try:                                                # шаг 1: схема + вопрос -> SQL
        schema_str = get_schema_description()
        sql = generate_sql(req.question, schema_str)
    except Exception as exc:
        raise HTTPException(status_code=400,
                            detail={"step": "generate_sql", "error": repr(exc)})

    safe, reason = is_safe_select(sql)                  # шаг 2: проверка
    if not safe:
        raise HTTPException(status_code=400,
                            detail={"error": reason, "generated_sql": sql})

    try:                                                # шаг 3: выполнить SQL
        with engine.connect() as conn:
            result = conn.execute(text(sql))
            columns = list(result.keys())
            rows = [list(r) for r in result.fetchall()]
    except Exception as exc:
        raise HTTPException(status_code=400,
                            detail={"step": "execute_sql", "error": repr(exc),
                                    "generated_sql": sql})

    return {"question": req.question, "sql": sql, "columns": columns, "rows": rows}