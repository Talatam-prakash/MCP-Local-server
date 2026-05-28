import random
from fastmcp import FastMCP

mcp=FastMCP(name="FastMCP Demo Server")


@mcp.tool
def random_number(n_dice:int=1)->list[int]:
    """Roll n_dice dice and return the results."""
    return [random.randint(1, 6) for _ in range(n_dice)]

@mcp.tool
def add_numbers(a:float, b:float)->float:
    """Add two numbers and return the result."""
    return a + b

if __name__ == "__main__":
    mcp.run()