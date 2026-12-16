from datetime import datetime
from zoneinfo import ZoneInfo

from langchain_core.tools import tool


@tool
def get_current_time() -> str:
    """한국 표준시 기준 현재 날짜와 시각을 문자열로 반환한다.

    사용자가 현재 시각·오늘 날짜·지금 몇 시인지 등을 물을 때 사용한다.

    Returns:
        'YYYY-MM-DD HH:MM:SS KST' 형식의 문자열.
    """
    now = datetime.now(ZoneInfo("Asia/Seoul"))
    return now.strftime("%Y-%m-%d %H:%M:%S") + " KST"


# tools_basic.py에 이어서 작성
import os

import requests


@tool
def search_naver_blog(query: str, display: int = 5) -> list[dict]:
    """네이버 API 허브에서 검색어와 관련된 블로그 검색 결과를 반환한다.

    네이버 블로그에서 관련 게시물을 찾거나 국내 블로그 자료가 필요할 때 사용한다.

    Args:
        query: 검색어.
        display: 반환할 결과 개수(1~100, 기본값 5).

    Returns:
        검색 결과의 리스트. 각 항목은 다음 키를 갖는다.
          - title: 블로그 게시물 제목(HTML 태그 포함 가능)
          - link: 블로그 게시물 URL
          - description: 게시물 내용의 요약
    """
    url = "https://naverapihub.apigw.ntruss.com/search/v1/blog"
    headers = {
        "X-NCP-APIGW-API-KEY-ID": os.environ[
            "NAVER_API_HUB_CLIENT_ID"
        ],
        "X-NCP-APIGW-API-KEY": os.environ[
            "NAVER_API_HUB_CLIENT_SECRET"
        ],
    }
    response = requests.get(
        url,
        params={
            "query": query,
            "display": display,
            "sort": "sim",
            "format": "json",
        },
        headers=headers,
        timeout=10,
    )
    response.raise_for_status()
    items = response.json().get("items", [])
    return [
        {
            "title": item["title"],
            "link": item["link"],
            "description": item["description"],
        }
        for item in items
    ]
