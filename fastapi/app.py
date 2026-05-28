import json
import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any
from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

ROOT_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = ROOT_DIR / "expenses.db"
CATEGORIES_PATH = ROOT_DIR / "categories.json"


def init_db() -> None:
    with sqlite3.connect(DATABASE_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )
            """
        )
        conn.commit()


def _rows_to_dicts(cursor: sqlite3.Cursor) -> list[dict[str, Any]]:
    cols = [d[0] for d in cursor.description]
    return [dict(zip(cols, row)) for row in cursor.fetchall()]


class ExpenseCreate(BaseModel):
    date: str = Field(..., description="Expense date (e.g. 2025-05-28)")
    amount: float = Field(..., gt=0, description="Expense amount")
    category: str
    subcategory: str = ""
    note: str = ""


class ExpenseResponse(BaseModel):
    status: str
    id: int


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Expense Tracker API",
    description="REST API for the expense tracker (same data as expense_tracker.py MCP server).",
    version="1.0.0",
    lifespan=lifespan,
)

@app.get("/")
def home():
    return {"Expense Tracker FastAPI Server is running"}
    
@app.post("/expenses", response_model=ExpenseResponse)
def add_expense(body: ExpenseCreate) -> dict[str, Any]:
    """Add a new expense."""
    with sqlite3.connect(DATABASE_PATH) as conn:
        cur = conn.execute(
            """
            INSERT INTO expenses (date, amount, category, subcategory, note)
            VALUES (?, ?, ?, ?, ?)
            """,
            (body.date, body.amount, body.category, body.subcategory, body.note),
        )
        return {"status": "ok", "id": cur.lastrowid}


@app.get("/expenses")
def list_expenses() -> list[dict[str, Any]]:
    """List all expenses."""
    with sqlite3.connect(DATABASE_PATH) as conn:
        cur = conn.execute(
            """
            SELECT date, amount, category, subcategory, note
            FROM expenses
            ORDER BY id ASC
            """
        )
        return _rows_to_dicts(cur)


@app.get("/expenses/by-date")
def list_expenses_by_date(
    start_date: str = Query(..., description="Start date (inclusive)"),
    end_date: str = Query(..., description="End date (inclusive)"),
) -> list[dict[str, Any]]:
    """List expenses between two dates."""
    with sqlite3.connect(DATABASE_PATH) as conn:
        cur = conn.execute(
            """
            SELECT date, amount, category, subcategory, note
            FROM expenses
            WHERE date BETWEEN ? AND ?
            ORDER BY id ASC
            """,
            (start_date, end_date),
        )
        return _rows_to_dicts(cur)


@app.get("/expenses/summary")
def summarize_expenses(
    start_date: str = Query(..., description="Start date (inclusive)"),
    end_date: str = Query(..., description="End date (inclusive)"),
    category: str | None = Query(None, description="Optional category filter"),
) -> list[dict[str, Any]]:
    """Summarize expenses by category for a date range."""
    query = """
        SELECT category, SUM(amount) AS total_amount
        FROM expenses
        WHERE date BETWEEN ? AND ?
    """
    params: list[Any] = [start_date, end_date]
    if category:
        query += " AND category = ?"
        params.append(category)
    query += " GROUP BY category ORDER BY category ASC"

    with sqlite3.connect(DATABASE_PATH) as conn:
        cur = conn.execute(query, params)
        return _rows_to_dicts(cur)


@app.get("/categories")
def get_categories() -> dict[str, Any]:
    """Return expense categories and subcategories from categories.json."""
    with open(CATEGORIES_PATH, encoding="utf-8") as f:
        return json.load(f)
