from __future__ import annotations

from dotenv import load_dotenv

load_dotenv()    # LLM 인스턴스를 만들기 전에 .env 로드

from crewai import Agent, Crew, Process, Task
from crewai.flow.flow import Flow, listen, or_, router, start
from crewai.llm import LLM
from pydantic import BaseModel

from tools import get_market_index, get_stock_fundamental, get_stock_ohlcv


class FundState(BaseModel):
    # 입력
    ticker: str = ""
    """분석할 종목 코드. 미국 상장 종목의 yfinance ticker(예: 'AAPL', 'MSFT', 'NVDA')."""

    # 라우터 산출물
    market_regime: str = ""
    """라우터가 판정한 시장 국면. 'bull' | 'bear' | 'neutral'."""
    selected_analysts: list[str] = []
    """라우터가 호출하기로 결정한 분석가 키 목록(디버깅과 관찰 용도).
    실제 분석가 호출 분기는 @router가 반환하는 문자열로 처리한다.
    """

    # 네 분석가의 보고서
    # 호출되지 않은 분석가는 '미실시 (...)' 문구를 저장
    trend_report: str = ""
    growth_report: str = ""
    safety_report: str = ""
    dividend_report: str = ""

    # 포트폴리오 매니저의 최종 산출물
    final_recommendation: str = ""
    """매수, 관망, 매도 중 한 가지와 그 근거를 정리한 마크다운 텍스트."""


llm = LLM(
    model="openai/gpt-6-luna",
    temperature=0.2,
    extra_body={"reasoning_effort": "none"},
    # gpt-6-luna는 stop 매개변수를 받지 않는다. 미리 빼 두지 않으면 CrewAI 0.177.0이
    # 재시도하면서 extra_body까지 지워 temperature 오류(400)가 난다.
    additional_drop_params=["stop"],
)

manager_llm = LLM(
    model="openai/gpt-6-luna",
    temperature=0.3,
    extra_body={"reasoning_effort": "none"},
    # gpt-6-luna는 stop 매개변수를 받지 않는다. 미리 빼 두지 않으면 CrewAI 0.177.0이
    # 재시도하면서 extra_body까지 지워 temperature 오류(400)가 난다.
    additional_drop_params=["stop"],
)

DISCLAIMER = (
    "본 분석은 교육용 시뮬레이션이며 투자 자문이 아니다. "
    "실제 투자 결정과 그에 따른 손익은 사용자 본인 책임이다."
)


# 트렌드 분석가 Crew
trend_agent = Agent(
    role="시니어 주식 트렌드 분석가",
    goal="종목의 가격·거래량 추세를 분석하여 상승·횡보·하락을 판정한다",
    backstory=(
        "기술적 분석 15년 경력. 가격 추세와 거래량 패턴 해석에 능숙하다. "
        "자극적 표현보다 데이터에 기반한 보수적 판단을 한다."
    ),
    tools=[get_stock_ohlcv],
    llm=llm,
    allow_delegation=False,
    verbose=False,
)

trend_task = Task(
    description=(
        "종목 코드 '{ticker}'에 대해 days=60으로 "
        "get_stock_ohlcv Tool을 호출해 가격·거래량 데이터를 조회하라. "
        "결과를 보고 다음 형식으로 작성하라:\n"
        "- 추세 판단: 상승·횡보·하락 중 하나\n"
        "- 거래량 패턴: 증가·평이·감소 중 하나\n"
        "- 한 문단 요약 (3~4문장, 한국어)\n"
        f"\n주의: {DISCLAIMER}"
    ),
    expected_output="추세 판단·거래량 패턴·요약 한 문단으로 구성된 한국어 텍스트.",
    agent=trend_agent,
)

trend_crew = Crew(
    agents=[trend_agent], tasks=[trend_task],
    process=Process.sequential, verbose=False,
)


# 성장성 분석가 Crew
growth_agent = Agent(
    role="시니어 성장성 분석가",
    goal="종목의 PER·EPS 등 밸류에이션 지표로 성장성을 평가한다",
    backstory=(
        "펀더멘털 분석 12년 경력. PER·EPS 지표 해석에 능숙하다."
    ),
    tools=[get_stock_fundamental],
    llm=llm,
    allow_delegation=False,
    verbose=False,
)

