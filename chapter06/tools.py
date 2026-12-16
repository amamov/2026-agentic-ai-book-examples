from __future__ import annotations

import re
from typing import List

import requests
from crewai.tools import tool

WIKI_API = "https://en.wikipedia.org/w/api.php"
# 위키피디아 API는 연락처가 담긴 User-Agent를 요구한다(없으면 403).
# 괄호 안은 자신의 저장소 주소나 이메일로 바꾼다. 한글 등 ASCII가 아닌 문자를 넣으면
# requests가 헤더를 인코딩하지 못해 검색 결과가 비어 나오므로 영문으로 적는다.
WIKI_HEADERS = {
    "User-Agent": "agentic-ai-book-chapter06/1.0 (https://github.com/your-id/agentic-ai-book; you@example.com)"
}


@tool("wikipedia_search")
def wikipedia_search(query: str, limit: int = 3) -> dict:
    """주어진 키워드로 영문 위키피디아를 검색해 상위 N개 글의 요약을 가져온다.

    Args:
        query: 검색어 (영문 권장).
        limit: 가져올 글 개수 (기본 3).

    Returns:
        {"query": query, "results": [{"title", "extract", "url"}, ...]}
        실패 시 results=[].
    """
    try:
        r = requests.get(WIKI_API, headers=WIKI_HEADERS, params={
            "action": "query", "format": "json",
            "list": "search", "srsearch": query, "srlimit": limit,
        }, timeout=10)
        r.raise_for_status()
        titles = [hit["title"] for hit in r.json().get("query", {}).get("search", [])]
    except Exception:
        return {"query": query, "results": []}

    results = []
    for title in titles:
        try:
            r2 = requests.get(WIKI_API, headers=WIKI_HEADERS, params={
                "action": "query", "format": "json",
                "prop": "extracts|info", "inprop": "url",
                "exintro": True, "explaintext": True,
                "titles": title,
            }, timeout=10)
            r2.raise_for_status()
            pages = r2.json().get("query", {}).get("pages", {})
            for _, page in pages.items():
                results.append({
                    "title": page.get("title", title),
                    "extract": (page.get("extract", "") or "")[:1500],
                    "url": page.get("fullurl", ""),
                })
        except Exception:
            continue
    return {"query": query, "results": results}


@tool("calculate_seo_score")
def calculate_seo_score(content: str, keyword: str) -> dict:
    """블로그 본문의 정량 SEO 지표를 계산한다.

    네 항목 (각 25점, 총 100점):
      - length: 글자수 (1500자 이상 만점)
      - keyword: 키워드 밀도 1.5~2.5% 만점
      - structure: 제목 구조 (H1 1개 + H2 3개 이상 만점)
      - readability: 문단 평균 길이 80~250자 만점

    Args:
        content: 평가 대상 마크다운 본문.
        keyword: 핵심 키워드.

    Returns:
        측정값과 항목별 점수, 총점, 한 줄 코멘트를 담은 dict.
    """
    text = content or ""
    keyword = (keyword or "").strip()

    char_count = len(text)
    kw_count = text.lower().count(keyword.lower()) if keyword else 0
    word_total = max(len(re.findall(r"\S+", text)), 1)
    keyword_density = round(kw_count / word_total * 100, 2)

    h1_count = len(re.findall(r"(?m)^#\s+", text))
    h2_count = len(re.findall(r"(?m)^##\s+", text))

    paragraphs = [
        p.strip() for p in re.split(r"\n\s*\n", text)
        if p.strip() and not p.strip().startswith("#")
    ]
    if paragraphs:
        avg_paragraph_len = round(sum(len(p) for p in paragraphs) / len(paragraphs), 1)
    else:
        avg_paragraph_len = 0.0

    score_length = 25 if char_count >= 1500 else max(0, round(char_count / 1500 * 25))

    if 1.5 <= keyword_density <= 2.5:
        score_keyword = 25
    elif keyword_density == 0:
        score_keyword = 0
    elif keyword_density < 1.5:
        score_keyword = max(0, round(keyword_density / 1.5 * 25))
    else:
        score_keyword = max(0, round(25 - (keyword_density - 2.5) * 5))

    score_structure = 25 if (h1_count >= 1 and h2_count >= 3) else max(0, h1_count * 5 + h2_count * 5)
    score_structure = min(score_structure, 25)

    if 80 <= avg_paragraph_len <= 250:
        score_readability = 25
    elif avg_paragraph_len == 0:
        score_readability = 0
    elif avg_paragraph_len < 80:
        score_readability = max(0, round(avg_paragraph_len / 80 * 25))
    else:
        score_readability = max(0, round(25 - (avg_paragraph_len - 250) / 100 * 5))
    score_readability = max(0, min(score_readability, 25))

    total_score = score_length + score_keyword + score_structure + score_readability

    return {
        "char_count": char_count,
        "keyword_count": kw_count,
        "keyword_density": keyword_density,
        "h1_count": h1_count,
        "h2_count": h2_count,
        "avg_paragraph_len": avg_paragraph_len,
        "score_length": score_length,
        "score_keyword": score_keyword,
        "score_structure": score_structure,
        "score_readability": score_readability,
        "total_score": int(total_score),
        "summary": (
            f"길이 {score_length}/25, 키워드 {score_keyword}/25, "
            f"구조 {score_structure}/25, 가독성 {score_readability}/25"
        ),
    }
