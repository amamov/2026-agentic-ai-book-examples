from __future__ import annotations

import asyncio
import sys

from dotenv import load_dotenv

load_dotenv()

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from recipe_agent.agent import root_agent

APP_NAME = "recipe_agent_app"
USER_ID = "user_001"


async def chat_once(message: str, session_id: str) -> str:
  svc = InMemorySessionService()
  await svc.create_session(
    app_name=APP_NAME,
    user_id=USER_ID,
    session_id=session_id,
    state={},
  )
  runner = Runner(
    app_name=APP_NAME,
    agent=root_agent,
    session_service=svc,
  )
  msg = types.Content(
    role="user",
    parts=[types.Part(text=message)],
  )

  out = ""
  async for ev in runner.run_async(
    user_id=USER_ID,
    session_id=session_id,
    new_message=msg,
  ):
    if ev.content and ev.content.role == "model" and ev.content.parts:
      for p in ev.content.parts:
        if getattr(p, "text", None):
          out += p.text
  return out


async def main():
  ans = await chat_once(
    "매운 한식 찌개 추천해 줘",
    session_id="s_demo",
  )
  print(ans)


if __name__ == "__main__":
  asyncio.run(main())
  sys.exit(0)
