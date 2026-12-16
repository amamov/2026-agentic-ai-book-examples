#!/bin/bash
# Write 도구가 src/content/posts/ 안의 .md 파일을 작성할 때
# frontmatter의 필수 필드를 검증한다.

INPUT=$(cat)

FILE=$(echo "$INPUT" | python3 -c "import sys, json; d=json.load(sys.stdin); print(d.get('tool_input', {}).get('file_path', ''))")

CONTENT=$(echo "$INPUT" | python3 -c "import sys, json; d=json.load(sys.stdin); print(d.get('tool_input', {}).get('content', ''))")

# posts 디렉터리 내 .md 파일만 검사
case "$FILE" in
    *src/content/posts/*.md) ;;
    *) exit 0 ;;
esac

# frontmatter의 필수 키
for key in title description date tags; do
    if ! echo "$CONTENT" | grep -qE "^${key}:"; then
        printf '{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "frontmatter의 %s 필드가 빠졌습니다."}}\n' "$key"
        exit 0
    fi
done

exit 0
