# 5장 주식 시장의 흐름을 읽는 나만의 AI 펀드 매니저 (CrewAI Flow)

책 93~136쪽. CrewAI Flow의 `@start`, `@listen`, `@router`, `or_`로 시장 국면에 따라 분석가 Crew를 골라 부르고, 포트폴리오 매니저가 결과를 종합한다.

## 준비

```bash
cd chapter05
uv sync
cp .env.example .env    # OPENAI_API_KEY 값을 채운다
```

- 필요한 키: `OPENAI_API_KEY` (5.5절부터). 5.2절 예제와 5.4절 Tool 단독 테스트는 키 없이 실행된다.
- 데이터: yfinance로 야후 파이낸스에서 미국 시장 데이터를 받는다. 키는 필요 없고 인터넷 연결만 있으면 된다.

## 파일과 실행 순서

| 책 | 파일 | 실행 |
|---|---|---|
| 예제 5.2 | `minimal_flow.py` | `uv run python minimal_flow.py` |
| 예제 5.3 | `conditional_flow.py` | `uv run python conditional_flow.py` |
| 예제 5.4 | `fan_in_flow.py` | `uv run python fan_in_flow.py` |
| 예제 5.5 | `flow_with_crew.py` | 연결 방식만 보여 주는 축약 예제라 실행하지 않는다 |
| 예제 5.9~5.11 | `tools.py` | 5.4.6절 대화형 셸 테스트(아래) |
| 예제 5.7, 5.12~5.21 | `fund_flow.py` | 5.5.6절, 5.6.5절 대화형 셸 테스트 |
| 예제 5.22 | `main.py` | `uv run python main.py` |
| 예제 5.23 | `check_state.py` | `uv run python check_state.py` |
| 예제 5.24 | `compare_tickers.py` | `uv run python compare_tickers.py` |

5.4.6절 Tool 단독 테스트:

```python
# uv run python
>>> from tools import get_market_index, get_stock_ohlcv, get_stock_fundamental
>>> get_market_index.run(days=30)
>>> get_stock_ohlcv.run(ticker="AAPL", days=60)
>>> get_stock_fundamental.run(ticker="AAPL")
```

5.7.6절 Flow 시각화: `from fund_flow import FundFlow; FundFlow().plot("fund_flow_graph")` (아래 참고).

## 책과 다른 점

- CrewAI는 책의 0.177.0 대신 `crewai[tools]==1.15.52`를 쓴다. 0.177.0은 `gpt-6-luna`가 `stop` 매개변수를 받지 않아 첫 호출에서 멈춘다. 1.15.52는 책 코드 그대로 동작한다.
- CrewAI 1.x는 터미널에서 실행할 때마다 끝에 「View trace? [y/N] (20s timeout)」 확인 창을 띄웁니다. `.env`에 `CREWAI_TRACING_ENABLED=false`를 넣으면 뜨지 않습니다(`.env.example`에 넣어 두었습니다).
- CrewAI 1.x의 `plot("fund_flow_graph")`은 작업 폴더가 아니라 임시 폴더에 확장자 없는 파일로 그래프를 만들고 브라우저로 바로 엽니다. 반환값이 그 파일 경로입니다. 라우터의 문자열 라벨 화살표는 정적으로 추론되지 않는다는 경고가 함께 나옵니다.
- 1.x에서는 `FundFlow()`를 만들거나 메서드를 직접 부를 때(5.7.2절) 「Starting Flow Execution」, 「Using Tool」 같은 로그가 나오지 않고 반환값만 나온다.
- 예제 5.12의 `manager_llm = LLM(model="gpt-6-luna", temperature=0.3)` 줄은 바로 위 정의를 덮어쓰는 남은 줄이라 뺐다.
- `tools.py`의 두 가격 Tool은 `history()` 결과에서 종가가 빈(NaN) 행을 뺀다. 장 마감 직후 등에 마지막 거래일 행의 종가가 NaN으로 와서 `latest_close`와 `change_pct`가 `nan`이 되는 경우가 있다.
- `get_stock_fundamental`은 종목 이름(`longName`, `shortName`)이 없으면 `available=False`를 돌려준다. yfinance 1.3.0은 없는 종목 코드에도 `{'trailingPegRatio': None}`을 돌려주므로 `if not info:`만으로는 잘못된 코드를 걸러 내지 못한다.
- 출력되는 수치와 시장 국면(bull, bear, neutral), 투자 의견은 실행 날짜와 LLM 응답에 따라 달라진다. 이 예제는 교육용이며 투자 자문이 아니다.

## 버전

책의 `pyproject.toml`에서 `crewai[tools]`만 1.15.52로 올렸다(python-dotenv 1.2.3, yfinance 1.3.0, pandas 2.2.3은 그대로).
