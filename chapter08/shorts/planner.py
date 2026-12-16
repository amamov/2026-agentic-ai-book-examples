from __future__ import annotations

from google.adk.agents import LoopAgent, LlmAgent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools.tool_context import ToolContext

from .schemas import CriticSchema, PlanSchema

MODEL = LiteLlm(
    model="openai/gpt-6-luna",
    extra_body={"reasoning_effort": "none"},
)
SCORE_THRESHOLD = 85

PLAN_INSTRUCTION = """당신은 쇼츠 콘텐츠 기획자다.

주제: 사용자가 처음 입력한 주제 (대화 히스토리의 첫 user 메시지)
이전 비평: {critic_output?}

다음 조건을 모두 만족하는 쇼츠 기획안을 PlanSchema 형식으로 만든다.
- scenes: 3~6개 신
- 각 신: scene_id(1부터), description(시각 묘사), narration(1~2문장),
  caption(자막 한 줄), duration_sec(5~12초)
- total_duration_sec: 모든 신 합계 (30~60초)
- title: 쇼츠 제목 한 줄

이전 비평이 있으면 그 지적을 우선 반영한다. 평이한 한국어로 쓴다."""

plan_generator = LlmAgent(
    name="plan_generator",
    model=MODEL,
    instruction=PLAN_INSTRUCTION,
    output_schema=PlanSchema,
    output_key="content_plan",
)


def plan_is_finalized(score: int, tool_context: ToolContext) -> dict:
    """비평 점수가 임곗값 이상이면 LoopAgent를 즉시 종료한다.

    Args:
        score: 비평가가 이번 평가에서 매긴 점수(0~100).
    """
    finalized = score >= SCORE_THRESHOLD
    if finalized:
        tool_context.actions.escalate = True
    return {"finalized": finalized, "score": score}


CRITIC_INSTRUCTION = """당신은 쇼츠 기획안 비평가다.

다음 기획안을 4가지 기준으로 평가해 0~100 점수와 한 단락 피드백을 만든다.
- 흐름의 자연스러움
- 각 신의 시각 묘사와 내레이션 일관성
- 자막의 전달력
- 총 길이의 쇼츠 적합성(30~60초)

평가 대상:
{content_plan}

점수가 85점 이상이면 현재 점수를 score 매개변수에 전달해 plan_is_finalized Tool을 한 번
호출한다. 85점 미만이면 이 Tool을 호출하지 않는다.
마지막에는 CriticSchema 형식으로 점수와 피드백을 반환한다."""

plan_critic = LlmAgent(
    name="plan_critic",
    model=MODEL,
    instruction=CRITIC_INSTRUCTION,
    tools=[plan_is_finalized],
    output_schema=CriticSchema,
    output_key="critic_output",
)

content_planner = LoopAgent(
    name="content_planner",
    max_iterations=3,
    sub_agents=[plan_generator, plan_critic],
)
