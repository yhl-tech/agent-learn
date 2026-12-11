# 页面需求分析的上下文模板

配套代码：[Day 29 Context Engineering Demo](../../demos/day29_context_engineering_demo.py)。在 `python-agent-learning/` 下运行：

```bash
.venv/bin/python -m demos.day29_context_engineering_demo --compare --recent-trace
```

| 层 | 填什么 | 页面需求中的例子 |
| --- | --- | --- |
| `system` | 稳定职责和约束 | 你负责做页面需求分析。未知的事实写进 `questions`。 |
| `task` | 这一轮的任务数据 | 订单列表支持按订单号搜索和分页，没说明默认页大小。 |
| `schema` | 程序期望的输出结构 | `page_type`、`components`、`states`、`test_points`、`questions`；由 Pydantic 模型导出。 |
| `examples` | 已人工核对的输入和输出，按需放 0–2 条 | 员工详情示例里，缺少权限说明，就在 `questions` 里追问。样例中的员工字段不应进入订单结果。 |
| `recent_trace` | 与本轮修正直接相关的一句失败摘要，允许为空 | 上一轮把未知页大小当成了事实；这轮保留待确认问题。 |

示例任务的一份合理输出：

```json
{
  "page_type": "list",
  "components": ["SearchBar", "DataTable", "Pagination"],
  "states": ["keyword", "page", "loading"],
  "test_points": ["修改搜索条件后回到第 1 页"],
  "questions": ["默认每页显示多少条？"]
}
```

`build_context()` 负责收集这五层。接真实模型时，`system` 单独作为系统消息；其他层放在当轮用户消息里，表示需要处理的数据。`PageAnalysis` 管字段是否符合约定，是否把“每页 20 条”误当事实仍要人工检查或用 Eval 验证。
