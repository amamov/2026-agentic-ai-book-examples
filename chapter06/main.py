from __future__ import annotations

import sys

from dotenv import load_dotenv

load_dotenv()    # flow 임포트 전에 .env 먼저 로드

from flow import BlogFlow


def run_once(topic: str = "AI agent", max_iterations: int = 3):
    flow = BlogFlow()
    flow.state.topic = topic
    flow.state.max_iterations = max_iterations
    flow.kickoff()
    return flow.state


if __name__ == "__main__":
    state = run_once("AI agent", max_iterations=3)
    print("=" * 60)
    print(f"주제: {state.topic}")
    print(f"반복 횟수: {state.iteration}/{state.max_iterations}")
    print(f"최종 SEO 점수: {state.seo_score}/100")
    print(f"발행 파일: {state.published_path}")
    print("=" * 60)
    print(state.draft[:500])
    sys.exit(0)    # CrewAI의 백그라운드 telemetry 스레드 즉시 정리
