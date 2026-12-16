"""가장 단순한 MCP 서버 — echo 도구 하나만 노출 (stdio)."""
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("echo-server")


@mcp.tool()
def echo(text: str) -> str:
    """주어진 텍스트를 그대로 돌려 준다."""
    return f"echo: {text}"


if __name__ == "__main__":
    mcp.run(transport="stdio")
