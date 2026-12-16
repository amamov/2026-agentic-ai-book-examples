#!/bin/bash
# Write 도구가 notes/ 안의 .md 파일을 작성할 때
# 출처 형식(frontmatter sources, 본문 각주)을 결정적으로 검사한다.
# 문장마다 출처가 맞는지는 검사하지 않는다(quality-reviewer가 검토한다).
export PYTHONUTF8=1   # 윈도우에서도 한글을 UTF-8로 주고받는다
INPUT=$(cat)
FILE=$(echo "$INPUT" | python3 -c "import sys, json; d=json.load(sys.stdin); print(d.get('tool_input', {}).get('file_path', '').replace(chr(92), '/'))")
CONTENT=$(echo "$INPUT" | python3 -c "import sys, json; d=json.load(sys.stdin); print(d.get('tool_input', {}).get('content', ''))")

# notes 디렉터리 내 .md 파일만 검사(윈도우 경로의 \ 는 위에서 / 로 바꿨다)
# 책의 *notes/*.md 는 프로젝트 폴더 이름 study-notes/ 에도 걸려 progress.md 등까지 검사하므로 */notes/ 로 좁혔다.
case "$FILE" in
  */notes/*.md) ;;
  *) exit 0 ;;
esac

# frontmatter(첫 번째 --- 와 두 번째 --- 사이)와 본문을 나눈다.
FRONT=$(echo "$CONTENT" | awk 'NR==1 && /^---$/ {f=1; next} f && /^---$/ {exit} f {print}')
BODY=$(echo "$CONTENT" | awk 'c>=2 {print; next} /^---$/ {c++}')

# sources는 비어 있지 않은 인라인 배열이고, 항목마다 "URL (YYYY-MM-DD 접근)" 형식이어야 한다.
ITEMS=$(echo "$FRONT" | grep -E '^sources:' | grep -oE '"[^"]*"')
if [ -z "$ITEMS" ] || echo "$ITEMS" | grep -vqE '^"https?://[^" ]+ \([0-9]{4}-[0-9]{2}-[0-9]{2} 접근\)"$'; then
  printf '{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "frontmatter의 sources가 비었거나 형식이 다릅니다. 예: sources: [\\"https://www.w3.org/TR/rdf11-primer/ (2026-11-04 접근)\\"]"}}\n'
  exit 0
fi

# 본문에 [^N] 각주 참조가 하나 이상 있고, 참조마다 [^N]: 정의가 있어야 한다.
REFS=$(echo "$BODY" | grep -vE '^\[\^[0-9]+\]:' | grep -oE '\[\^[0-9]+\]' | sort -u)
if [ -z "$REFS" ]; then
  printf '{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "본문에 출처 각주 [^N]가 없습니다."}}\n'
  exit 0
fi
MISSING=$(echo "$REFS" | while read -r r; do echo "$BODY" | grep -qF "$r:" || echo "$r"; done)
if [ -n "$MISSING" ]; then
  printf '{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "각주 정의([^N]: 출처)가 없는 참조가 있습니다."}}\n'
  exit 0
fi

# 13.5.6절에서 추가: topic 필드가 빈 문자열이면 차단한다.
if echo "$CONTENT" | grep -qE '^topic:\s*""\s*$'; then
  printf '{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "topic 필드가 빈 문자열입니다."}}\n'
  exit 0
fi

exit 0
