from pathlib import Path

from pypdf import PdfReader

from chunk_by_heading import chunk_by_recipe_heading

text = "\n".join((p.extract_text() or "") for p in PdfReader("data/cookbook_recipes_sangseok.pdf").pages)
chunks = chunk_by_recipe_heading(text)

by_cat = {"한식": [], "일식": [], "양식": []}
for c in chunks:
    by_cat[c["category"]].append(c)

for cat, lst in by_cat.items():
    print(f"\n[{cat}] {len(lst)} 개")
    for c in lst[:5]:
        # 두 번째 줄이 레시피 이름
        name = c["text"].split("\n", 2)[1]
        print(f"  {c['id']} — {name}")
    if len(lst) > 5:
        print(f"  ...")
