# FastMCP with FastAPI

Most developers build applications with **FastAPI** because it is a strong choice for HTTP APIs: clear routes, automatic OpenAPI docs, and Pydantic validation. That makes it easy to connect a **frontend** to a **backend** with standard REST calls. FastAPI is flexible, widely adopted, and fits well in real product codebases.

With **FastMCP**, you can take that same FastAPI app and **expose it as an MCP server**—so AI clients (Claude Desktop, Cursor, Inspector, etc.) can use your existing endpoints as MCP tools. This works for:

- **Existing** FastAPI servers you already run in production or development
- **New** servers you build from scratch (like this expense tracker)

You keep one implementation (`app.py`); you choose how to run it: plain HTTP for frontends, or MCP for AI hosts.

## Project files

| File | Purpose |
|------|---------|
| `app.py` | FastAPI REST API (expense tracker endpoints) |
| `server.py` | Wraps `app` with `FastMCP.from_fastapi()` and runs as an MCP server |

Both share the same database (`../expenses.db`) and categories (`../categories.json`) as `expense_tracker.py`.

---

## Run FastAPI only (REST / frontend)

Use this when you only need HTTP endpoints (e.g. React, mobile, curl).

From this folder:

```bash
cd fastapi
uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

From the project root:

```bash
uv run uvicorn app:app --app-dir fastapi --reload --host 127.0.0.1 --port 8000
```

- API root: http://127.0.0.1:8000/
- Interactive docs: http://127.0.0.1:8000/docs


> **Note:** This folder is named `fastapi`. Run `uvicorn app:app` from inside `fastapi/`, or use `--app-dir fastapi` from the root, so Python imports the real FastAPI package—not this directory as a module name.

---

## Run as MCP server (FastAPI → MCP)

Use this when you want Claude or other MCP hosts to call your API as tools:

```bash
cd fastapi
python server.py
# or
uv run python server.py
```

`server.py` uses:

```python
mcp = FastMCP.from_fastapi(app=app, name="Expense Tracker FastAPI Server")
mcp.run()
```

Install into Claude Desktop (from project root):

```bash
uv run fastmcp install claude-desktop fastapi/server.py --name "Expense Tracker FastAPI"
```

---

## REST endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Health check |
| `POST` | `/expenses` | Add an expense (JSON body) |
| `GET` | `/expenses` | List all expenses |
| `GET` | `/expenses/by-date` | List by date range (`start_date`, `end_date`) |
| `GET` | `/expenses/summary` | Totals by category (`start_date`, `end_date`, optional `category`) |
| `GET` | `/categories` | Category/subcategory map from `categories.json` |

### Example: add expense

```bash
curl -X POST http://127.0.0.1:8000/expenses \
  -H "Content-Type: application/json" \
  -d '{"date":"2026-05-28","amount":25.5,"category":"food","note":"lunch"}'
```

### Example: list expenses

```bash
curl http://127.0.0.1:8000/expenses
```

---

## Without MCP vs with MCP (this folder)

| | **FastAPI only** (`uvicorn app:app`) | **FastMCP + FastAPI** (`python server.py`) |
|---|--------------------------------------|--------------------------------------------|
| **Consumer** | Browser, mobile app, other backends | AI assistant via MCP |
| **Protocol** | HTTP (REST) | MCP (stdio) |
| **Your code** | `app.py` routes | Same `app.py`; `server.py` adds the MCP layer |

---

## Dependencies

From the project root:

```bash
uv sync
# or
pip install -r requirements.txt
```

Requires `fastapi`, `uvicorn`, and `fastmcp` (see root `requirements.txt`).
