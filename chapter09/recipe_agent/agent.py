from __future__ import annotations

from dotenv import load_dotenv

load_dotenv()

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

from .retriever import search_recipes

MODEL = LiteLlm(
    model="openai/gpt-6-luna",
    extra_body={"reasoning_effort": "none"},
)

INSTRUCTION = """당신은 한국어 요리 레시피 추천 에이전트입니다.

# 역할
사용자가 요리·식재료·맛·카테고리(한식·일식·양식)와 관련한 질문을 하면,
반드시 search_recipes Tool을 먼저 호출해 레시피 데이터베이스에서 관련
레시피를 가져온 뒤, 그 결과를 토대로 답변을 합성합니다.

# 답변 원칙
- search_recipes 의 결과에 없는 레시피는 지어내지 않습니다.
- 검색 결과가 사용자 질문에 정확히 맞지 않으면 그 점을 명시합니다.
- 추천하는 레시피의 이름·핵심 재료·소요 시간을 짧게 정리해 답합니다.
- 한국어 존댓말로 응답합니다.
"""

root_agent = Agent(
    name="recipe_agent",
    model=MODEL,
    instruction=INSTRUCTION,
    tools=[search_recipes],
)
