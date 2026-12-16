from typing import Annotated

from typing_extensions import TypedDict
from langgraph.graph.message import add_messages


class State(TypedDict):
    messages: Annotated[list, add_messages]


# chatbot.py에 이어서 작성
from dotenv import load_dotenv
from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI

load_dotenv()

SYSTEM_PROMPT = SystemMessage(content=(
    "너는 파이썬 튜터다. 파이썬 문법과 개념을 친절하지만 정확하게 설명한다. "
    "모르는 것은 추측하지 말고 '모른다'고 말한다. "
    "가능하면 짧은 코드 예시를 함께 보여 준다."
))

llm = ChatOpenAI(model="gpt-6-luna", temperature=0.3, reasoning_effort="none")


def chatbot_node(state: State) -> dict:
    """사용자 메시지를 받아 LLM 응답을 덧붙인다."""
    messages = [SYSTEM_PROMPT] + state["messages"]
    response = llm.invoke(messages)
    return {"messages": [response]}


# chatbot.py에 이어서 작성
from langgraph.graph import StateGraph, START, END

workflow = StateGraph(State)
workflow.add_node("chatbot", chatbot_node)
workflow.add_edge(START, "chatbot")
workflow.add_edge("chatbot", END)

graph = workflow.compile()


# chatbot.py에 이어서 작성
if __name__ == "__main__":
    result = graph.invoke({
        "messages": [
            {"role": "user", "content": "데코레이터가 무엇인지 짧게 알려 줘."}
        ]
    })
    print(result["messages"][-1].content)
