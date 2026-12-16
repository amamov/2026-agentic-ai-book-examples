import re


def chunk_by_recipe_heading(text: str) -> list[dict]:
    """RECIPE NN 헤딩으로 분할. 50 개 청크가 나온다."""
    parts = re.split(r"(RECIPE\s+\d+)", text)
    chunks = []
    # parts: ['preamble', 'RECIPE 01', '...body...', 'RECIPE 02', '...body...', ...]
    for i in range(1, len(parts), 2):
        heading = parts[i].strip()
        body = parts[i + 1].strip() if i + 1 < len(parts) else ""
        full = f"{heading}\n{body}"
        # 카테고리 추출 (PDF 의 목차 순서에 따른 휴리스틱)
        num = int(re.search(r"\d+", heading).group())
        if num <= 17:
            category = "한식"
        elif num <= 33:
            category = "일식"
        else:
            category = "양식"
        chunks.append({"id": heading.replace(" ", "_"), "text": full, "category": category})
    return chunks
