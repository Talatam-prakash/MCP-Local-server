# FastMCP Demo Server

A simple Model Context Protocol (MCP) server built with FastMCP.

## Features

- **random_number**: Roll n dice and return the results
- **add_numbers**: Add two numbers and return the result

## Setup

### Requirements
- Python 3.12+
- fastmcp

### Installation

```bash
# Using uv
uv sync

# Or using pip
pip install -r requirements.txt
```

## Running the Server

Start the MCP server:

```bash
python main.py
```
```bash
fastmcp run main.py
```

## Running the Server in Inspector Mode

```bash
fastmcp dev inspector main.py
```

## Connect the local MCP server with claude desktop 

```bash
uv run fastmcp install claude-desktop main.py 
```

The server will start with stdio transport.

## Testing with Inspector

To test your server with the MCP inspector UI:

```bash
uv run fastmcp inspect main.py
```

This opens an interactive web interface where you can:
- Call your tools
- See request/response details
- Debug your server implementation

## Tools

### random_number
Roll n dice and return results.

**Parameters:**
- `n_dice` (int, default=1): Number of dice to roll

**Returns:** List of integers (1-6)

### add_numbers
Add two numbers together.

**Parameters:**
- `a` (float): First number
- `b` (float): Second number

**Returns:** Sum of a and b

## Project Structure

```
.
|-- main.py           # MCP server implementation
|-- pyproject.toml    # Project configuration
|-- requirements.txt  # Python dependencies
`-- README.md         # This file
```
