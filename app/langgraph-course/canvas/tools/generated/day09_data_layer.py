from typing import Annotated, TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
import operator
from langgraph.checkpoint.memory import MemorySaver
import re


# State：每个节点只写自己那一份，用 reducer 追加，不覆盖
class FeedbackState(TypedDict):
    messages: Annotated[list, add_messages]  # 对话记录，追加
    raw_feedback: list  # 原始反馈
    cleaned_feedback: Annotated[list, operator.add]  # 清洗后，追加
    masked_feedback: Annotated[list, operator.add]  # 脱敏后，追加
    tags: Annotated[list, operator.add]  # 标签，追加
    reviewed_tags: list  # 人工复核后的定稿，覆盖式，不配 reducer


# 辅助函数：把电话和邮箱替换成占位符
def mask_pii(text):
    text = re.sub(r"1\d{2}-\d{4}-\d{4}", "[电话]", text)
    text = re.sub(r"[\w.-]+@[\w.-]+\.[a-zA-Z]{2,}", "[邮箱]", text)
    return text


# 辅助函数：按关键词给一条反馈打标签（课程示例里是模型打标，这里用规则代替模型，只验证图的形状与数据流）
def tag_one(text):
    tags = []
    if "定向" in text:
        tags.append("定向设置")
    if "步骤太多" in text or "复杂" in text:
        tags.append("操作复杂")
    if "找不到" in text or "希望" in text:
        tags.append("负面")
    return tags or ["其他"]


# 节点：清洗
def clean_node(state):
    cleaned = [f for f in state["raw_feedback"] if f.strip()]
    return {"cleaned_feedback": cleaned}


# 节点：脱敏
def mask_node(state):
    masked = [mask_pii(f) for f in state["cleaned_feedback"]]
    return {"masked_feedback": masked}


# 节点：打标
def tag_node(state):
    tags = []
    for f in state["masked_feedback"]:
        tags.extend(tag_one(f))
    return {"tags": tags}


graph = StateGraph(FeedbackState)
graph.add_node("clean", clean_node)
graph.add_node("mask", mask_node)
graph.add_node("tag", tag_node)

graph.add_edge(START, "clean")
graph.add_edge("clean", "mask")
graph.add_edge("mask", "tag")
graph.add_edge("tag", END)

app = graph.compile(checkpointer=MemorySaver())


def main():
    raw = ["", "我是小李，电话 138-1234-5678，邮箱 lili@example.com，创建广告步骤太多", "定向设置找不到"]
    config = {"configurable": {"thread_id": "data-2026"}}
    result = app.invoke({"raw_feedback": raw}, config=config)
    print("CLEANED=" + str(len(result["cleaned_feedback"])))
    masked_text = " ".join(result["masked_feedback"])
    print("PHONE_GONE=" + str("138-1234-5678" not in masked_text))
    print("EMAIL_GONE=" + str("lili@example.com" not in masked_text))
    print("TAGS=" + str(len(result["tags"])))
    print("MASKED_SAMPLE=" + result["masked_feedback"][0][:40])
    print("DAY09_OK")


if __name__ == "__main__":
    main()
