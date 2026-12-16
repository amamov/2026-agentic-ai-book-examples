from unittest.mock import patch

from tools import fetch_korean_news


def _fake_feed(n: int):
    """feedparser.parse 가 반환하는 객체를 흉내 내는 간단한 스텁."""
    class _Stub:
        entries = [
            {
                "title": f"Fake News {i}",
                "link": f"https://example.com/{i}",
                "summary": f"summary {i}",
                "published": "2026-09-09",
            }
            for i in range(n)
        ]
    return _Stub()


@patch("tools.feedparser.parse")
def test_fetch_korean_news_returns_requested_limit(mock_parse):
    mock_parse.return_value = _fake_feed(20)
    result = fetch_korean_news.run(limit=5)
    assert len(result) == 5
    assert all("title" in item for item in result)
    assert all("link" in item for item in result)


@patch("tools.feedparser.parse")
def test_fetch_korean_news_deduplicates_by_link(mock_parse):
    # 여러 피드에 같은 link가 반복 등장하는 상황
    mock_parse.return_value = _fake_feed(5)
    result = fetch_korean_news.run(limit=100)
    links = [item["link"] for item in result]
    assert len(links) == len(set(links))
