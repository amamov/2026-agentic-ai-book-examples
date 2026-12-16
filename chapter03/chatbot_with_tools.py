from typing import Annotated

from dotenv import load_dotenv
from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from typing_extensions import TypedDict

from tools_basic import get_current_time, search_naver_blog

load_dotenv()

SYSTEM_PROMPT = SystemMessage(content=(
    "너는 파이썬 튜터다. 파이썬 문법과 개념을 친절하지만 정확하게 설명한다. "
    "현재 시각이 필요하거나 최신 정보·한국 자료가 필요하면 제공된 도구를 사용한다. "
    "모르는 것은 추측하지 말고 '모른다'고 말한다."
))

tools = [get_current_time, search_naver_blog]
llm = ChatOpenAI(model="gpt-6-luna", temperature=0.3, reasoning_effort="none").bind_tools(tools)


class State(TypedDict):
    messages: Annotated[list, add_messages]


def chatbot_node(state: State) -> dict:
    messages = [SYSTEM_PROMPT] + state["messages"]
    return {"messages": [llm.invoke(messages)]}


# chatbot_with_tools.py에 이어서 작성
tool_node = ToolNode(tools)

workflow = StateGraph(State)
workflow.add_node("chatbot", chatbot_node)
workflow.add_node("tools", tool_node)

workflow.add_edge(START, "chatbot")
workflow.add_conditional_edges("chatbot", tools_condition)
workflow.add_edge("tools", "chatbot")

graph = workflow.compile()
