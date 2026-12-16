import asyncio, sys

from dotenv import load_dotenv

load_dotenv()

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from mcp_agent import root_agent

APP, USER = "mcp_helper_app", "user_001"


async def chat(msg, sid):
    svc = InMemorySessionService()
    await svc.create_session(app_name=APP, user_id=USER, session_id=sid, state={})
    runner = Runner(app_name=APP, agent=root_agent, session_service=svc)
    m = types.Content(role="user", parts=[types.Part(text=msg)])
    out = ""
    async for ev in runner.run_async(user_id=USER, session_id=sid, new_message=m):
        if ev.content and ev.content.role == "model" and ev.content.parts:
            for p in ev.content.parts:
                if getattr(p, "text", None):
                    out += p.text
    return out


async def main():
    print("=== Q1: filesystem ===")
    print(await chat("sandbox 폴더의 파일 목록을 보여 줘", "s1"))
    print("\n=== Q2: fetch + filesystem 협업 ===")
    print(await chat("https://example.com의 본문을 받아 sandbox의 example.txt로 저장해 줘", "s2"))


if __name__ == "__main__":
    asyncio.run(main()); sys.exit(0)
