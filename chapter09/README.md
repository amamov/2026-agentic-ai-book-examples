# 9장 [에이전트 7] PDF를 읽고 답하는 나만의 레시피 AI 만들기

책 243~283쪽. OpenAI 임베딩(text-embedding-3-small)과 ChromaDB, pypdf로 만든 Naive RAG 레시피 추천 에이전트(Google ADK)입니다.

## 준비

1. 의존성 설치

   ```bash
   cd chapter09
   uv sync
   ```

2. `.env.example` 을 `.env` 로 복사하고 `OPENAI_API_KEY` 를 채웁니다.

3. 레시피 PDF 내려받기(9.5.1절). PDF 는 이 저장소에 들어 있지 않습니다.
   - https://github.com/amamov/2026-agentic-ai-book-recipes-pdf 에서 [Code] > [Download ZIP] 으로 받습니다.
   - 압축을 풀고 `cookbook_recipes_sangseok.pdf` 를 `chapter09/data/` 폴더를 만들어 넣습니다.

   ```
   chapter09/
   └── data/
       └── cookbook_recipes_sangseok.pdf
   ```

## 실행 순서 (모두 chapter09 폴더에서)

| 순서 | 명령 | 책 위치 | 키 필요 |
|---|---|---|---|
| 1 | `uv run python embed_check.py` | 9.4.2 | OpenAI |
| 2 | `uv run python cos_check.py` | 9.4.3 | OpenAI |
| 3 | `uv run python pdf_check.py` | 9.5.2 | 없음 |
| 4 | `uv run python chunks_preview.py` | 9.5.4 | 없음 |
| 5 | `uv run python indexer.py` | 9.6.1 | OpenAI |
| 6 | `uv run python retriever_check.py` | 9.6.3 | OpenAI |
| 7 | `uv run python filter_effect.py` | 9.6.3 | OpenAI |
| 8 | `uv run adk web` 후 브라우저에서 recipe_agent 선택 | 9.7.4 | OpenAI |
| 9 | `uv run python adk_chat.py` | 9.7.4 | OpenAI |

- `chunk_by_length.py`, `chunk_by_heading.py` 는 함수만 정의한 파일이라 직접 실행하지 않습니다. `chunk_by_heading.py` 는 `chunks_preview.py` 가 가져다 씁니다.
- `indexer.py` 는 반드시 chapter09 폴더에서 실행합니다. 실행하면 `chroma_db/` 폴더가 생기고, `recipe_agent/retriever.py` 는 이 폴더를 읽습니다(9.8.3절 Q4).
- 6~9번은 5번(`indexer.py`)을 먼저 실행해야 동작합니다.

## 참고

- 모델은 `openai/gpt-6-luna` 이고, 함수 Tool 과 함께 쓰기 위해 `extra_body={"reasoning_effort": "none"}` 을 넘깁니다.
- `adk web` 왼쪽 목록에는 `recipe_agent` 와 함께 `chroma_db`, `data` 폴더도 보입니다. ADK 가 하위 폴더를 모두 목록에 올리기 때문이며, `recipe_agent` 를 고르면 됩니다.
- 검색 순서와 distance 값, LLM 답변 문구는 실행할 때마다 조금 다를 수 있습니다.
- 버전은 책 예제 9.3 그대로입니다(google-adk 1.33.0, litellm 1.77.1, python-dotenv 1.1.1, openai 2.24.0, chromadb 1.5.9, pypdf 6.11.0). 이대로 `uv sync` 와 전체 실행을 확인했습니다.
- 책 본문 260쪽은 파일 이름을 `chunks_by_length.py` 로 안내하지만 예제 9.7 의 File 표기를 따라 `chunk_by_length.py` 로 두었습니다.
