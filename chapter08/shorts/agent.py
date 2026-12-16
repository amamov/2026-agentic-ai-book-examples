from __future__ import annotations

from dotenv import load_dotenv

load_dotenv()

from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.models.lite_llm import LiteLlm

from .maker import content_maker
from .planner import content_planner
from .tools import compose_short_video

MODEL = LiteLlm(
    model="openai/gpt-6-luna",
    extra_body={"reasoning_effort": "none"},
)

composer_agent = LlmAgent(
    name="composer",
    model=MODEL,
    instruction=(
        "당신은 영상 합성 담당자다. "
        "compose_short_video 도구를 한 번 호출해 영상을 만들어라.\n"
        "도구 결과 dict에 'final_path'가 있으면 "
        "그 경로를 사용자에게 한국어로 한 줄로 알려라.\n"
        "예: '쇼츠 영상이 <경로> 에 저장됐다.'\n"
        "도구 결과에 'error'가 있으면 "
        "그 메시지를 그대로 사용자에게 전달하라."
    ),
    tools=[compose_short_video],
)

root_agent = SequentialAgent(
    name="shorts_creator",
    sub_agents=[content_planner, content_maker, composer_agent],
)
