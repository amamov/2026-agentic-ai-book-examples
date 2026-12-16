from __future__ import annotations

import asyncio

from dotenv import load_dotenv

load_dotenv()

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from kg_agent.agent import root_agent

APP_NAME, USER_ID = "kg_agent_app", "user_001"


async def chat_once(message: str, session_id: str) -> str:
    svc = InMemorySessionService()
    await svc.create_session(app_name=APP_NAME, user_id=USER_ID, session_id=session_id, state={})
    runner = Runner(app_name=APP_NAME, agent=root_agent, session_service=svc)
    msg = types.Content(role="user", parts=[types.Part(text=message)])
    out = ""
    async for ev in runner.run_async(user_id=USER_ID, session_id=session_id, new_message=msg):
        if ev.content and ev.content.role == "model" and ev.content.parts:
            for p in ev.content.parts:
                if getattr(p, "text", None):
                    out += p.text
    return out


async def main():
    questions = [
        "지난 분기 매출 1위 부서의 리더는 누구야?",
        "데이터플랫폼 프로젝트에는 누가 참여하고 각자 어느 부서 소속이야?",
        "개발부가 맡고 있는 프로젝트 알려 줘.",
        "CRM기획서는 누가 썼고 어느 부서 사람이야?",
    ]
    for i, q in enumerate(questions):
        ans = await chat_once(q, session_id=f"s_{i}")
        print(f"\nQ. {q}\nA. {ans.strip()}")


if __name__ == "__main__":
    asyncio.run(main())
