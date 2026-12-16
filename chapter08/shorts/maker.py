from __future__ import annotations

from google.adk.agents import LlmAgent, ParallelAgent
from google.adk.models.lite_llm import LiteLlm
from pydantic import BaseModel, Field

MODEL = LiteLlm(
    model="openai/gpt-6-luna",
    extra_body={"reasoning_effort": "none"},
)


class RefinedNarrationSchema(BaseModel):
    scene_narrations: list[str] = Field(
        description="신별 다듬어진 내레이션. content_plan.scenes 순서 그대로."
    )


NARRATION_INSTRUCTION = """당신은 TTS 친화 내레이션 작성 전문가다.

기획안:
{content_plan}

각 신의 narration을 TTS(text-to-speech)가 자연스럽게 읽을 수 있도록 다듬어라.
- 영문 약어를 한글 발음으로 풀어쓰기(예: "AI" → "에이아이")
- 너무 긴 문장은 두 문장으로 쪼개기
- 자연스러운 호흡을 위해 쉼표 추가

scenes의 순서 그대로 scene_narrations 리스트로 반환한다."""

narration_refiner = LlmAgent(
    name="narration_refiner",
    model=MODEL,
    instruction=NARRATION_INSTRUCTION,
    output_schema=RefinedNarrationSchema,
    output_key="refined_narrations",
)


class HashtagMetaSchema(BaseModel):
    hashtags: list[str] = Field(description="한국어 해시태그 5~8개, 각각 #으로 시작")
    description: str = Field(description="쇼츠 영상 아래 캡션으로 들어갈 한 단락 설명")


HASHTAG_INSTRUCTION = """당신은 쇼츠 마케팅 카피라이터다.

기획안:
{content_plan}

다음을 만든다.
- hashtags: 한국어 해시태그 5~8개(각각 #으로 시작)
- description: 영상 아래 캡션으로 들어갈 한 단락(3~4문장)
"""

hashtag_writer = LlmAgent(
    name="hashtag_writer",
    model=MODEL,
    instruction=HASHTAG_INSTRUCTION,
    output_schema=HashtagMetaSchema,
    output_key="meta_info",
)

content_maker = ParallelAgent(
    name="content_maker",
    sub_agents=[narration_refiner, hashtag_writer],
)
