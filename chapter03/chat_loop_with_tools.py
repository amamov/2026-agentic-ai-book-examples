from chatbot_with_tools import graph

print("도구를 장착한 파이썬 튜터에 연결됐다. 종료하려면 'quit' 또는 'exit'를 입력하라.\n")

history: list = []

while True:
    user_input = input("나 : ").strip()
    if not user_input:
        continue
    if user_input.lower() in {"quit", "exit", "q"}:
        print("대화를 종료한다.")
        break

    history.append({"role": "user", "content": user_input})
    result = graph.invoke({"messages": history}, config={"recursion_limit": 10},)
    history = result["messages"]
    print(f"튜터: {history[-1].content}\n")
