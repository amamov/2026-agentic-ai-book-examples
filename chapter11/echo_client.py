"""echo 서버에 stdio 로 연결 → Tool 호출."""
import asyncio

from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


async def main():
    params = StdioServerParameters(
        command="uv",
        args=["run", "python", "echo_server.py"],
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print(f"등록된 도구: {[t.name for t in tools.tools]}")
            result = await session.call_tool("echo", arguments={"text": "hello MCP"})
            print(f"호출 결과: {result.content[0].text}")


if __name__ == "__main__":
    asyncio.run(main())
