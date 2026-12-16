from __future__ import annotations

from dotenv import load_dotenv

load_dotenv()    # LLM 인스턴스를 만들기 전에 .env 로드

from datetime import datetime
from pathlib import Path

from crewai import Agent, Crew, Process, Task
from crewai.flow.flow import Flow, listen, router, start
from crewai.llm import LLM
from pydantic import BaseModel

from tools import calculate_seo_score, wikipedia_search

llm = LLM(
    model="openai/gpt-6-luna",
    temperature=0.3,
    extra_body={"reasoning_effort": "none"},
    # gpt-6-luna는 stop 매개변수를 받지 않는다. 미리 빼 두지 않으면 CrewAI 0.177.0이
    # 재시도하면서 extra_body까지 지워 temperature 오류(400)가 난다.
    additional_drop_params=["stop"],
)

critic_llm = LLM(
    model="openai/gpt-6-luna",
    temperature=0.1,
    extra_body={"reasoning_effort": "none"},
    additional_drop_params=["stop"],
)

FOOTER_NOTE = (
    "본 글은 AI가 자동 생성한 학습용 예시이며, "
    "본문 내용은 위키피디아 자료를 기반으로 재구성한 것이다."
)


class BlogState(BaseModel):
    # 입력
    topic: str = ""
    """블로그 주제 = 핵심 키워드. 영문 권장(위키피디아 검색에 직접 사용)."""
    max_iterations: int = 3
    """Loop 최대 반복 횟수. 종료 조건 1(안전장치)."""

    # 리서처 산출물(한 번 채워짐)
    research: str = ""

    # 작가·크리틱 산출물(매 반복 갱신)
    draft: str = ""
    seo_score: int = 0
    seo_feedback: str = ""
    iteration: int = 0
    """매 반복 +1. 라우터의 종료 조건 입력."""

    # 발행자 산출물(한 번 채워짐)
    published_path: str = ""


# 데이터 리서처 Crew
researcher_agent = Agent(
    role="콘텐츠 리서처",
    goal="주제에 대한 사실적 배경 정보를 위키피디아에서 수집한다",
    backstory=(
        "자료 조사 10년 경력. 위키피디아 검색 결과를 근거로 정리한다. "
        "본문에 없는 사실을 추가하거나 추측을 사실처럼 적지 않는다."
    ),
    tools=[wikipedia_search],
    llm=llm,
    allow_delegation=False,
    verbose=False,
)

research_task = Task(
    description=(
        "주제 '{topic}'에 대해 wikipedia_search Tool로 영문 위키피디아를 검색하라. "
        "상위 3개 글의 요약을 받아 한국어로 정리해 핵심 사실 5~7가지를 bullet로 나열하라."
        "출처 URL도 각 항목 끝에 함께 적는다. 본문에 없는 사실은 추가하지 않는다."
    ),
    expected_output="bullet 5~7개로 구성된 한국어 사실 정리. 각 줄 끝에 (출처: URL).",
    agent=researcher_agent,
)

research_crew = Crew(
    agents=[researcher_agent], tasks=[research_task],
    process=Process.sequential, verbose=False,
)


# 콘텐츠 작가 Crew
writer_agent = Agent(
    role="콘텐츠 작가",
    goal="주어진 자료와 피드백을 바탕으로 SEO 친화적 한국어 블로그 글을 작성한다",
    backstory=(
        "IT 블로그 8년 경력. 마크다운 구조와 키워드 자연 배치에 능숙하다. "
        "이전 피드백이 있으면 그 지적 사항을 우선 반영한다."
    ),
    tools=[],
    llm=llm,
    allow_delegation=False,
    verbose=False,
)

writer_task = Task(
    description=(
        "주제 '{topic}'에 대한 SEO 친화적 한국어 블로그 글을 마크다운으로 작성하라.\n\n"
        "참고 자료:\n{research}\n\n"
        "이전 반복의 피드백(있다면 우선 반영):\n{feedback}\n\n"
        "요구 사항:\n"
        "- 길이: 1500자 이상\n"
        "- 구조: H1 1개, H2 3개 이상\n"
        "- 키워드 '{topic}'을 본문에 자연스럽게 1.5~2.5% 밀도로 포함\n"
        "- 마지막에 '## 마무리' 섹션 포함\n"
        "- 마크다운 코드 블록(```)으로 본문을 감싸지 말 것. 본문 자체를 직접 출력\n"
    ),
    expected_output="마크다운 형식의 블로그 본문(제목, 소제목, 단락 포함).",
    agent=writer_agent,
)

