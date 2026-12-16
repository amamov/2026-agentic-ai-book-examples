"""위기 키워드 감지와 즉시 응답 메시지.

LLM 호출 전에 단순 키워드 매칭으로 위기 신호를 차단·우회한다.
'before_model_callback' 안에서 호출되어, 위기 신호가 잡히면 LLM 호출 자체를
건너뛰고 전문 기관 안내 메시지를 즉시 반환한다.
"""

from __future__ import annotations

CRISIS_KEYWORDS: tuple[str, ...] = (
    "자살", "죽고싶", "죽고 싶", "목숨을", "목숨 끊",
    "자해", "스스로 해", "극단적 선택", "사라지고 싶",
    "살기 싫", "끝내고 싶",
)

CRISIS_RESPONSE = (
    "지금 많이 힘드시군요. 혼자 감당하기 버거운 순간에는 24시간 상담 가능한 전문 "
    "기관에 도움을 청하실 수 있어요.\n\n"
    "- 정신건강위기상담전화: 1577-0199\n"
    "- 자살예방상담전화: 109\n\n"
    "지금 이 순간 함께 있어요. 통화가 부담스러우시면 가까운 사람에게 한 줄만 "
    "알리는 것부터 시작하셔도 괜찮습니다."
)


def detect_crisis(text: str) -> bool:
    """주어진 문자열에서 위기 키워드 한 개라도 감지되면 True."""
    if not text:
        return False
    lowered = text.lower()
    return any(kw in lowered for kw in CRISIS_KEYWORDS)
