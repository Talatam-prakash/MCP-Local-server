# FastMCP Local Server

Two small [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) servers built with [FastMCP](https://github.com/jlowin/fastmcp): a demo server (`main.py`) and an expense tracker (`expense_tracker.py`).

## What is MCP?

**MCP (Model Context Protocol)** is an open standard for connecting AI assistants (Claude, Cursor, etc.) to **tools, data, and services** you control. A **host** (e.g. Claude Desktop) talks to an **MCP server** over a transport (usually **stdio** locally). The server exposes **tools** the model can call with structured arguments and get structured results back.

## Without MCP vs with MCP

| | **Without MCP** | **With MCP** |
|---|-----------------|--------------|
| **How the assistant acts** | Only text in/out; you copy-paste data or describe steps | The assistant can **call your Python tools** directly |
| **Your code** | Run scripts yourself (`python expense_tracker.py`, SQL, CLI) | Same logic runs inside an MCP server; the host invokes it |
| **Integration** | Custom glue per app (APIs, bots, one-off scripts) | One protocol; plug the same server into Claude Desktop, Cursor, Inspector, etc. |
| **Example here** | You'd run SQLite queries or a CLI to add/list expenses | Claude asks: "Add $12 lunch on 2025-05-28" → host calls `add_expense` on your server |

**Without MCP:** you are the bridge between the model and your data.

**With MCP:** the model uses your server as a stable, typed API (tools + schemas + docstrings).

## Project layout

```
.
├── main.py              # Demo MCP server (dice + math)
├── expense_tracker.py   # Expense tracker MCP server (SQLite)
├── expenses.db          # Created at runtime by expense_tracker.py
├── pyproject.toml
├── requirements.txt
└── README.md
```

---

## `main.py` — Demo server

Minimal FastMCP server for learning MCP tool registration.

| Tool | Description | Parameters |
|------|-------------|------------|
| `random_number` | Roll dice | `n_dice` (int, default `1`) → list of 1–6 |
| `add_numbers` | Add two values | `a`, `b` (float) → sum |

Entry point: `mcp.run()` when executed as `__main__` (stdio transport).

---

## `expense_tracker.py` — Expense tracker server

MCP server backed by **SQLite** (`expenses.db` next to the script). On startup it creates the `expenses` table if missing.

| Tool | Description |
|------|-------------|
| `add_expense` | Insert a row: `date`, `amount`, `category`, optional `subcategory`, `note` |
| `list_expenses` | All expenses (ordered by id) |
| `list_expenses_by_date` | Expenses between `start_date` and `end_date` |
| `summarize_expenses` | Totals by category in a date range; optional `category` filter |

Entry point: `mcp.run()` when executed as `__main__`.

---

## Setup

**Requirements:** Python 3.12+, `fastmcp`

```bash
# Recommended (uv)
uv sync

# Or pip
pip install -r requirements.txt
```

---

## Run the MCP server

Use **either** entry file.

**Demo server (`main.py`):**

```bash
python3 main.py
# or
fastmcp run main.py
```

**Expense tracker (`expense_tracker.py`):**

```bash
python3 expense_tracker.py
# or
fastmcp run expense_tracker.py
```

Both use **stdio** transport (typical for Claude Desktop and local clients).

---

## Run in MCP Inspector (development UI)

Opens the MCP Inspector so you can call tools, inspect requests/responses, and debug.

**Demo server:**

```bash
fastmcp dev inspector main.py
```

**Expense tracker:**

```bash
fastmcp dev inspector expense_tracker.py
```

Optional: list tools without the full UI:

```bash
uv run fastmcp inspect main.py
uv run fastmcp inspect expense_tracker.py
```

---

## Connect to Claude Desktop

Install the server into Claude Desktop's MCP config (stdio). Pick **one** server file per install; repeat with a different `--name` if you want both.

**Demo server:**

```bash
uv run fastmcp install claude-desktop main.py --name "FastMCP Demo"
```

**Expense tracker:**

```bash
uv run fastmcp install claude-desktop expense_tracker.py --name "Expense Tracker"
```

Then:

1. **Quit and reopen Claude Desktop** (required after config changes).
2. In a chat, confirm the MCP server appears and tools are listed.
3. Try natural prompts, e.g. "Roll 3 dice" (demo) or "Add expense 25.50 food 2025-05-28 category Groceries" (tracker).

`fastmcp install claude-desktop` writes the stdio command into Claude Desktop's config for you.

---

## Quick reference

| Goal | Command |
|------|---------|
| Run demo server | `python main.py` |
| Run expense server | `python expense_tracker.py` |
| Inspector (demo) | `fastmcp dev inspector main.py` |
| Inspector (expenses) | `fastmcp dev inspector expense_tracker.py` |
| Claude Desktop (demo) | `uv run fastmcp install claude-desktop main.py` |
| Claude Desktop (expenses) | `uv run fastmcp install claude-desktop expense_tracker.py` |