writer_crew = Crew(
    agents=[writer_agent], tasks=[writer_task],
    process=Process.sequential, verbose=False,
)


# 크리틱 출력 모델
class SeoCritique(BaseModel):
    score: int = 0
    feedback: str = ""


# SEO 크리틱 Crew
critic_agent = Agent(
    role="SEO 크리틱",
    goal="블로그 본문의 SEO 정량 점수와 개선 피드백을 만든다",
    backstory=(
        "SEO 컨설팅 10년 경력. 키워드 밀도와 구조의 균형을 본다. "
        "정량 지표를 우선 보고, 그 결과에 본문 가독성과 논리 흐름을 더해 종합 점수를 매긴다."
    ),
    tools=[calculate_seo_score],
    llm=critic_llm,    # temperature=0.1(점수 안정성)
    allow_delegation=False,
    verbose=False,
)

critic_task = Task(
    description=(
        "주제 '{topic}'에 대한 다음 블로그 본문을 평가하라.\n\n"
        "본문:\n{content}\n\n"
        "절차:\n"
        "1) calculate_seo_score Tool 을 호출해 정량 점수를 받는다 "
        "(content, keyword='{topic}').\n"
        "2) 정량 점수 결과와 본문을 함께 보고 종합 0~100 점수와 한 단락 피드백을 만든다.\n"
        "3) 80점 이상이면 '발행 가능 수준'. 미만이면 구체적 개선 방향을 피드백에 담는다.\n"
        "4) 결과를 score(int) 와 feedback(str) 필드로 반환."
    ),
    expected_output="JSON: {\"score\": <0-100>, \"feedback\": \"<한 단락 피드백>\"}",
    output_pydantic=SeoCritique,
    agent=critic_agent,
)

critic_crew = Crew(
    agents=[critic_agent], tasks=[critic_task],
    process=Process.sequential, verbose=False,
)


# Flow
SCORE_THRESHOLD = 80
OUTPUT_DIR = Path("output")


class BlogFlow(Flow[BlogState]):
    @start("rewrite")
    def write_blog(self):
        """첫 호출에서는 자료 조사와 작성, 이후에는 피드백을 반영해 다시 작성."""
        if self.state.iteration == 0:
            OUTPUT_DIR.mkdir(exist_ok=True)
            research_result = research_crew.kickoff(inputs={"topic": self.state.topic})
            self.state.research = str(research_result.raw)

        self.state.iteration += 1
        writer_result = writer_crew.kickoff(inputs={
            "topic": self.state.topic,
            "research": self.state.research,
            "feedback": self.state.seo_feedback or "(첫 반복, 이전 피드백 없음)",
        })
        self.state.draft = str(writer_result.raw)

    @router(write_blog)
    def evaluate_and_decide(self):
        """크리틱 Crew 호출 후 점수와 반복 횟수로 다음 경로 결정."""
        critique_result = critic_crew.kickoff(inputs={
            "topic": self.state.topic,
            "content": self.state.draft,
        })
        critique: SeoCritique = critique_result.pydantic or SeoCritique()
        self.state.seo_score = int(critique.score)
        self.state.seo_feedback = critique.feedback or ""

        if self.state.seo_score >= SCORE_THRESHOLD:
            return "publish"
        if self.state.iteration >= self.state.max_iterations:
            return "publish"
        return "rewrite"

    @listen("publish")
    def publish_post(self):
        if self.state.published_path:
            return    # 중복 저장 방지

        meta = (
            f"---\n"
            f"topic: {self.state.topic}\n"
            f"seo_score: {self.state.seo_score}\n"
            f"iterations: {self.state.iteration}\n"
            f"generated_at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"---\n\n"
        )
        body = self.state.draft.strip()
        footer = f"\n\n---\n\n> {FOOTER_NOTE}\n"
        final_text = meta + body + footer

        slug = (
            "".join(c if c.isalnum() else "-" for c in self.state.topic)
            .strip("-")[:60]
            .lower()
        )
        path = OUTPUT_DIR / f"{datetime.now().strftime('%Y%m%d-%H%M%S')}-{slug or 'post'}.md"
        path.write_text(final_text, encoding="utf-8")
        self.state.published_path = str(path)
