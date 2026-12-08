"""Expose the same 3 tools over MCP (stdio). Run: python -m app.mcp_server
mcp>=2 renamed FastMCP → MCPServer; same decorator API."""
from mcp.server.mcpserver import MCPServer
from app import tools

server = MCPServer("aztu-rules")


@server.tool()
def search_rules(query: str, k: int = 5) -> list[dict]:
    """Search the official AzTU documents (BM25). Returns articles with doc + article number."""
    return tools.search_rules(query, k)


@server.tool()
def get_article(doc: str, article: str) -> list[dict]:
    """Full text of one article (e.g. 3.2.23) plus neighbouring articles."""
    return tools.get_article(doc, article)


@server.tool()
def ask_clarification(question: str) -> str:
    """Return a clarifying question for the student."""
    return tools.ask_clarification(question)


if __name__ == "__main__":
    server.run("stdio")