growth_task = Task(
    description=(
        "종목 코드 '{ticker}'의 재무 지표를 get_stock_fundamental Tool로 조회하라. "
        "PER·EPS를 보고 다음을 작성:\n"
        "- 성장성 평가: 우수·보통·미흡 중 하나\n"
        "- 한 문단 요약 (3~4문장, PER·EPS 수치 포함)\n"
        f"\n주의: {DISCLAIMER}"
    ),
    expected_output="성장성 평가·요약 한 문단으로 구성된 한국어 텍스트.",
    agent=growth_agent,
)

growth_crew = Crew(
    agents=[growth_agent], tasks=[growth_task],
    process=Process.sequential, verbose=False,
)


# 안전성 분석가 Crew
safety_agent = Agent(
    role="시니어 재무 안전성 분석가",
    goal="종목의 PBR·BPS 지표를 바탕으로 자산가치 관점의 안정성을 평가한다",
    backstory="가치투자 10년 경력. 자산가치 기준 안전마진 평가에 능숙하다.",
    tools=[get_stock_fundamental],
    llm=llm,
    allow_delegation=False,
    verbose=False,
)

safety_task = Task(
    description=(
        "종목 코드 '{ticker}'의 재무 지표를 get_stock_fundamental Tool로 조회하라. "
        "PBR·BPS를 보고 다음을 작성:\n"
        "- 안전성 평가: 양호·보통·우려 중 하나(PBR 1 이하 = 자산가치 기준 저평가 신호)\n"
        "- 한 문단 요약 (3~4문장, PBR·BPS 수치 포함)\n"
        f"\n주의: {DISCLAIMER}"
    ),
    expected_output="안전성 평가·요약 한 문단으로 구성된 한국어 텍스트.",
    agent=safety_agent,
)

safety_crew = Crew(
    agents=[safety_agent], tasks=[safety_task],
    process=Process.sequential, verbose=False,
)


# 배당 분석가 Crew
dividend_agent = Agent(
    role="시니어 배당 분석가",
    goal="종목의 배당수익률·주당배당금을 평가한다",
    backstory="배당주 분석 10년 경력. 배당의 안정성과 매력도 판단에 능숙하다.",
    tools=[get_stock_fundamental],
    llm=llm,
    allow_delegation=False,
    verbose=False,
)

dividend_task = Task(
    description=(
        "종목 코드 '{ticker}'의 재무 지표를 get_stock_fundamental Tool로 조회하라. "
        "DIV·DPS를 보고 다음을 작성:\n"
        "- 배당 매력도: 우수·보통·미흡 중 하나 (DIV 3% 이상 = 우수의 한 기준)\n"
        "- 한 문단 요약 (3~4문장, DIV·DPS 수치 포함)\n"
        f"\n주의: {DISCLAIMER}"
    ),
    expected_output="배당 매력도·요약 한 문단으로 구성된 한국어 텍스트.",
    agent=dividend_agent,
)

dividend_crew = Crew(
    agents=[dividend_agent], tasks=[dividend_task],
    process=Process.sequential, verbose=False,
)


# 포트폴리오 매니저 Crew
manager_agent = Agent(
    role="시니어 포트폴리오 매니저",
    goal="분석가 보고서를 종합해 매수, 관망, 매도 중 한 가지 추천을 작성한다",
    backstory=(
        "20년 경력 펀드 매니저. 여러 분석을 종합해 일관된 의사결정을 내린다. "
        "감정적 표현보다 데이터 기반의 보수적 결론을 선호한다."
    ),
    tools=[],
    llm=manager_llm,
    allow_delegation=False,
    verbose=False,
)

manager_task = Task(
    description=(
        "다음 분석가 보고서들을 종합하여 최종 투자 추천을 작성하라.\n\n"
        "종목: '{ticker}' / 시장 국면: '{market_regime}'\n\n"
        "[트렌드 분석]\n{trend_report}\n\n"
        "[성장성 분석]\n{growth_report}\n\n"
        "[안전성 분석]\n{safety_report}\n\n"
        "[배당 분석]\n{dividend_report}\n\n"
        "보고서 내용이 '미실시'로 시작하면 해당 보고서는 종합에서 제외하라.\n\n"
        "출력 형식 (반드시 마크다운으로):\n"
        "## 최종 추천: <매수|관망|매도>\n\n"
        "<근거 한 단락 (각 분석가 결론을 한두 문장으로 인용)>\n\n"
        f"> {DISCLAIMER}"
    ),
    expected_output="마크다운 형식의 최종 추천 (헤딩, 근거 단락, 면책 인용).",
    agent=manager_agent,
)

