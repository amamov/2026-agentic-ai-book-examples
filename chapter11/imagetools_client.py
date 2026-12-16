"""imagetools MCP 서버를 HTTP 클라이언트로 호출."""
import asyncio

from mcp.client.session import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():
    url = "http://127.0.0.1:8000/mcp/"
    async with streamablehttp_client(url) as (read, write, _get_session_id):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print(f"등록된 도구: {[t.name for t in tools.tools]}")
            print()

            r1 = await session.call_tool("rotate", arguments={"path": "test.png", "angle": 45})
            print(f"rotate(45): {r1.content[0].text}")
            r2 = await session.call_tool("resize", arguments={"path": "test.png", "width": 200, "height": 100})
            print(f"resize(200x100): {r2.content[0].text}")
            r3 = await session.call_tool("grayscale", arguments={"path": "test.png"})
            print(f"grayscale: {r3.content[0].text}")


if __name__ == "__main__":
    asyncio.run(main())
