# 12장 Claude Code와 MCP로 개인 블로그 자동화하기

책 352~400쪽. `npm create astro@latest`로 만든 Astro 블로그(`my-blog/`)에 Claude Code 설정(CLAUDE.md, settings.json, 슬래시 커맨드, Hook, Skill, Sub-agent, .mcp.json)을 얹은 최종 상태다.

## 폴더

- `my-blog/`: 책의 작업 디렉터리. `node_modules`, `dist`, `.astro`는 빼고 소스만 두었다. `AGENTS.md`, `README.md`, `.vscode/`, `public/favicon.*`은 Astro minimal 템플릿이 만든 파일이다
- `home/.claude/CLAUDE.md`: 예제 12.2 사용자 범위 규칙. 실제로는 `~/.claude/CLAUDE.md`에 둔다

## 준비와 빌드

```bash
cd my-blog
npm install          # package-lock.json 기준이면 npm ci
npm run build        # 초안(draft: true)만 있으므로 1 page(s) built
npm run dev          # http://localhost:4321, 초안 글에 (초안) 표시
```

검증 당시 `npm create astro@latest`는 Astro 7.5.2를 받았고 `package.json`의 `engines.node`는 `>=22.23.4`다.

## Claude Code 설정

- Claude Code 설치(`npm install -g @anthropic-ai/claude-code`)와 로그인은 책 357~358쪽을 따른다
- `chmod +x .claude/hooks/check-frontmatter.sh`(macOS, 리눅스). 저장소에는 실행 권한을 켠 상태로 두었다
- `.mcp.json`에는 `imagetools`, `fetch`, `fs-blog` 세 서버가 들어 있다(책의 `claude mcp add` 세 번을 마친 상태). 처음 대화형 세션에서 사용 승인을 받는다
- `imagetools`는 11장 서버다. 11장 폴더의 상위 폴더에서 먼저 띄운다

```bash
uv run --project chapter11 python chapter11/imagetools_server.py
```

- `fs-blog`는 `./public/images`가 있어야 시작된다. 12.7.3절에서 `public/images/agentic.png`(가로 1,000픽셀 이상 PNG)를 직접 넣는다

## 원고와 다르게 둔 곳(조판 오류 반영)

- CLAUDE.md, new-post.md, SKILL.md의 인라인 코드와 코드 펜스를 백틱으로 복원했다(조판본은 작은따옴표)
- `src/pages/index.astro`의 링크는 템플릿 리터럴 `` {`/posts/${post.id}/`} ``이다
- `.claude/commands/new-post.md`의 slug 단계 인수는 `$0`이다
- 줄이 길어 책에서 꺾인 코드(Hook의 `python3 -c`, `printf` 줄 등)는 한 줄로 이었다

## 필요한 키

- Claude 구독 로그인 또는 `ANTHROPIC_API_KEY`(셸 환경 변수). 빌드와 Hook 단독 시험에는 키가 필요 없다
