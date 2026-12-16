from __future__ import annotations

import re
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from pypdf import PdfReader
import chromadb
from openai import OpenAI

PDF_PATH = Path("data/cookbook_recipes_sangseok.pdf")
DB_DIR = Path("chroma_db")
COLLECTION = "recipes"
EMBED_MODEL = "text-embedding-3-small"


def extract_text(pdf: Path) -> str:
    reader = PdfReader(str(pdf))
    return "\n".join((p.extract_text() or "") for p in reader.pages)


def chunk_by_recipe(text: str) -> list[dict]:
    """RECIPE NN 헤딩으로 분할. 50 개 청크."""
    parts = re.split(r"(RECIPE\s+\d+)", text)
    chunks = []
    for i in range(1, len(parts), 2):
        heading = parts[i].strip()
        body = parts[i + 1].strip() if i + 1 < len(parts) else ""
        full = f"{heading}\n{body}"
        num = int(re.search(r"\d+", heading).group())
        category = "한식" if num <= 17 else ("일식" if num <= 33 else "양식")
        chunks.append({"id": heading.replace(" ", "_"), "text": full, "category": category})
    return chunks


def embed_batch(client: OpenAI, texts: list[str]) -> list[list[float]]:
    resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in resp.data]


def build_index() -> None:
    print("[1/4] PDF 추출")
    text = extract_text(PDF_PATH)
    print(f"      전체 {len(text):,} 자")

    print("[2/4] 청킹")
    chunks = chunk_by_recipe(text)
    cat_dist = {c: sum(1 for x in chunks if x["category"] == c) for c in ["한식", "일식", "양식"]}
    print(f"      {len(chunks)} 개 청크 (카테고리: {cat_dist})")

    print("[3/4] 임베딩 호출 (OpenAI text-embedding-3-small)")
    client = OpenAI()
    vectors = embed_batch(client, [c["text"] for c in chunks])
    print(f"      {len(vectors)} 개 벡터 (차원: {len(vectors[0])})")

    print("[4/4] ChromaDB 영속 저장")
    db = chromadb.PersistentClient(path=str(DB_DIR))
    try:
        db.delete_collection(COLLECTION)
    except Exception:
        pass
    col = db.create_collection(name=COLLECTION, metadata={"hnsw:space": "cosine"})
    col.add(
        ids=[c["id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        embeddings=vectors,
        metadatas=[{"category": c["category"]} for c in chunks],
    )
    print(f"      ChromaDB → {DB_DIR}/  ({col.count()} 개)")


if __name__ == "__main__":
    build_index()
