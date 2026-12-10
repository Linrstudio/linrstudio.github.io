# LangGraph 画布原型

拖拽搭建 LangGraph 工作流，一键生成可直接运行的 Python 代码。Python 优先，只做“直接生成 LangGraph 代码”，不做 Dify / n8n 类通用编排。

- **打开即用**：`index.html` 是单文件静态页，直接用浏览器打开（线上地址：`/app/langgraph-course/canvas/`）。
- **画布**：5 种节点（LLM / 工具 / 代码 / 条件路由 / 人工审批），端口拖线连边，State（TypedDict + reducer）可视化编辑，带属性检查器、结构校验、自动布局与缩放。
- **生成**：实时生成 Python 源码，可复制或下载 `graph.py`，附图 IR（JSON）视图。内置 3 个课程例子：线性问答、条件路由客服分流、interrupt 人工审批。

## 验证（2026-11-19，Python 3.12.3 + langgraph 1.2.23）

- 画布内置 3 例：3/3 跑通（构建时把页面生成器原样产出的代码逐个真实执行，全部 exit 0）。
- 课程 Day 8–10 共 4 例：4/4 跑通——Day 8 项目全景图（五节点线性链）、Day 9 数据层清洗→脱敏→打标、Day 9 interrupt 人工复核（`Command(resume=…)` 续跑入库）、Day 10 条件边三路分流。
- 试跑中发现并修复了生成代码头部 docstring 的一处真实语法错误，修复后复验通过。
- 详细记录见 `tools/verification-log.md`。

## tools/ 里有什么

- `codegen.py`：图定义（JSON IR）→ Python 代码的生成逻辑参考实现。
- `ir/`：Day 8–10 四张课程图的定义。
- `generated/`：生成出来的四个 `.py` 文件，可直接运行（需装 `langgraph`）。
- `run_tests.py`：重新生成并运行全部四例，检查关键输出。用法：建一个 venv，`pip install langgraph`，再 `python run_tests.py`。

## 诚实边界（v0）

- 没有 Send 扇出与子图节点类型：Day 10 的 Send 四路并行例子暂无法在画布上画出（只验证了条件边那例）。
- Postgres 持久恢复、TS 生成、生产负载均未验证。
- 许可证待定：MIT / Apache-2.0 / AGPL 三选一，定后补 LICENSE 文件。
