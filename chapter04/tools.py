from __future__ import annotations

import calendar

import feedparser
from crewai.tools import tool

# 국내 IT와 AI 주요 매체 RSS 피드(집필 시점 기준, 변동 가능)
KOREAN_FEEDS = [
    "https://rss.etnews.com/04046.xml",
    "https://www.aitimes.com/rss/allArticle.xml",
    "https://www.newstheai.com/rss/allArticle.xml",
]


@tool("fetch_korean_news")
def fetch_korean_news(limit: int = 10) -> list[dict]:
    """국내 IT와 AI 매체들의 RSS 피드에서 최근 기사 메타데이터를 가져온다.

    사용자가 한국 뉴스, 국내 AI 동향, 한국어 기사에 대해 물을 때 사용한다.
    기사 본문은 포함하지 않는다. 본문이 필요하면 extract_article_body를 별도로 호출하라.

    Args:
        limit: 반환할 기사 개수(기본값 10).

    Returns:
        각 기사의 딕셔너리 목록.
        키: title, link, summary, published.
    """
    items: list[dict] = []

    for feed_url in KOREAN_FEEDS:
        parsed = feedparser.parse(feed_url)
        for entry in parsed.entries:
            published_parsed = entry.get("published_parsed")
            published_timestamp = (
                calendar.timegm(published_parsed)
                if published_parsed
                else 0
            )
            items.append({
                "title": entry.get("title", "").strip(),
                "link": entry.get("link", ""),
                "summary": entry.get("summary", ""),
                "published": entry.get("published", ""),
                "_timestamp": published_timestamp,
            })

    # 발행 시각순 정렬 후 중복 링크 제거
    items.sort(
        key=lambda item: item["_timestamp"],
        reverse=True,
    )

    seen: set[str] = set()
    unique: list[dict] = []
    for item in items:
        item.pop("_timestamp", None)
        if item["link"] and item["link"] not in seen:
            seen.add(item["link"])
            unique.append(item)
    return unique[:limit]


# tools.py에 이어서 작성
GLOBAL_FEEDS = [
    "https://techcrunch.com/category/artificial-intelligence/feed/",
    "https://www.technologyreview.com/feed/",
    "https://arstechnica.com/ai/feed/",
]


@tool("fetch_global_news")
def fetch_global_news(limit: int = 10) -> list[dict]:
    """영어권 IT와 AI 매체들의 RSS 피드에서 최근 기사 메타데이터를 가져온다.

    사용자가 글로벌 뉴스, 해외 AI 동향, 영어 기사에 대해 물을 때 사용한다.
    기사 본문은 포함하지 않는다.

    Args:
        limit: 반환할 기사 개수(기본값 10).

    Returns:
        각 기사의 딕셔너리 목록.
        키: title, link, summary, published.
    """
    items: list[dict] = []
    for feed_url in GLOBAL_FEEDS:
        parsed = feedparser.parse(feed_url)
        for entry in parsed.entries:
            published_parsed = entry.get("published_parsed")
            published_timestamp = (
                calendar.timegm(published_parsed)
                if published_parsed
                else 0
            )
            items.append({
                "title": entry.get("title", "").strip(),
                "link": entry.get("link", ""),
                "summary": entry.get("summary", ""),
                "published": entry.get("published", ""),
                "_timestamp": published_timestamp,
            })

    # 발행 시각순 정렬 후 중복 링크 제거
    items.sort(
        key=lambda item: item["_timestamp"],
        reverse=True,
    )

    seen: set[str] = set()
    unique: list[dict] = []
    for item in items:
        item.pop("_timestamp", None)
        if item["link"] and item["link"] not in seen:
            seen.add(item["link"])
            unique.append(item)
    return unique[:limit]


# tools.py에 이어서 작성
import requests
from bs4 import BeautifulSoup


@tool("extract_article_body")
def extract_article_body(url: str, max_chars: int = 4000) -> str:
    """기사 URL에서 본문 텍스트를 추출해 문자열로 반환한다.

    RSS 메타데이터의 summary가 너무 짧아 실제 요약 품질이 낮을 때 사용한다.
    HTML의 <article>, <main>, <p> 태그를 우선으로 본문을 추출하며,
    접근 실패나 본문 미검출 시 빈 문자열을 반환한다.

    Args:
        url: 기사 원문 URL.
        max_chars: 반환할 최대 문자 수(기본값 4000).

    Returns:
        본문 텍스트. 실패 시 빈 문자열.
    """
    try:
        response = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0 (agentic-ai-book)"},
            timeout=10,
        )
        response.raise_for_status()
    except requests.RequestException:
        return ""

    soup = BeautifulSoup(response.text, "lxml")
    # 우선순위: <article> > <main> > 전체 <p>
    container = soup.find("article") or soup.find("main") or soup
    paragraphs = [p.get_text(" ", strip=True) for p in container.find_all("p")]
    body = "\n".join(p for p in paragraphs if len(p) > 20)  # 짧은 쪼가리 제거
    return body[:max_chars]
