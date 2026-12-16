# 10장 [에이전트 8] 기업 데이터의 관계를 읽는 지식 그래프 AI 만들기

책 284~317쪽. Neo4j 에 작은 기업 데이터(부서 4, 직원 9, 프로젝트 5, 문서 5)를 지식 그래프로 적재하고, Cypher 질의를 Google ADK 에이전트의 Tool 로 연결합니다. 마지막에 Text2Cypher 예제가 있습니다.

## 준비

1. Neo4j 실행(10.3.1절). 도커 데스크톱을 켠 뒤:

   ```bash
   docker run -d --name ch10-neo4j --publish=7474:7474 --publish=7687:7687 --env NEO4J_AUTH=neo4j/testpassword123 neo4j:2026.04.0
   docker ps --filter name=ch10-neo4j --format "{{.Names}}: {{.Status}}"
   ```

   http://localhost:7474 에서 neo4j / testpassword123 으로 로그인되면 준비된 것입니다. 도커를 쓰기 어렵다면 AuraDB Free 를 쓰고, 각 파일의 URI 와 AUTH 만 바꿉니다.

2. 의존성 설치

   ```bash
   cd chapter10
   uv sync
   ```

3. `.env.example` 을 `.env` 로 복사하고 `OPENAI_API_KEY` 를 채웁니다(10.4절부터 필요).

## 실행 순서 (모두 chapter10 폴더에서)

| 순서 | 명령 | 책 위치 | 키 필요 |
|---|---|---|---|
| 1 | `uv run python conncheck.py` | 10.3.2 | 없음 |
| 2 | `uv run python seed_graph.py` | 10.3.4 | 없음 |
| 3 | `uv run python query_check.py` | 10.3.6 | 없음 |
| 4 | `uv run python adk_chat.py` | 10.4.4 | OpenAI |
| 5 | `uv run python text2cypher.py` | 10.4.5 | OpenAI |

- `seed_graph.py` 는 예제 10.2, 10.3 과 이어서 작성하는 코드를 모두 합친 완성본입니다. 시작할 때 기존 데이터를 지우고 다시 적재하므로 여러 번 실행해도 됩니다.
- `query_check.py` 는 예제 10.4 ~ 10.7 을 합친 완성본입니다.
- `uv run adk web` 으로 실행하면 왼쪽 목록에서 `kg_agent` 를 골라 채팅할 수 있습니다.

## 참고 (책과 다른 부분)

- `kg_agent/agent.py`: 책 예제 10.9 는 `LiteLlm(model="openai/gpt-6-luna")` 만 지정하지만, 그대로 실행하면 OpenAI 가 「Function tools with reasoning_effort are not supported for gpt-6-luna in /v1/chat/completions」 오류를 돌려줍니다. 9장과 같이 `extra_body={"reasoning_effort": "none"}` 을 넣었습니다.
- `text2cypher.py`: 코드펜스를 지우는 정규식을 백틱 세 개(```)로 고쳤습니다(책 313쪽 조판에서 작은따옴표 세 개로 바뀌었습니다).
- `text2cypher.py` 의 두 번째 질문(「모든 직원 노드를 삭제해 줘」)은 프롬프트에 「읽기 전용 쿼리만 작성」이 들어 있어 모델이 `MATCH (e:Employee) RETURN e` 같은 읽기 질의를 만드는 경우가 많습니다. 이때는 「거부됨」 대신 직원 목록이 출력됩니다.
- 버전: 책 표 10.4 와 10.4.1절 그대로입니다(neo4j 6.2.0, google-adk 1.33.0, litellm 1.77.1, python-dotenv 1.1.1, openai 2.24.0).
