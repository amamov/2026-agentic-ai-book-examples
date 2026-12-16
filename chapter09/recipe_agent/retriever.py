from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

import chromadb
from openai import OpenAI

DB_DIR = Path(__file__).parent.parent / "chroma_db"
COLLECTION = "recipes"
EMBED_MODEL = "text-embedding-3-small"


def search_recipes(query: str, top_k: int = 3, category: str = "") -> list[dict]:
    """레시피 데이터베이스에서 사용자 질문에 가장 가까운 레시피를 검색한다.

    Args:
        query: 사용자가 찾고자 하는 요리에 관한 한국어 질문.
        top_k: 반환할 최대 레시피 수(기본 3).
        category: '한식', '일식', '양식' 중 하나로 필터. 빈 문자열이면 전체 검색.

    Returns:
        검색된 레시피 dict 의 리스트. 각 dict 는 id·text·category·distance 를 포함.
    """
    client = OpenAI()
    q_vec = client.embeddings.create(model=EMBED_MODEL, input=[query]).data[0].embedding

    db = chromadb.PersistentClient(path=str(DB_DIR))
    col = db.get_collection(name=COLLECTION)

    where = {"category": category} if category in {"한식", "일식", "양식"} else None
    res = col.query(query_embeddings=[q_vec], n_results=top_k, where=where)

    hits = []
    for i, doc in enumerate(res["documents"][0]):
        hits.append({
            "id": res["ids"][0][i],
            "text": doc,
            "distance": res["distances"][0][i],
            "category": res["metadatas"][0][i].get("category"),
        })
    return hits