manager_crew = Crew(
    agents=[manager_agent],
    tasks=[manager_task],
    process=Process.sequential,
    verbose=False,
)


# 시장 국면 판정 임계치
# get_market_index(days=30) 호출 결과의 등락률 기준
BULL_THRESHOLD = 2.0     # +2% 초과면 강세
BEAR_THRESHOLD = -2.0    # -2% 미만이면 약세
# 두 값 사이는 중립

# 시장 국면별 호출 분석가 매핑
# 실제 경로 분기는 @router가 처리
ANALYST_PLAN: dict[str, list[str]] = {
    "bull": ["trend", "growth"],
    "bear": ["safety", "dividend"],
    "neutral": ["trend", "growth", "safety", "dividend"],
}


class FundFlow(Flow[FundState]):
    @start()
    def detect_market_regime(self):
        """S&P 500 추세를 보고 시장 국면과 호출할 분석가를 결정한다.
        LLM 호출 없이 단순 임계치 규칙만 적용한다.
        결정 결과는 State의 market_regime과 selected_analysts에 저장한다.
        """
        data = get_market_index.run(days=30)
        change_pct = data.get("change_pct", 0.0)
        days_observed = data.get("days_observed", 0)

        if days_observed == 0:
            # 시장 데이터를 가져오지 못하면 중립으로 처리해 모든 분석가를 호출
            regime = "neutral"
        elif change_pct > BULL_THRESHOLD:
            regime = "bull"
        elif change_pct < BEAR_THRESHOLD:
            regime = "bear"
        else:
            regime = "neutral"

        self.state.market_regime = regime
        self.state.selected_analysts = ANALYST_PLAN[regime]
        return regime

    @router(detect_market_regime)
    def route_by_regime(self):
        """state.market_regime을 반환해 다음 경로를 선택한다.
        반환 문자열에 따라 @listen("bull") | @listen("bear") | @listen("neutral")
        중 하나가 트리거된다.
        """
        if self.state.market_regime == "bull":
            return "bull"
        if self.state.market_regime == "bear":
            return "bear"
        return "neutral"

    @listen("bull")
    def bull_path(self):
        """강세장 경로: 트렌드와 성장성 분석을 실행한다."""
        ticker = self.state.ticker
        self.state.trend_report = str(
            trend_crew.kickoff(inputs={"ticker": ticker}).raw
        )
        self.state.growth_report = str(
            growth_crew.kickoff(inputs={"ticker": ticker}).raw
        )

        # 호출되지 않은 분석가의 보고서도 상태를 표시해 둔다.
        self.state.safety_report = "미실시 (강세장, 호출 대상 아님)"
        self.state.dividend_report = "미실시 (강세장, 호출 대상 아님)"

    @listen("bear")
    def bear_path(self):
        """약세장 경로: 안전성과 배당 분석을 실행한다."""
        ticker = self.state.ticker

        self.state.safety_report = str(
            safety_crew.kickoff(inputs={"ticker": ticker}).raw
        )
        self.state.dividend_report = str(
            dividend_crew.kickoff(inputs={"ticker": ticker}).raw
        )
        self.state.trend_report = "미실시 (약세장, 호출 대상 아님)"
        self.state.growth_report = "미실시 (약세장, 호출 대상 아님)"

    @listen("neutral")
    def neutral_path(self):
        """중립장 path: 네 분석가 모두 실행."""
        ticker = self.state.ticker

        self.state.trend_report = str(
            trend_crew.kickoff(inputs={"ticker": ticker}).raw
        )
        self.state.growth_report = str(
            growth_crew.kickoff(inputs={"ticker": ticker}).raw
        )
        self.state.safety_report = str(
            safety_crew.kickoff(inputs={"ticker": ticker}).raw
        )
        self.state.dividend_report = str(
            dividend_crew.kickoff(inputs={"ticker": ticker}).raw
        )

    @listen(or_(bull_path, bear_path, neutral_path))
    def synthesize(self):
        """세 경로 중 하나가 끝나면 매니저 Crew를 호출해 최종 추천을 만든다."""
        result = manager_crew.kickoff(inputs={
            "ticker": self.state.ticker,
            "market_regime": self.state.market_regime,
            "trend_report": self.state.trend_report,
            "growth_report": self.state.growth_report,
            "safety_report": self.state.safety_report,
            "dividend_report": self.state.dividend_report,
        })
        self.state.final_recommendation = str(result.raw)
        return self.state.final_recommendation
