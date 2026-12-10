from typing import Annotated, TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
import operator
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt, Command


# State：入库只用 reviewed_tags，不写原始文本
class FeedbackState(TypedDict):
    messages: Annotated[list, add_messages]  # 对话记录，追加
    masked_feedback: list  # 脱敏后的反馈
    tags: Annotated[list, operator.add]  # 模型打的标签
    reviewed_tags: list  # 人工复核后的定稿


# 辅助函数：按关键词给一条反馈打标签（规则代替模型，只验证图的形状与中断流程）
def tag_one(text):
    tags = []
    if "定向" in text:
        tags.append("定向设置")
    if "步骤太多" in text or "复杂" in text:
        tags.append("操作复杂")
    if "找不到" in text or "希望" in text:
        tags.append("负面")
    return tags or ["其他"]


# 节点：打标
def tag_node(state):
    tags = []
    for f in state["masked_feedback"]:
        tags.extend(tag_one(f))
    return {"tags": tags}


# 节点：人工复核
def review_node(state):
    reviewed_tags = interrupt({"tags": state["tags"], "note": "请复核标签，打错的改掉"})
    return {"reviewed_tags": reviewed_tags}


# 节点：入库
def store_node(state):
    return {"messages": ["已入库：脱敏后的反馈 + 复核后的标签"]}


graph = StateGraph(FeedbackState)
graph.add_node("tag", tag_node)
graph.add_node("review", review_node)
graph.add_node("store", store_node)

graph.add_edge(START, "tag")
graph.add_edge("tag", "review")
graph.add_edge("review", "store")
graph.add_edge("store", END)

app = graph.compile(checkpointer=MemorySaver())


def main():
    config = {"configurable": {"thread_id": "review-2026"}}
    result = app.invoke({"masked_feedback": ["定向设置找不到", "创建广告步骤太多"]}, config=config)
    print("INTERRUPTED=" + str("__interrupt__" in result))
    fixed = ["定向设置", "操作复杂", "负面"]
    result2 = app.invoke(Command(resume=fixed), config=config)
    print("REVIEWED=" + str(result2["reviewed_tags"]))
    print("STORED=" + str(any("已入库" in (m.content if hasattr(m, "content") else str(m)) for m in result2["messages"])))
    print("DAY09_REVIEW_OK")


if __name__ == "__main__":
    main()
