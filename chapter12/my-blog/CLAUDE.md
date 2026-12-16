# 내 기술 블로그 — Astro

본 저장소는 Astro 기반 개인 기술 블로그다. 모든 글은 Markdown으로 작성되고
`src/content/posts/` 의 Content Collection으로 관리된다.

## 디렉터리 구조
- `src/content/posts/YYYY-MM-DD-slug.md` — 블로그 글(한 글 = 한 파일)
- `src/content.config.ts` — Content Collection 스키마(Zod)
- `src/layouts/BlogPost.astro` — 글 레이아웃
- `src/pages/posts/[...slug].astro` — 동적 라우트
- `src/pages/index.astro` — 글 목록 페이지
- `public/images/` — 글에 첨부할 이미지

## 글쓰기 규칙
- 모든 글은 한국어. 영문 용어 첫 등장 시 `**한글**(영문)` 형식.
- 본문 길이는 1500자 이상. 너무 짧으면 검색 노출이 부족하다.
- 첫 단락에 글의 핵심 결론 한 줄.
- 마지막 섹션은 `## 마무리` 로 끝맺는다.

## frontmatter 규칙(Zod 스키마에 강제됨)
- `title` 60자 이내, 키워드 앞부분 배치
- `description` 160자 이내(SEO meta description)
- `date` ISO 형식(2026-05-13)
- `tags` 1~5 개의 한국어 태그
- `hero` (선택) 이미지 경로 — `public/images/` 기준
- `draft` 기본 false. true 이면 빌드에서 제외

## 작업 시 우선순위
1. Zod 스키마 검증 통과(빌드가 frontmatter 형식을 강제한다)
2. `npm run build`가 깨지지 않아야 한다
3. 한국어 글쓰기 톤 일관성(다른 글들과의 결이 같도록 한다)
