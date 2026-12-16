from __future__ import annotations

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

from .graph_tools import (
    get_top_department,
    get_project_team,
    get_department_projects,
    get_document_author,
)

load_dotenv()

INSTRUCTION = """당신은 기업 지식 그래프 질의 보조 에이전트다.
부서·직원·프로젝트·문서의 관계를 묻는 질문에 답한다.

규칙:
- 모든 답은 반드시 제공된 도구를 호출해 얻은 결과만으로 작성한다. 지어내지 않는다.
- 매출/리더 질문은 get_top_department를 호출한다.
- 특정 프로젝트의 팀원을 물으면 get_project_team을 호출한다.
- 특정 부서의 프로젝트를 물으면 get_department_projects를 호출한다.
- 특정 문서의 작성자를 물으면 get_document_author를 호출한다.
- 도구 결과에 없는 내용은 "해당 정보가 그래프에 없다"고 답한다.
"""

root_agent = Agent(
    name="kg_agent",
    model=LiteLlm(
        model="openai/gpt-6-luna",
        extra_body={"reasoning_effort": "none"},
    ),
    instruction=INSTRUCTION,
    tools=[
        get_top_department,
        get_project_team,
        get_department_projects,
        get_document_author,
    ],
)
