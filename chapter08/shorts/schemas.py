from __future__ import annotations

from pydantic import BaseModel, Field


class SceneSchema(BaseModel):
    scene_id: int = Field(description="신 번호 (1부터)")
    description: str = Field(description="신의 시각 묘사 (사람이 카메라로 잡을 장면)")
    narration: str = Field(description="이 신에서 읽을 한국어 내레이션 (1~2문장)")
    caption: str = Field(description="화면에 띄울 자막 한 줄 (짧고 강렬하게)")
    duration_sec: float = Field(description="이 신의 길이(초). 합계가 약 30~60초가 되도록")


class PlanSchema(BaseModel):
    topic: str = Field(description="원본 주제")
    title: str = Field(description="쇼츠 제목 한 줄")
    scenes: list[SceneSchema] = Field(description="3~6개 신", min_length=3, max_length=6)
    total_duration_sec: float = Field(description="모든 신의 합계 길이")


class CriticSchema(BaseModel):
    score: int = Field(description="기획안 점수 0~100", ge=0, le=100)
    feedback: str = Field(description="한 단락 피드백")
