from __future__ import annotations

import asyncio
import sys

from dotenv import load_dotenv

load_dotenv()

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from shorts.agent import root_agent

APP_NAME = "shorts_creator"


async def main():
    topic = "아침 5분 스트레칭"
    print(f"=== 입력 주제: {topic} ===\n")

    session_service = InMemorySessionService()
    await session_service.create_session(
        app_name=APP_NAME, user_id="user_001", session_id="s_demo", state={},
    )
    runner = Runner(app_name=APP_NAME, agent=root_agent, session_service=session_service)

    user_msg = types.Content(role="user", parts=[types.Part(text=topic)])
    async for ev in runner.run_async(
        user_id="user_001", session_id="s_demo", new_message=user_msg,
    ):
        if ev.content and ev.content.role == "model" and ev.content.parts:
            author = getattr(ev, "author", "?")
            for part in ev.content.parts:
                if getattr(part, "text", None):
                    text = part.text.strip()
                    if text:
                        print(f"[{author}] {text[:200]}{'...' if len(text)>200 else ''}\n")


if __name__ == "__main__":
    asyncio.run(main())
    sys.exit(0)
