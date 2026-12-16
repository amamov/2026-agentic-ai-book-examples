# 6장 스스로 글을 검토하고 개선하는 콘텐츠 매니저 (CrewAI Flow 루프)

책 137~170쪽. 리서처가 위키피디아 자료를 모으고, 작가가 쓴 블로그 글을 SEO 크리틱이 평가해 80점 미만이면 다시 쓰게 하는 피드백 루프다.

## 준비

```bash
cd chapter06
uv sync
cp .env.example .env    # OPENAI_API_KEY 값을 채운다
```

- 필요한 키: `OPENAI_API_KEY`. 위키피디아 API는 키가 필요 없다.
- `tools.py`의 `WIKI_HEADERS` User-Agent 괄호 안을 자신의 저장소 주소나 이메일로 바꾼다. 반드시 영문(ASCII)으로 적는다. 책의 `<내 저장소>`, `<내 이메일>`처럼 한글이 남아 있으면 요청이 `'latin-1' codec can't encode` 오류로 실패하고, Tool은 예외를 삼켜 빈 결과를 돌려준다. User-Agent를 아예 빼면 위키피디아가 403으로 막는다.

## 파일과 실행 순서

| 책 | 파일 | 실행 |
|---|---|---|
| 예제 6.4~6.5 | `tools.py` | 6.4.4절 대화형 셸 테스트(아래) |
| 예제 6.6~6.13 | `flow.py` | 6.5.4절 리서처·작가 단독 테스트 |
| 예제 6.14 | `main.py` | `uv run python main.py` |

예제 6.1, 6.2와 6.2절의 미리보기 코드는 책에서 파일로 만들지 않는 설명용 코드라 넣지 않았다.

6.4.4절 Tool 단독 테스트:

```python
# uv run python
>>> from tools import wikipedia_search, calculate_seo_score
>>> r = wikipedia_search.run(query="AI agent", limit=2)
>>> r = calculate_seo_score.run(content="# AI agent\n\nAn AI agent is software.\n", keyword="AI agent")
>>> r["total_score"], r["summary"]
(14, '길이 1/25, 키워드 0/25, 구조 5/25, 가독성 8/25')
```

`main.py`를 실행하면 `output/` 폴더에 발행한 마크다운 파일이 생긴다. 6.8.1절처럼 주제를 바꿔 실행할 수 있다.

```bash
uv run python -c "from main import run_once; s = run_once('LangGraph'); print(s.iteration, s.seo_score)"
```

6.7.4절 Flow 시각화: `from flow import BlogFlow; BlogFlow().plot("blog_flow_graph")` (아래 참고).

## 책과 다른 점

- CrewAI는 책의 0.177.0 대신 `crewai[tools]==1.15.52`를 쓴다(이유는 5장 README와 같다). 1.15.52가 `requests>=2.33.0`을 요구하므로 `requests`도 2.32.3에서 2.34.2로 올렸다.
- CrewAI 1.x는 터미널에서 실행할 때마다 끝에 「View trace? [y/N] (20s timeout)」 확인 창을 띄웁니다. `.env`에 `CREWAI_TRACING_ENABLED=false`를 넣으면 뜨지 않습니다(`.env.example`에 넣어 두었습니다).
- CrewAI 1.x의 `plot("blog_flow_graph")`은 작업 폴더가 아니라 임시 폴더에 확장자 없는 파일로 그래프를 만들고 브라우저로 바로 엽니다. 반환값이 그 파일 경로입니다. 라우터의 문자열 라벨 화살표는 정적으로 추론되지 않는다는 경고가 함께 나옵니다. 「Plot saved as ...」 문구도 나오지 않는다.
- 작가 Task의 「마크다운 코드 블록(''')」은 백틱 세 개(```)로 바로잡았다.
- `WIKI_HEADERS`의 User-Agent는 동작하는 영문 예시 값으로 넣었다. 실제로 쓸 때는 자신의 정보로 바꾼다.
- SEO 점수와 반복 횟수, 글 내용은 LLM 응답에 따라 실행마다 달라진다.

## 버전

책의 `pyproject.toml`에서 `crewai[tools]`(0.177.0 → 1.15.52)와 `requests`(2.32.3 → 2.34.2)를 올렸다. python-dotenv 1.2.3은 그대로다.
