# 13장 하네스 엔지니어링으로 믿고 맡길 수 있는 에이전트 만들기

책 401~434쪽. 13.5절 학습 노트 보조 하네스(`study-notes/`)의 최종 상태다.

## 폴더

```
study-notes/
├── CLAUDE.md                 예제 13.1
├── progress.md               예제 13.3
├── docs/note-style.md        예제 13.2
├── notes/draft/, notes/published/   빈 폴더(.gitkeep)
└── .claude/
    ├── agents/note-writer.md, quality-reviewer.md, stale-cleaner.md   예제 13.4, 13.5, 13.8
    ├── hooks/check-citations.sh      예제 13.6 + 13.5.6절 topic 검사 추가분
    └── settings.json                 예제 13.7
```

## 사용

```bash
cd study-notes
chmod +x .claude/hooks/check-citations.sh   # macOS, 리눅스
claude
```

Claude Code 설치와 로그인은 12장을 따른다. Hook 스크립트는 `python3`, `awk`, `grep`을 쓴다(윈도우는 Git for Windows의 Git Bash).

## 원고와 다르게 둔 곳

- `settings.json`의 Hook 경로는 `check-citations.sh`다(조판본의 `check-frontmatter.sh`는 이 프로젝트에 없다)
- 13.5.6절의 topic 빈 문자열 검사는 마지막 `exit 0` 바로 앞에 넣었다
- `check-citations.sh`의 경로 패턴을 `*notes/*.md`에서 `*/notes/*.md`로 좁혔다. 책 그대로면 프로젝트 폴더 이름 `study-notes/`에도 걸려 `progress.md`, `CLAUDE.md`, `docs/note-style.md`를 Write로 저장할 때도 출처 검사가 돌아 차단된다
- 인라인 코드의 작은따옴표를 백틱으로 복원했고, 책에서 꺾인 긴 줄은 한 줄로 이었다

## 필요한 키

- Claude 구독 로그인 또는 `ANTHROPIC_API_KEY`(셸 환경 변수). Hook 단독 시험에는 키가 필요 없다
