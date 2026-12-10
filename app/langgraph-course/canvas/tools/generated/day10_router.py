from typing import Annotated, TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver


# State：问题类型决定走哪条路
class AnalysisState(TypedDict):
    question_type: str  # single / compare / why
    routed_to: str  # 实际走到的分支


# 节点：提问
def ask_node(state):
    return {}


# 路由函数：路由：问题决定路线
def route_cross_question(state):
    qtype = state["question_type"]
    if qtype == "compare":
        return "cross_compare"
    if qtype == "why":
        return "qual_deep_dive"
    return "single_dim"


# 节点：单维分析
def single_dim_node(state):
    return {"routed_to": "single_dim"}


# 节点：交叉对比
def cross_compare_node(state):
    return {"routed_to": "cross_compare"}


# 节点：定性深挖
def qual_deep_dive_node(state):
    return {"routed_to": "qual_deep_dive"}


graph = StateGraph(AnalysisState)
graph.add_node("ask", ask_node)
graph.add_node("single_dim", single_dim_node)
graph.add_node("cross_compare", cross_compare_node)
graph.add_node("qual_deep_dive", qual_deep_dive_node)

graph.add_edge(START, "ask")
graph.add_edge("single_dim", END)
graph.add_edge("cross_compare", END)
graph.add_edge("qual_deep_dive", END)
graph.add_conditional_edges("ask", route_cross_question, {"cross_compare": "cross_compare", "qual_deep_dive": "qual_deep_dive", "single_dim": "single_dim"})

app = graph.compile(checkpointer=MemorySaver())


def main():
    for qtype, want in [("single", "single_dim"), ("compare", "cross_compare"), ("why", "qual_deep_dive")]:
        config = {"configurable": {"thread_id": "route-" + qtype}}
        result = app.invoke({"question_type": qtype}, config=config)
        print("ROUTE " + qtype + "->" + result["routed_to"] + " EXPECT=" + want)
    print("DAY10_ROUTER_OK")


if __name__ == "__main__":
    main()
