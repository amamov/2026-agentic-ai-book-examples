# 4장. [에이전트 2] 매일 아침 AI 뉴스를 정리하는 브리핑 팀 만들기

책 53~91쪽 예제입니다. CrewAI로 뉴스 수집가·기사 편집자·큐레이터 세 에이전트가 국내외 AI 뉴스를 모아 브리핑 리포트를 만들고, APScheduler로 매일 아침 실행하며, pytest로 수집 Tool을 검증합니다.

## 준비

```bash
cd chapter04
uv sync
cp .env.example .env   # OPENAI_API_KEY 값을 채운다
```

필요한 키: `OPENAI_API_KEY` 하나. RSS 피드와 기사 페이지는 인터넷 연결만 있으면 됩니다.

## 파일과 실행 순서

| 예제 | 파일 | 실행 |
|---|---|---|
| 4.6 | `hello_crew.py` | `uv run python hello_crew.py` |
| 4.7~4.9 | `tools.py` | 파이썬 대화형 환경에서 확인(아래) |
| 4.10~4.12 | `news_crew.py` | `main.py`가 불러온다 |
| 4.13 | `main.py` | `uv run python main.py` (결과: `output/` 아래 파일 네 개) |
| 4.14 | `scheduler.py` | `uv run python scheduler.py` (매일 08:00 KST 실행, 종료는 Ctrl+C) |
| 4.15 | `tests/test_tools.py` | `uv run pytest -q` |

`tools.py` 확인(책 78쪽)

```text
uv run python
>>> from dotenv import load_dotenv; load_dotenv()
>>> from tools import fetch_korean_news, fetch_global_news, extract_article_body
>>> ko = fetch_korean_news.run(limit=3)
>>> gl = fetch_global_news.run(limit=3)
>>> len(extract_article_body.run(url=gl[0]["link"]))
```

`tools.py`, `news_crew.py`는 책에서 「이어서 작성」한 조각을 합친 최종 파일입니다.

## 책과 다른 점

- `hello_crew.py`, `news_crew.py`의 `LLM(...)`에 `additional_drop_params=["stop"]`를 한 줄 추가했습니다. `gpt-6-luna`는 `stop` 매개변수를 받지 않습니다. CrewAI 0.177.0은 이 오류를 받으면 `stop`을 빼고 다시 요청하는데, 이때 `extra_body`(`reasoning_effort: "none"`)까지 지워 `temperature=0.2`가 거절됩니다(`Unsupported value: 'temperature' does not support 0.2 with this model`). 처음부터 `stop`을 빼고 보내면 정상 실행됩니다.
- 큐레이터 Task 문자열의 목록 기호는 하이픈(`-`)으로 바로잡았고, 글로벌 뉴스 Tool의 `items.append` 들여쓰기를 맞췄습니다.

## 버전

책 예제 4.2의 고정 버전을 그대로 씁니다. `requests==2.34.2`는 PyPI에 있고 `uv sync`·실행 모두 됩니다(3장은 2.32.3).

## 참고(2026-12-16 확인)

- `stop`을 쓸 수 없어서 CrewAI 0.177.0의 텍스트 ReAct 루프가 불안정합니다. 모델이 `Action` 뒤에 `Observation`과 `Final Answer`까지 지어서 한 번에 내보내면 CrewAI가 Tool을 실행하지 않고 지어낸 답을 그대로 받습니다. 확인 실행 두 번 모두 네 Task 가운데 하나 이상이 빈 목록이나 「도구를 호출하지 못했다」로 끝났습니다. 다시 실행하면 결과가 달라집니다. CrewAI 1.x(1.15.52, `beautifulsoup4==4.13.4` 필요)는 네이티브 Tool 호출을 써서 같은 코드가 수정 없이 끝까지 동작하는 것을 확인했습니다.
- AI타임스, 더에이아이 기사는 현재 페이지 구조에서 첫 `<article>` 태그가 로고 영역이라 `extract_article_body`가 빈 문자열을 돌려줍니다. 책 설명대로 편집자는 RSS `summary`로 요약합니다. 전자신문과 해외 매체는 본문을 가져옵니다.
- `uv run pytest -q`는 `2 passed` 뒤에 `Exception ignored in: <crewai.llm.FilteredStream ...> ValueError: I/O operation on closed file.`이 붙어 나옵니다. CrewAI 0.177.0의 출력 필터 문제이며 테스트 결과(종료 코드 0)에는 영향이 없습니다.
- 스케줄러 로그의 시각에는 `2026-12-16 16:56:15,690`처럼 밀리초가 붙고, APScheduler 자체 로그(`Added job ...`, `Scheduler started`)도 함께 나옵니다.
