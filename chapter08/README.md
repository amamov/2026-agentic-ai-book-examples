# 8장 기획부터 영상 합성까지, 쇼츠 제작 에이전트 만들기

책 205~242쪽. Google ADK의 SequentialAgent, LoopAgent, ParallelAgent를 중첩해 주제 한 줄로 세로형 쇼츠 MP4와 메타데이터 JSON을 만드는 예제입니다.

## 파일

```
chapter08/
├── pyproject.toml
├── .env.example
├── adk_chat.py        # 예제 8.17 (최종 root_agent 실행판)
└── shorts/
    ├── __init__.py    # 예제 8.16
    ├── schemas.py     # 예제 8.4
    ├── planner.py     # 예제 8.5~8.8 (기획자 LoopAgent)
    ├── maker.py       # 예제 8.10~8.12 (콘텐츠 제작 ParallelAgent)
    ├── tools.py       # 예제 8.13 (gTTS + ffmpeg 영상 합성 Tool)
    └── agent.py       # 예제 8.15 (전체 SequentialAgent)
```

`adk_chat.py`는 책에서 세 번 고쳐 쓰는 파일이라 마지막 형태(예제 8.17)만 둡니다.

- 8.4.6절(예제 8.9)과 8.5.5절의 중간 확인판은 책 순서대로 `shorts/__init__.py`와 `shorts/agent.py`를 만들기 **전에** 실행하는 코드입니다. 이 저장소처럼 `shorts/__init__.py`가 `agent` 모듈을 불러오는 상태에서 8.5.5절의 임시 `root_agent`(`planner_maker`)를 만들면 `Agent 'content_planner' already has a parent agent` 오류가 납니다. ADK는 한 에이전트를 두 부모에 붙이지 못하기 때문입니다. 중간 단계를 다시 해 보려면 `shorts/__init__.py`를 잠시 빈 파일로 두고 실행합니다.

## 준비

```bash
cd chapter08
uv sync
cp .env.example .env   # OPENAI_API_KEY 값을 채웁니다
ffmpeg -version        # 없으면 8.3.2절대로 설치 (brew install ffmpeg 등)
```

필요한 키: `OPENAI_API_KEY` (모델 `openai/gpt-6-luna`를 LiteLLM으로 호출)

필요한 프로그램: `ffmpeg` (파이썬 패키지가 아니라 별도 설치), gTTS가 쓰는 인터넷 연결

## 실행 순서

```bash
# 8.8.3절 Q4: 패키지가 불러와지는지 확인 (키 없이도 동작)
uv run python -c "from shorts.agent import root_agent; print(root_agent.name)"
# 출력: shorts_creator

# 8.7.2절: 웹 UI (http://127.0.0.1:8000, Select an app에서 shorts 선택 후 주제 입력)
uv run adk web

# 8.7.3절: Runner로 전체 흐름 실행 (주제: 아침 5분 스트레칭)
uv run python adk_chat.py
```

실행이 끝나면 `output/` 폴더에 `{timestamp}-{slug}.mp4`와 `{timestamp}-{slug}.json`이 생깁니다. 신별 MP3·MP4와 `concat_list.txt`는 임시 폴더(`shorts_` 접두어)에 만들어집니다.

## 참고 사항

- 의존성 표기: 책 예제 8.3은 `"dotenv==0.9.9"`로 적혀 있으나, 이 저장소는 다른 장과 같은 `python-dotenv==1.2.3`을 씁니다. `google-adk==1.33.0`, `litellm==1.77.1`, `gtts==2.5.4`와 함께 `uv sync`가 정상 완료됩니다.
- 생성물은 저장소에 올리지 않습니다(`.gitignore` 대상: `.env`, `.venv/`, `.adk/`, `output/`, `__pycache__/`). `adk web`을 실행하면 프로젝트 루트에 `.adk/` 폴더가 생깁니다.
- `output/` 폴더가 생긴 뒤 `adk web`을 다시 띄우면 앱 목록에 `output`도 함께 보입니다. 에이전트는 `shorts`를 고르면 됩니다.
- LLM 응답에 따라 점수, 반복 횟수, 신 수, 제목이 매번 달라집니다. 전체 실행 한 번에 LLM 호출이 최소 5회 일어납니다.
- 생성된 기획안·설명·해시태그는 사실 관계나 저작권을 자동 검증하지 않습니다. 발행 전에 사람이 확인해야 합니다.
