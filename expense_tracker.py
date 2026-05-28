from mimetypes import init
import mimetypes    
from fastmcp import FastMCP
import os
import sqlite3
import json
DATABASE_PATH =os.path.join(os.path.dirname(__file__), "expenses.db")
CATEGORIES_PATH =os.path.join(os.path.dirname(__file__), "categories.json")

mcp = FastMCP(name="Expense Tracker Local Server")

def init_db():
    """Initialize the database."""
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT DEFAULT '',
            note TEXT DEFAULT ''
        )
        """)
        conn.commit()

init_db()

@mcp.tool()
def add_expense(date,amount, category, subcategory="", note=""):
    """Add a new expense to the tracker.
    Args:
        date: The date of the expense.
        amount: The amount of the expense.
        category: The category of the expense.
        subcategory: The subcategory of the expense.
        note: The note of the expense.
    """
    with sqlite3.connect(DATABASE_PATH) as conn:
        res=conn.execute(
            "INSERT INTO expenses (date,amount,category, subcategory, note) VALUES (?,?,?,?,?)",(date,amount,category,subcategory,note)
            )

        return {"status":"ok", "id":res.lastrowid}

@mcp.tool()
def list_expenses():
    """List all expenses from the tracker."""
    with sqlite3.connect(DATABASE_PATH) as conn:
        res=conn.execute(
            " SELECT date, amount, category, subcategory, note FROM expenses ORDER BY id ASC"
        )
        cols=[d[0] for d in res.description]
        return [dict(zip(cols,row)) for row in res.fetchall()]

@mcp.tool()
def list_expenses_by_date(start_date, end_date):
    """List all expenses between two dates."""
    with sqlite3.connect(DATABASE_PATH) as conn:
        res=conn.execute(
            " SELECT date, amount, category, subcategory, note FROM expenses WHERE date BETWEEN ? AND ? ORDER BY id ASC",(start_date,end_date)
        )
        cols=[d[0] for d in res.description]
        return [dict(zip(cols,row)) for row in res.fetchall()]
        
@mcp.tool()
def summarize_expenses(start_date, end_date,category=None):
    """Summarize expenses between two dates for a given category or all categories."""
    with sqlite3.connect(DATABASE_PATH) as conn:
        query="SELECT category, SUM(amount) AS total_amount FROM expenses WHERE date BETWEEN ? AND ?"
        params=(start_date,end_date)
        if category:
            query+=" AND category = ?"
            params+=(category,)
        res=conn.execute(query,params)
        query+=" GROUP BY category ORDER BY category ASC"
        res=conn.execute(query,params)
        cols=[d[0] for d in res.description]
        return [dict(zip(cols,row)) for row in res.fetchall()]
        
@mcp.resource("expense://categories",mime_type="application/json")
def get_categories():
    """Get the categories of the expenses."""
    with open(CATEGORIES_PATH,"r") as f:
        return f.read()
if __name__ == "__main__":
    mcp.run()
