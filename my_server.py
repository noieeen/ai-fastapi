from fastmcp import FastMCP
from app.main import app
from fastmcp.server.openapi import RouteMap, MCPType

mcp = FastMCP.from_fastapi(app,
                           route_maps=[
                               # GET with path params → ResourceTemplates
                               RouteMap(
                                   methods=["GET"],
                                   pattern=r".*\{.*\}.*",
                                   mcp_type=MCPType.RESOURCE_TEMPLATE
                               ),
                               # Other GETs → Resources
                               RouteMap(
                                   methods=["GET"],
                                   pattern=r".*",
                                   mcp_type=MCPType.RESOURCE
                               ),
                               # POST/PUT/DELETE → Tools (default)
                           ], )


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
