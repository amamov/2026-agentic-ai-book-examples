# 11장 MCP와 A2A로 Tool과 에이전트 연결하기

책 319~351쪽. MCP 서버·클라이언트(stdio, Streamable HTTP), 외부 MCP(fetch, filesystem)를 쓰는 ADK 에이전트, FastAPI로 만든 A2A 번역 에이전트.

## 준비

- uv, Node.js(filesystem MCP를 `npx`로 실행. 책 기준 Node.js 24 이상)
- `.env.example`을 `.env`로 복사하고 `OPENAI_API_KEY`를 채운다(11.5절, 11.6절에서 사용)

```bash
uv sync
uv run mcp version          # MCP version 1.27.1
```

## 실행 순서

```bash
# 11.3 echo 서버(stdio). 클라이언트가 서버를 자식 프로세스로 띄운다
uv run python echo_client.py

# 11.4 이미지 편집 서버(Streamable HTTP)
uv run python make_test_image.py        # test.png 생성
uv run python imagetools_server.py      # 터미널 1, http://127.0.0.1:8000/mcp
uv run python imagetools_client.py      # 터미널 2

# 11.5 외부 MCP + ADK 에이전트
mkdir sandbox
echo "안녕 MCP" > sandbox/hello.txt
echo "test data" > sandbox/data.csv
uv run python adk_chat.py               # mcp_agent.py 의 root_agent 를 실행

# 11.6 A2A
uv run python a2a_translator_server.py  # 터미널 1, http://127.0.0.1:9001/
curl -s http://localhost:9001/.well-known/agent-card.json
uv run python a2a_client_demo.py        # 터미널 2
```

서버는 확인이 끝나면 Ctrl + C 로 끈다.

## 필요한 키

- `OPENAI_API_KEY`: `adk_chat.py`(LiteLLM 경유 `openai/gpt-6-luna`), `a2a_translator_server.py`(`gpt-6-luna`)
- echo, imagetools 예제는 키가 필요 없다

## 참고

- `pyproject.toml`은 책의 예제 11.1, 11.7, 11.6.2절 추가분을 합친 최종본이다. 버전은 책 표기 그대로이며 이 조합으로 `uv sync`와 전 예제 실행을 확인했다(Python 3.13).
- `a2a_translator_server.py`가 쓰는 `openai`, `uvicorn`은 `pyproject.toml`에 직접 적혀 있지 않지만 `litellm`, `mcp[cli]`가 함께 설치하므로 그대로 동작한다.
- `imagetools_client.py`의 주소는 `http://127.0.0.1:8000/mcp/`(끝 슬래시)다. 서버가 `/mcp`로 307 리다이렉트하고 클라이언트가 따라가므로 `/mcp`, `/mcp/` 둘 다 연결된다.
- `adk_chat.py` 실행 끝에 `Error on session runner task: Cancelled via cancel scope ...` 같은 줄이 stderr로 나올 수 있다. MCP 연결을 정리할 때 나오는 로그이며 결과에는 영향이 없다.
- `npx`를 처음 실행할 때 npm 설치 메시지가 stdio로 섞여 `Failed to parse JSONRPC message` 경고가 여러 줄 나올 수 있다. 두 번째 실행부터는 나오지 않는다.
- 생성물(`test*.png`, `sandbox/`)은 저장소에 넣지 않았다. 위 명령으로 만든다.
