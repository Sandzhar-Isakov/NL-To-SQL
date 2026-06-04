# Natural Language to SQL

An AI-powered interface that turns plain-English questions into SQL queries,
runs them against a **MySQL** database, and returns the results — so anyone
can query the data without writing SQL.

**Example**

Question: *"how many purchases are there?"*

```json
{
  "sql": "SELECT count(*) FROM events WHERE event_type = 'purchase'",
  "columns": ["count(*)"],
  "rows": [[322417]]
}
```

## How it works

```
English question
      |
   FastAPI  (POST /ask)              <- backend / REST API
      |
   text-to-SQL  (Google Gemini)     <- generates SQL from the question + schema
      |
   safety check  (SELECT only)      <- blocks INSERT/UPDATE/DELETE/DROP, etc.
      |
   MySQL                            <- executes the read-only query
      |
   JSON result back to the user
```

The model only ever sees the **schema** (table and column names), never the
data itself. The SQL it returns is checked and then run locally.

## Tech stack

- **Python**, **FastAPI** (REST backend), **Pydantic**
- **MySQL** via **SQLAlchemy** + **PyMySQL**
- **Google Gemini API** for text-to-SQL generation
- A read-only safety layer (only `SELECT` queries are executed)

## Dataset

A real e-commerce events dataset (~4.6M rows) loaded into a single `events`
table: `event_time, event_type, product_id, category_id, price, user_id,
user_session`.

## Setup

```bash
# 1. install dependencies
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. configure
cp .env.example .env             # then edit .env with your values

# 3. run
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/docs`, choose **POST /ask**, and ask a question.

## Configuration (.env)

| Variable         | Description                                   |
|------------------|-----------------------------------------------|
| `DATABASE_URL`   | MySQL connection string                       |
| `GEMINI_API_KEY` | Google Gemini API key (free tier from AI Studio) |
| `GEMINI_MODEL`   | Model name (default `gemini-2.5-flash`)       |

Without `GEMINI_API_KEY` the app runs in a small rule-based **demo mode**.

## Safety

The model may propose any SQL, but only a single read-only `SELECT`
(or `WITH ... SELECT`) is ever executed. Data-modifying statements
(`INSERT`, `UPDATE`, `DELETE`, `DROP`, ...) and multi-statement inputs are
rejected before reaching the database.
