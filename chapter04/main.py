from datetime import date
from pathlib import Path

from dotenv import load_dotenv

from news_crew import news_crew

load_dotenv()


def run_once(topic: str = "AI 에이전트") -> Path:
    """Crew를 1회 실행하고 최종 리포트 경로를 반환한다."""
    Path("output").mkdir(exist_ok=True)
    news_crew.kickoff(
        inputs={"topic": topic, "date": date.today().isoformat()},
    )
    return Path("output/final_report.md")


if __name__ == "__main__":
    report = run_once()
    print(f"리포트가 생성됐다: {report}")
    print("-" * 40)
    print(report.read_text(encoding="utf-8")[:800])
    print("...")
