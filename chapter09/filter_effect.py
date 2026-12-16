from recipe_agent.retriever import search_recipes

print("필터 없음:")
for h in search_recipes("국물 요리", top_k=3):
    name = h["text"].split("\n", 2)[1]
    print(f"  [{h['category']}] {h['id']} {name}")

print("\n필터 = 일식:")
for h in search_recipes("국물 요리", top_k=3, category="일식"):
    name = h["text"].split("\n", 2)[1]
    print(f"  [{h['category']}] {h['id']} {name}")
