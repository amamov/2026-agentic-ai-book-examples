# 7장 대화를 기억하는 심리 상담 보조 에이전트 만들기 (리나)

책 171~204쪽. Google ADK와 LiteLLM으로 만드는 심리 상담 보조 에이전트 리나(Lina)입니다.

## 파일

```
chapter07/
├── pyproject.toml
├── .env.example
├── adk_chat.py        # 예제 7.12 + 예제 7.17의 main() (두 시나리오 검증, 최종판)
└── lina/
    ├── __init__.py    # 예제 7.11
    ├── prompt.py      # 예제 7.9
    ├── safety.py      # 예제 7.15
    └── agent.py       # 예제 7.16 (before_model_callback을 붙인 최종판)
```

`lina/agent.py`와 `adk_chat.py`는 책에서 여러 번 고쳐 쓰는 파일이라 마지막 형태만 둡니다.

- 7.4.3절의 첫 리나(예제 7.10)는 최종판에서 `before_model_callback=lina_before_model` 한 줄과 safety 관련 import를 뺀 형태입니다.
- 7.5.3절(예제 7.12)과 7.5.4절(예제 7.13)은 `adk_chat.py`의 `main()`만 바꿔 실행합니다. 이 저장소의 `main()`은 7.7.3절(예제 7.17)판입니다.

## 준비

```bash
cd chapter07
uv sync
cp .env.example .env   # OPENAI_API_KEY 값을 채웁니다
```

필요한 키: `OPENAI_API_KEY` (모델 `openai/gpt-6-luna`를 LiteLLM으로 호출)

## 실행 순서

```bash
# 7.4.4절: 패키지가 불러와지는지 확인 (키 없이도 동작)
uv run python -c "from lina.agent import root_agent; print(root_agent.name, type(root_agent).__name__)"
# 출력: lina_agent LlmAgent

# 7.5.1절: 웹 채팅 UI (http://127.0.0.1:8000, 왼쪽 목록에서 lina 선택)
uv run adk web

# 7.5.3절, 7.7.3절: Runner로 두 시나리오 실행
uv run python adk_chat.py
```

## 참고 사항

- 의존성 표기: 책 예제 7.8은 `"dotenv==0.9.9"`로 적혀 있으나, 이 저장소는 다른 장과 같은 `python-dotenv==1.2.3`을 씁니다. `dotenv`는 `python-dotenv`를 끌어오는 별도 래퍼 패키지이고, 코드의 `from dotenv import load_dotenv`는 두 경우 모두 동작합니다. `google-adk==1.33.0`, `litellm==1.77.1`과 함께 `uv sync`가 정상 완료됩니다.
- `adk web`을 실행하면 프로젝트 루트에 `.adk/` 폴더(세션·아티팩트 저장소)가 생깁니다. 저장소에 올리지 않습니다(`.gitignore` 대상: `.env`, `.venv/`, `.adk/`, `__pycache__/`).
- 8000번 포트를 다른 프로그램이 쓰고 있으면 `uv run adk web --port 8765`처럼 포트를 바꿉니다.
- 리나는 ADK의 Session과 Callback을 익히기 위한 학습용 예제입니다. 실제 상담이나 진단을 대신하지 않습니다.
