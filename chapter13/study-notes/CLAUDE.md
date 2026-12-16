# CLAUDE.md

## 프로젝트
학습 노트 보조 시스템. 새 개념을 학습하면서 일관된 형식의 노트를 만든다.

## 우선순위
정확성 > 출처 명확성 > 형식 일관성

## 작업 규칙
1. 노트 작성 시 반드시 `docs/note-style.md` 참조
2. 모든 단정문에는 출처 각주를 단다(sources·각주 형식은 Hook이, 문장별 출처는 quality-reviewer가 검사한다).
3. draft는 `notes/draft/`, 검증 완료 후 `notes/published/`로 이동
4. 30일 이상 묵은 draft는 자동 회수 대상 (`stale-cleaner` 활용)
5. 작업 후 `progress.md` 갱신

## 산출물
- 노트 파일명: `YYYY-MM-DD_{주제}.md`
- frontmatter 필수 필드: `title`, `date`, `topic`, `sources`, `status`

## 상태 파일
- 작업 시작 전 `progress.md` 읽기
- 작업 후 갱신
