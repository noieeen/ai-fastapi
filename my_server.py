from fastmcp import FastMCP
from app.main import app

mcp = FastMCP.from_fastapi(app)


@mcp.tool
def greet(name: str) -> str:
    return f"Hello, {name}!"


# # Add a new tool
# @mcp.tool
# def get_product(product_id: int) -> ProductResponse:
#     """Get a product by ID."""
#     return products_db[product_id]


if __name__ == "__main__":
    mcp.run()
