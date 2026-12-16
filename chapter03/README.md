# 3장. [에이전트 1] 질문에 답하고 정보도 찾아 주는 파이썬 튜터 만들기

책 23~52쪽 예제입니다. LangGraph로 파이썬 튜터 챗봇을 만들고, 현재 시각 Tool과 네이버 블로그 검색 Tool을 연결합니다.

## 준비

```bash
cd chapter03
uv sync
cp .env.example .env   # 값을 채운다
```

필요한 키

- `OPENAI_API_KEY`: 모든 예제
- `NAVER_API_HUB_CLIENT_ID`, `NAVER_API_HUB_CLIENT_SECRET`: 네이버 API 허브(검색 API, 블로그). 3.3.2절의 `search_naver_blog`에서만 사용합니다. 키가 없어도 다른 예제는 실행되고, `chat_loop_with_tools.py`에서 블로그 검색을 요청하면 튜터가 검색 오류를 안내합니다.

## 파일과 실행 순서

| 예제 | 파일 | 실행 |
|---|---|---|
| 3.3 | `env_check.py` | `uv run python env_check.py` |
| 3.4 | `hello_llm.py` | `uv run python hello_llm.py` |
| 3.5~3.8 | `chatbot.py` | `uv run python chatbot.py` |
| 3.9 | `chat_loop.py` | `uv run python chat_loop.py` (종료: `quit`) |
| 3.10, 3.12 | `tools_basic.py` | 파이썬 대화형 환경에서 확인(아래) |
| 3.13, 3.14 | `chatbot_with_tools.py` | `chat_loop_with_tools.py`가 불러온다 |
| 3.15 | `chat_loop_with_tools.py` | `uv run python chat_loop_with_tools.py` |

`tools_basic.py` 확인(책 40쪽, 47쪽)

```text
uv run python
>>> from dotenv import load_dotenv; load_dotenv()
>>> from tools_basic import get_current_time, search_naver_blog
>>> get_current_time.invoke({})
>>> search_naver_blog.invoke({"query": "파이썬 3.13 새 기능", "display": 3})
```

`chatbot.py`, `tools_basic.py`, `chatbot_with_tools.py`는 책에서 「이어서 작성」한 조각을 합친 최종 파일입니다.

## 버전

책 예제 3.1의 고정 버전을 그대로 씁니다(`langchain-openai==0.2.14`, `langgraph==0.6.7`, `python-dotenv==1.2.3`, `requests==2.32.3`, `tzdata==2026.3`). `requires-python`은 책 전체 기준에 맞춰 `">=3.12,<3.14"`로 두었습니다.

- `langchain-openai==0.2.14`는 `ChatOpenAI(reasoning_effort="none")`를 지원하며, 요청 본문에 `reasoning_effort: "none"`이 실려 `gpt-6-luna`가 `temperature=0.3`을 받아들입니다. langgraph 0.6.7과 함께 설치·실행됩니다(2026-12-16 확인).
- 의존성 해석 결과 `langchain-core`는 0.3.x 최신판(확인 시점 0.3.86)이 설치됩니다. 0.3.85부터 실행할 때마다 `LangChainPendingDeprecationWarning: The default value of allowed_objects will change...` 경고가 한 번 출력됩니다. 동작에는 영향이 없습니다. 경고를 없애려면 `pyproject.toml`의 dependencies에 `"langchain-core==0.3.84"`를 추가하고 `uv sync`를 다시 실행합니다.

## 참고

- 책의 코드 표기 오류(둥근 따옴표, 시스템 프롬프트 문자열 사이 공백 누락)는 저장소 코드에서 바로잡았습니다.
- `chat_loop.py`와 `chat_loop_with_tools.py`의 입력 프롬프트는 실행 결과 예시와 같은 `"나 : "`로 맞췄습니다.
