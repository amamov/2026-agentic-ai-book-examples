# Note Style Guide

## 형식
- 한 노트 = 한 개념
- 분량: 300~800 자
- 헤딩: H2(`##`) 까지만

## 출처
- 외부 사실은 모두 [^1] 형식 각주
- 각 노트 하단에 ## 참고문헌 섹션
- URL 출처는 접근일자 포함(예: `https://www.w3.org/TR/rdf11-primer/ (2026-11-04 접근)`)

## frontmatter 필수 필드
- title(문자열)
- date(YYYY-MM-DD)
- topic(분야 키워드)
- sources(문자열 배열. 항목은 "URL (YYYY-MM-DD 접근)" 형식, 한 줄로 쓴다. 예: sources: ["https://www.w3.org/TR/rdf11-primer/ (2026-11-04 접근)"])
- status("draft" 또는 "published")
