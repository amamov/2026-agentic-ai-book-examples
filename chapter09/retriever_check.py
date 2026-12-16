from recipe_agent.retriever import search_recipes


def show(query: str, category: str = ""):
    print(f"\nQ: {query} (필터: {category or '없음'})")
    for h in search_recipes(query, top_k=3, category=category):
        head = h["text"].split("\n", 2)
        name = head[1] if len(head) > 1 else ""
        print(f"  [{h['category']}] {h['id']} {name}  (distance={h['distance']:.3f})")


show("매운 한식 찌개 추천해 줘")
show("간단한 일본식 면 요리", category="일식")
show("크리미한 파스타 종류", category="양식")
