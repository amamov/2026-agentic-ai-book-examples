# 『한 번에 끝내는 AI 에이전트 개발 올인원』 예제 코드

제이펍 『한 번에 끝내는 AI 에이전트 개발 올인원』(윤상석 지음)의 장별 예제 코드 저장소입니다. 책의 `File` 표기와 같은 경로·파일 이름으로 두었고, 책에서 여러 번 이어 쓰는 파일은 마지막 완성본을 두었습니다.

## 폴더

| 폴더 | 장 | 주요 기술 |
|---|---|---|
| [chapter01](chapter01) | 1장 AI 에이전트를 만들기 위한 첫걸음 | 환경 점검 스크립트(hello.py) |
| (없음) | 2장 AI 에이전트는 어떻게 움직일까? | 개념 장이라 예제 코드가 없습니다 |
| [chapter03](chapter03) | 3장 질문에 답하고 정보도 찾아 주는 파이썬 튜터 | LangGraph, Tool, 네이버 검색 API |
| [chapter04](chapter04) | 4장 매일 아침 AI 뉴스를 정리하는 브리핑 팀 | CrewAI, APScheduler, pytest |
| [chapter05](chapter05) | 5장 주식 시장의 흐름을 읽는 나만의 AI 펀드 매니저 | CrewAI Flow, yfinance |
| [chapter06](chapter06) | 6장 스스로 글을 검토하고 개선하는 콘텐츠 매니저 | CrewAI Flow 루프, 위키피디아 |
| [chapter07](chapter07) | 7장 대화를 기억하는 심리 상담 보조 에이전트 | 구글 ADK, LiteLLM, 콜백 |
| [chapter08](chapter08) | 8장 기획부터 영상 합성까지, 쇼츠 제작 에이전트 | ADK Sequential·Loop·Parallel 에이전트, gTTS, ffmpeg |
| [chapter09](chapter09) | 9장 PDF를 읽고 답하는 나만의 레시피 AI | 임베딩, ChromaDB, pypdf, RAG |
| [chapter10](chapter10) | 10장 기업 데이터의 관계를 읽는 지식 그래프 AI | Neo4j, Cypher, Text2Cypher |
| [chapter11](chapter11) | 11장 MCP와 A2A로 Tool과 에이전트 연결하기 | MCP 서버·클라이언트, A2A |
| [chapter12](chapter12) | 12장 Claude Code와 MCP로 개인 블로그 자동화하기 | Claude Code, Astro, Hook·Skill·Sub-agent |
| [chapter13](chapter13) | 13장 하네스 엔지니어링으로 믿고 맡길 수 있는 에이전트 | Claude Code 하네스, Hook |

장마다 `README.md`에 책 쪽 범위, 실행 순서, 필요한 키, 책과 다르게 둔 부분을 적었습니다.

## 준비물

- 파이썬 3.12 이상 3.14 미만
- [uv](https://docs.astral.sh/uv/) (장마다 독립된 가상 환경을 만듭니다)
- API 키
  - `OPENAI_API_KEY`: 3~11장 (모델 `gpt-6-luna`, 9장 임베딩 `text-embedding-3-small`)
  - `NAVER_API_HUB_CLIENT_ID`, `NAVER_API_HUB_CLIENT_SECRET`: 3장 네이버 블로그 검색 Tool
  - 12·13장은 Claude Code 로그인(구독 또는 `ANTHROPIC_API_KEY`)
- 장별 추가 준비: 8장 ffmpeg, 10장 Neo4j(도커), 11·12장 Node.js

## 실행 방법

```bash
git clone https://github.com/amamov/2026-agentic-ai-book-examples.git
cd 2026-agentic-ai-book-examples/chapter03
uv sync
cp .env.example .env   # 키 값을 채웁니다
uv run python chatbot.py
```

다른 장도 같은 순서입니다. 장 폴더로 들어가 `uv sync`로 책에 고정된 버전을 설치하고, 장 README의 명령으로 실행합니다. `.env`는 `.gitignore`에 들어 있으니 키를 커밋하지 않도록 주의하세요.

## 9장 레시피 PDF

9장에서 쓰는 레시피 PDF는 별도 저장소에 있습니다. [amamov/2026-agentic-ai-book-recipes-pdf](https://github.com/amamov/2026-agentic-ai-book-recipes-pdf)에서 받아 9장 README 안내대로 둡니다.

## 책과 다른 부분

책 조판본에서 깨진 따옴표·들여쓰기, 그리고 지금 모델·라이브러리 조합에서 그대로는 실행되지 않는 몇 곳은 동작하는 코드로 고쳐 두었습니다. 고친 곳은 각 장 README에 쪽수와 함께 적었습니다. 라이브러리와 모델 API는 빠르게 바뀌므로, 책과 다른 버전을 쓸 때는 각 프레임워크의 공식 문서를 먼저 확인하세요.
