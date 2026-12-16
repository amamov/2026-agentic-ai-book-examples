from pathlib import Path

from pypdf import PdfReader

PDF_PATH = Path("data/cookbook_recipes_sangseok.pdf")

reader = PdfReader(str(PDF_PATH))
print(f"총 페이지: {len(reader.pages)}")

full_text = "\n".join((p.extract_text() or "") for p in reader.pages)
print(f"전체 글자 수: {len(full_text):,}")

# 5번째 페이지(첫 레시피) 미리보기
print("\n--- 5번째 페이지(첫 레시피) ---")
print(reader.pages[4].extract_text()[:300])
