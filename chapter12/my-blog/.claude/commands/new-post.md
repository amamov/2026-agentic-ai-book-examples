---
description: 새 블로그 글 골격 파일을 src/content/posts/ 에 만든다
argument-hint: <글 제목>
---

다음 단계를 정확한 순서로 수행해 새 블로그 글 골격을 만드세요.

1. 오늘 날짜를 `YYYY-MM-DD` 형식으로 얻는다 (Bash: `date +%Y-%m-%d`).
2. 글 제목 "$0" 을 slug 로 변환:
   - 영문은 그대로 소문자화, 공백·특수문자는 하이픈으로
   - 한글이 섞여 있으면 영문 키워드만 추출 (예: "Astro 의 Content Collections 정리" → `astro-content-collections`)
   - 순수 한글 제목이면 핵심 명사 2~3 개를 영문으로 의역 (예: "에이전트의 진화" → `agent-evolution`). 영문 의역이 어색하면 한 줄로 사용자에게 확인 요청.
3. 파일 경로: `src/content/posts/<날짜>-<slug>.md`
4. 다음 frontmatter + 골격 본문으로 파일 생성:

```markdown
---
title: "$0"
description: "<160자 이내 SEO 설명 — 글의 핵심 요지>"
date: <YYYY-MM-DD>
tags: ["<태그1>", "<태그2>"]
draft: true
---

(첫 단락: 글의 핵심 결론 한 줄)

## 본문 소제목 1

## 본문 소제목 2

## 마무리
```

5. 파일 생성 후 경로를 한 줄로 보고하고, draft: true라서 npm run build 결과물에서는 빠지고 개발 서버(npm run dev)에서는 '(초안)'으로 표시된다고 알려라.
