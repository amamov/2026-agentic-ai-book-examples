from __future__ import annotations

from dotenv import load_dotenv

load_dotenv()    # fund_flow 임포트 전에 .env 먼저 로드

from fund_flow import FundFlow


def run_once(ticker: str = "AAPL"):
    """주어진 종목에 대해 펀드 매니저 Flow를 1회 실행하고 결과 State를 반환한다."""
    flow = FundFlow()
    flow.state.ticker = ticker
    flow.kickoff()
    return flow.state


if __name__ == "__main__":
    state = run_once("AAPL")
    print("=" * 60)
    print(f"종목: {state.ticker}  |  시장 국면: {state.market_regime}")
    print(f"호출된 분석가: {state.selected_analysts}")
    print("=" * 60)
    print(state.final_recommendation)
