from typing import Annotated, TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver


# State：流水线的共享记忆，字段按“谁写、干嘛用”设计
class FeedbackState(TypedDict):
    raw_feedback: list  # 原始调研数据，只读不改
    cleaned_feedback: list  # 清洗、脱敏、打标后的数据
    analysis: dict  # 定量、定性、交叉分析与用户画像
    messages: Annotated[list, add_messages]  # 对话追问，追加式
    requirements: list  # 洞察出的需求，强制绑定原文引用
    tapd_status: str  # 需求进 TAPD 后的跟踪状态


# 节点：清洗、脱敏、打标
def clean_tag_node(state):
    print(">> clean_tag")
    return {}


# 节点：分析
def analyze_node(state):
    print(">> analyze")
    return {}


# 节点：对话追问
def chat_node(state):
    print(">> chat")
    return {}


# 节点：需求归纳
def requirements_node(state):
    print(">> requirements")
    return {}


# 节点：写 TAPD
def tapd_node(state):
    print(">> tapd")
    return {}


graph = StateGraph(FeedbackState)
graph.add_node("clean_tag", clean_tag_node)
graph.add_node("analyze", analyze_node)
graph.add_node("chat", chat_node)
graph.add_node("requirements", requirements_node)
graph.add_node("tapd", tapd_node)

graph.add_edge(START, "clean_tag")
graph.add_edge("clean_tag", "analyze")
graph.add_edge("analyze", "chat")
graph.add_edge("chat", "requirements")
graph.add_edge("requirements", "tapd")
graph.add_edge("tapd", END)

app = graph.compile(checkpointer=MemorySaver())


def main():
    config = {"configurable": {"thread_id": "feedback-2026"}}
    result = app.invoke({"raw_feedback": ["反馈A：创建广告步骤太多", "反馈B：找不到定向设置"]}, config=config)
    print("RAW_KEPT=" + str(len(result["raw_feedback"])))
    print("DAY08_OK")


if __name__ == "__main__":
    main()
