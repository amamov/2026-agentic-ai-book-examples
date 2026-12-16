"""두 외부 MCP(fetch + filesystem)를 한 ADK Agent에 연결한다."""
from __future__ import annotations

import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from mcp import StdioServerParameters

MODEL = LiteLlm(
    model="openai/gpt-6-luna",
    extra_body={"reasoning_effort": "none"},
)

SANDBOX = str(Path("sandbox").resolve())

# 윈도우에서는 npx가 배치 파일(npx.cmd)이라 cmd /c를 거쳐 실행한다.
NPX = ["cmd", "/c", "npx"] if sys.platform == "win32" else ["npx"]

fetch_toolset = McpToolset(
    connection_params=StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_server_fetch"],
    ),
    tool_name_prefix="fetch_",
)

fs_toolset = McpToolset(
    connection_params=StdioServerParameters(
        command=NPX[0],
        args=[*NPX[1:], "-y", "@modelcontextprotocol/server-filesystem", SANDBOX],
    ),
    tool_name_prefix="fs_",
    tool_filter=["read_text_file", "write_file", "list_directory"],
)

INSTRUCTION = f"""당신은 외부 웹 자원과 로컬 파일을 다루는 어시스턴트입니다.

# 도구
- fetch_fetch: 주어진 URL 의 본문 텍스트를 가져온다.
- fs_list_directory: 폴더의 파일 목록을 가져온다(root: {SANDBOX}).
- fs_read_text_file: 텍스트 파일의 본문을 읽는다.
- fs_write_file: 텍스트 파일을 저장한다.

# 답변 원칙
- 사용자 요청을 처리할 때 필요한 도구를 직접 호출한다.
- "URL 받아 파일로 저장" 같은 요청은 fetch → write 두 도구를 순서대로 호출한다.
- 한국어 존댓말로 응답한다."""

root_agent = Agent(
    name="mcp_helper",
    model=MODEL,
    instruction=INSTRUCTION,
    tools=[fetch_toolset, fs_toolset],
)
