# Agent 开发线每日课程与代码详解：Day 16–56

从 [Day 1–15 课程](agent_development_daily_course_and_code.md) 接着学。这里使用全程 Day 编号；例如 Day 16 是[每日学习目标](agent_development_daily_goals.md)里的第 3 周 Day 2。

**先准备面试理论：** [Agent 面试理论讲义（通俗版）· Day 16–56](../concepts/agent_theory_day16_56.md) 用简答、通俗解释和追问讲清机制；可独立阅读，与本页实操按周配合。

**再做实操：** 本页表格里的**课程主题**跳到当天的工程讲解，**Day 编号**打开 Demo 源码。命令从 `python-agent-learning/` 根目录运行，默认不需要模型 Key。环境配置见 [README](../../README.md#使用方式)，更多资料可从[主学习计划](agent_development_learning_plan.md)的每周「建议资料」选读。

| 周次 | 课程 | 代码入口 |
| --- | --- | --- |
| [第 3 周](#week-3) | Day 16–21：工具边界、注册、校验和 Trace | [Day 16 工具职责 Demo](../../demos/day16_tool_responsibilities_demo.py)、[工具 Agent](../../10_requirement_tool_agent.py) |
| [第 4 周](#week-4) | Day 22–28：State、停止条件、重试和兜底 | [五步 Loop](../../09_requirement_agent_loop.py)、[Day 22 Loop Demo](../../demos/day22_agent_loop_demo.py) |
| [第 5 周](#week-5) | Day 29–35：上下文分层与样例对照 | [上下文模板](../concepts/context_template.md)、[Day 29 Context Demo](../../demos/day29_context_engineering_demo.py) |
| [第 6 周](#week-6) | Day 36–42：JSONL、trace_id、耗时和失败归因 | [Day 36 Trace Demo](../../demos/day36_jsonl_trace_demo.py) |
| [第 7 周](#week-7) | Day 43–49：评测集、评分与回归 | [RAG Eval](../../07_eval_regression.py)、[Day 43 需求 Eval Demo](../../demos/day43_requirement_eval_demo.py)、[20 条样例](../../data/requirement_eval_cases.json) |
| [第 8 周](#week-8) | Day 50–56：README、演示、架构和项目表达 | [Day 50 项目入口](../../demos/day50_project_entry_demo.py)、[项目演示顺序](#project-demo) |

## Week 3

**Day 16–21 · 最小工具调用 Agent**

拿一句“做订单列表页，支持搜索、分页和导出”做贯穿案例。`extract_components` 回答“页面有哪些组件”，`infer_state` 回答“前端要记住什么”，`generate_test_points` 回答“怎么验证”。例如同一次“分页”需求应分别产生 `Pagination` 组件、`pagination` 状态和翻页测试点，三个工具的输出服务于不同下游。

阅读 [10_requirement_tool_agent.py](../../10_requirement_tool_agent.py) 中的 `TOOL_REGISTRY`（工具说明）、`TOOL_HANDLERS`（名字到函数的映射）、`run_tool_call`（执行外部提交的调用）和 `run_requirement_tool_agent`（按预定顺序跑三个 handler）。目前固定步骤直接调工具；调度函数单独演示按名字派发。复习模型版链路时，对照 [Day 15](agent_development_daily_course_and_code.md#day-15) 的 `bind_tools → tool_calls → invoke`。

| 天数 | 当日课程 | 运行命令 | 练习与验收 |
| --- | --- | --- | --- |
| [Day 16](../../demos/day16_tool_responsibilities_demo.py) | [工具只做一件事](#day-16) | `.venv/bin/python -m demos.day16_tool_responsibilities_demo` | 从同一个订单需求找出 `components`、`states` 和 `test_points`，为三个工具各写一句输入和输出。 |
| [Day 17](../../demos/day17_tool_registry_demo.py) | [注册和派发各管什么](#day-17) | `.venv/bin/python -m demos.day17_tool_registry_demo` | 把工具说明和 Python 函数放在同一条记录；切换 `requested_name`，确认同一张表能找到并调用另一个工具。 |
| [Day 18](../../demos/day18_tool_input_validation_demo.py) | [Pydantic 校验形状，工具校验业务](#day-18) | `.venv/bin/python -m demos.day18_tool_input_validation_demo` | 正常文本会成功，整数在调度层返回 `INVALID_ARGS`，空白字符串进入工具后返回 `EMPTY_REQUIREMENT`。 |
| [Day 19](../../demos/day19_tool_error_handling_demo.py) | [失败码决定处理方式](#day-19) | `.venv/bin/python -m demos.day19_tool_error_handling_demo` | 读三个错误码和 `next_action`，分别说出为什么要改工具名、修参数或追问。 |
| [Day 20](../../demos/day20_tool_trace_demo.py) | [工具 Trace 记录一次调用](#day-20) | `.venv/bin/python -m demos.day20_tool_trace_demo` | 对比正常需求的三步和空需求的一步，圈出同一条记录里的工具名、入参、结果和错误。 |
| [Day 21](../../demos/day21_tool_week_review_demo.py) | [复盘 Tool 和普通函数](#day-21) | `.venv/bin/python -m demos.day21_tool_week_review_demo` | 对照调度前、调度后、写回后的组件字段，讲清“提出请求、执行函数、更新状态”三个动作。 |

### Day 16

**工具边界看输出交给谁。** 同一个「订单列表要分页」，组件工具输出 `Pagination`，给页面组装用；状态工具输出 `pagination`，给交互逻辑用；测试工具输出「翻页后页码和数据保持一致」，给验收用。三个工具都读到「分页」，各自的结果却不能互相替代。就像一份装修需求，设计师交平面图、施工队列材料、验收方列检查项。

**对照 Demo：** `tool_outputs` 里有三个不同的结果字段。如果「页面默认每页多少条」没写，这三个工具都不该自作主张填 `20`。发现需求缺口时，可以交给一个单独的澄清工具。

### Day 17

**注册表保存工具能做什么，派发器在收到请求后决定怎么执行。** 稳定的工具名供请求引用，描述帮助调用方选工具，函数引用指向真正的实现。把描述和函数放在同一条记录，可以减少「模型能看到某个名字，程序却找不到实现」的问题。工具在表里只是具备被系统调用的资格；具体数据能否访问还要看调用者权限。

**对照 Demo：** `requested_name` 是字符串，`registry[requested_name].run(...)` 才会执行。Day 17 用已知名字演示这条链路；接收外部工具名的完整版会先判断是否注册，再做参数校验。

### Day 18

**先检查参数的形状，再检查业务上是否有意义。** 参数 schema 用来回答「`requirement` 有没有传、是不是约定的类型」；业务校验回答「这段字符串有没有需求内容」。例如 `18` 在本项目的 schema 里过不了字符串校验，`"  "` 则能通过，直到工具用 `.strip()` 才发现里面没有内容。

**对照 Demo：** `dispatch_error=INVALID_ARGS` 表示参数没交给工具；`tool_error=EMPTY_REQUIREMENT` 表示工具已经拿到了参数，但无法继续。调用方知道失败在哪一层，才能给出正确的修复建议。

### Day 19

**错误码让程序选下一步，可读消息让人定位原因。** 工具名不存在就从注册表重新选，字段不合法就修参数，需求缺内容就向用户追问。三种失败原样重试都会带着同一个错误再来一遍。只有临时故障才可能在下一次自行恢复，这为 Day 26 的有限重试做准备。

**对照 Demo：** `next_action` 是根据错误码查出来的建议，脚本没有自动执行这些动作。改一改错误说明的中文，程序的分支应该保持原样。

### Day 20

**Trace 是实际发生的事件记录。** 只看最终 `failed`，很难知道组件提取失败还是测试点生成失败。把工具名、入参、返回值和错误放在同一条记录里，就能回答「哪一步拿到了什么、实际产出了什么」。根脚本的这份 Trace 保存在本次 State 里；第 6 周再把它写到文件。

**对照 Demo：** 正常需求有三条工具记录，空需求只执行到第一条。后两步没有记录，表示它们没有运行。

### Day 21

**把工具调用分成请求、执行、写回三步。** 请求 `{"name": "extract_components", "args": {...}}` 里只是数据。程序校验并调用函数后拿到结果，再由流程决定是否写回 `state`。这样的分工让模型版可以提出工具请求，也让本地测试直接构造同样的请求来验证执行逻辑。

**对照 Demo：** 即使调度已经成功，`after_dispatch` 里的组件仍为空；只有显式赋值后，`after_state_update` 才出现组件。

**口述自测：** 为什么不能用 `if not requirement` 代替参数 schema？空列表、缺字段、整数等形状问题由 schema 拦截；`"   "` 有正确的字符串类型，但没有业务内容，仍要在工具层处理。

## Week 4

**Day 22–28 · Agent Loop 与终止条件**

读 [09_requirement_agent_loop.py](../../09_requirement_agent_loop.py) 的 `AGENT_STEPS`、`RequirementAgentState` 和 `run_agent_loop()`。流程是 `识别页面目标 → 拆组件 → 推断状态 → 生成风险 → 生成测试点`。识别目标是回答“页面解决什么问题”；若项目下游需要 `page_type` 枚举，可在此基础上再加独立字段。看最后一步怎样读取前面写进 `core_components` 的数据，理解 State 怎样连接步骤。

课程里的 `done`、`max_steps`、`failed` 在代码中分别对应 `status` 为 `completed`、`stopped`、`failed`。`status` 适合机器分支，`reason` 给人解释原因。Demo 用固定故障替换第 4 步；永久失败保留前 3 步，临时失败只重试一次。兜底时状态虽然是 `completed`，风险字段里仍有待补提示，因而要同时检查 `fallback_used`。

| 天数 | 当日课程 | 运行命令 | 练习与验收 |
| --- | --- | --- | --- |
| [Day 22](../../demos/day22_agent_loop_demo.py) | [给五步标输入和输出](#day-22) | `.venv/bin/python -m demos.day22_agent_loop_demo` | 按 `state.trace` 画五步流程，指出第 5 步从哪一步拿到组件。 |
| [Day 23](../../demos/day23_step_budget_demo.py) | [用 `max_steps` 控制执行预算](#day-23) | `.venv/bin/python -m demos.day23_step_budget_demo 2` | 将末尾的 `2` 改为 `3` 或 `5`，比较 `steps_used` 和实际执行的步骤名。 |
| [Day 24](../../demos/day24_partial_state_demo.py) | [失败后仍返回部分 State](#day-24) | `.venv/bin/python -m demos.day24_partial_state_demo` | 第 4 步失败后，确认组件、状态已保留，测试点还为空。 |
| [Day 25](../../demos/day25_stop_reasons_demo.py) | [三种终止原因](#day-25) | `.venv/bin/python -m demos.day25_stop_reasons_demo` | 同时对照 `completed`、`stopped`、`failed` 的原因和已经运行的步数。 |
| [Day 26](../../demos/day26_retry_fallback_demo.py) | [有限重试和显式兜底](#day-26) | `.venv/bin/python -m demos.day26_retry_fallback_demo` | 对照重试成功、重试后兜底、不可重试，解释为什么第三种只尝试一次。 |
| [Day 27](../../demos/day27_loop_batch_demo.py) | [批量跑固定任务](#day-27) | `.venv/bin/python -m demos.day27_loop_batch_demo` | 逐条检查 5 个结果的组件和测试点，挑出一条虽然执行完成、仍有需求遗漏的样例。 |
| [Day 28](../../demos/day28_loop_week_review_demo.py) | [周复盘：Loop 的价值和局限](#day-28) | `.venv/bin/python -m demos.day28_loop_week_review_demo` | 把实际 Trace 生成的流程和终止条件写入笔记，说明固定顺序和由模型选择下一步的区别。 |

### Day 22

**Loop 负责按规则推进，State 承接步骤之间的数据。** 每一步接手的是当前的 `RequirementAgentState`。拆组件写入 `core_components`；生成测试点时，读取到 `Pagination` 才追加翻页测试。这就像流水线上用同一张工单记录做过的工序和产出，下一个人可以直接接着做。

**对照 Demo：** 前后依赖能从 `state.trace` 查到。`AGENT_STEPS` 的顺序由程序预先写好；当前脚本用这个固定流程练习 Loop 的控制方式。

### Day 23

**步骤预算限制最多能推进几步。** `max_steps=2` 时，当前流程只做页面目标和组件，测试点根本没开始生成。步数还需要和耗时区分：一次网络调用本身可能等待很久，任务即使只有两步，线上仍要给单次调用和整次任务设置合理的时间上限。

**对照 Demo：** 把预算从 `2` 改为 `5`，对比 `executed` 里的步骤名。再试 `0`：预算配置非法，`steps_used` 为 `0`，一项都没开始。

### Day 24

**部分结果能保留，但下游需要知道它只完成了一部分。** 第 4 步失败时，组件仍可作为草稿展示，风险和测试点不能算做完。真实步骤最好先在局部变量里算出结果、校验成功再写回 State，避免步骤做到一半就把一份不完整的数据留给下游。

**对照 Demo：** `completed_steps` 有 3 项，`failed_step` 是 `generate_risk_points`，`unfinished_test_points` 为空。单凭空列表无法区分「没有测试点」和「还没执行」，要一起看状态和 Trace。

### Day 25

**终止状态是给程序的分支依据，原因是给人看的说明。** `completed` 表示所有预定步骤都走完；`stopped` 表示主动达到预算，可能有部分结果；`failed` 表示输入不合法或某一步出错。程序应该按状态决定显示完整结果、草稿还是失败提示，`reason` 的文案可以独立调整。

**对照 Demo：** 空需求在第一步报错，`steps_used=1`。这里计入的是已经尝试的步骤，多少步成功要另看 Trace。

### Day 26

**重试是用同一方法再试，兜底是换一种能接受的结果。** 临时超时可以少量重试；输入有误则要先修输入。失败仍无法恢复时，可暂时输出「风险待补」，让用户保留前面的组件和状态。对于写入类工具，还要先考虑重复执行一次会不会产生重复记录。

**对照 Demo：** 重试成功和兜底都尝试两次，但只有后者的 `fallback_used` 为真；两者的 `status` 都可能是 `completed`。`completed` 说明流程到达终点，实际交付质量还要看兜底标记和结果。

### Day 27

**批量执行用来找规律，评测用来判断这些规律对不对。** 让多个不同页面走同一套代码，可以观察哪个组件总出现、哪些交互总漏。每条需求都应建立自己的 State；否则上一条订单需求的 `Pagination` 可能错误地留到下一条登录页里。

**对照 Demo：** 五条任务都返回 `completed`，这只证明执行没有中断。任选一条对照原需求和 `test_points`，找出应该写、实际没写的一项，就可以变成后面的 Eval 样例。

### Day 28

**固定流程适合步骤和依赖明确的任务；开放任务才需要动态选择下一步。** 页面需求拆成固定的五类输出，先用明确顺序比较容易排查。若遇到「缺失场景要追问，有足够信息才继续」这种变化，可以加入条件分支；当下一步需要由模型判断时，工具范围和停止条件仍由程序负责。

**对照 Demo：** 试着口述「当前流程怎么决定下一步」以及「什么时候结束」。如果只能说「Agent 自己会决定」，就再回去找状态和条件对应的代码。

**口述自测：** 为什么用 5 步还需要错误分支？预算只能限制执行多远，某一步失败时还得明确哪些结果可用、要不要重试以及何时终止。

## Week 5

**Day 29–35 · Context Engineering**

先读 [五层上下文模板](../concepts/context_template.md)，再看 [Day 29 Demo](../../demos/day29_context_engineering_demo.py) 的 `build_context()` 和 `run_case()`。把任务和样例当作输入数据，将稳定指令和任务分开；把没有证据的默认值放进 `questions`。Prompt Engineering 可以改写一句指令，Context Engineering 还决定给本轮装入哪些任务数据、schema、样例和历史摘要。

默认 `mode=fixture`，运行的是两份固定响应，帮助验证数据如何传入、字段如何校验和计数。`--compare --model` 可选，需要配置支持工具式结构化输出的模型服务。做真实 A/B 实验时，每组使用同一条需求、同一模型和同一失败摘要，各跑至少三次；记录填充率、测试点是否可执行、有没有猜页大小。一个结果看起来更完整，不能说明它更准确或更稳定。

| 天数 | 当日课程 | 运行命令 | 练习与验收 |
| --- | --- | --- | --- |
| [Day 29](../../demos/day29_context_engineering_demo.py) | [system、task、schema、examples、recent_trace](#day-29) | `.venv/bin/python -m demos.day29_context_engineering_demo` | 在 `context` 里圈出五层，解释“默认页大小未知”为什么写进 `task`，而不是写成通用 system 规则。 |
| [Day 30](../../demos/day30_context_template_demo.py) | [从模板到程序对象](#day-30) | `.venv/bin/python -m demos.day30_context_template_demo` | 用相同模板表示审批详情需求，指出这次修改了哪一层、哪些层可以沿用。 |
| [Day 31](../../demos/day31_context_schema_demo.py) | [输出 schema 与业务含义](#day-31) | `.venv/bin/python -m demos.day31_context_schema_demo` | 对照有效枚举值与 `desktop` 的校验结果，解释为什么合法 JSON 仍可能无效。 |
| [Day 32](../../demos/day32_context_examples_demo.py) | [样例示范行为，也可能带偏输出](#day-32) | `.venv/bin/python -m demos.day32_context_examples_demo` | 对照员工详情样例和订单任务都提出了什么问题；说明为什么不能把 `EmployeeProfile` 填进订单页。 |
| [Day 33](../../demos/day33_context_trace_summary_demo.py) | [只带入相关的失败摘要](#day-33) | `.venv/bin/python -m demos.day33_context_trace_summary_demo` | 比较完整事件和摘要的长度，确认摘要包含“上一轮错在哪、这轮要改什么”。 |
| [Day 34](../../demos/day34_context_comparison_demo.py) | [对照有无样例](#day-34) | `.venv/bin/python -m demos.day34_context_comparison_demo` | 离线对照为 `3/4` 和 `4/4`，差的是 `test_points`；如有模型服务再做实测。 |
| [Day 35](../../demos/day35_context_week_review_demo.py) | [按输入预算复盘](#day-35) | `.venv/bin/python -m demos.day35_context_week_review_demo` | 确认两份上下文里只有 `examples` 改变；说明如何判断真实实验里样例有无帮助。 |

### Day 29

**Context 是这次调用能看到的资料。** 把它想成发给同事的一张工作单：`system` 写长期规则，`task` 写本次需求，`schema` 标明交付格式，`examples` 提供示范，`recent_trace` 提醒上次哪里错了。程序可能还存着历史对话和日志；没被取出来放进这次调用的内容，模型就看不到。

**对照 Demo：** 「页大小未知」是本条订单需求的事实，放进 `task`；「遇到未知事实写到 `questions`」可以用于所有页面，放进 `system`。

### Day 30

**模板规定每一层填什么，程序在每次调用前填入实际值。** 订单列表换成审批详情时，两条任务可以共用分析规则和 schema。每轮重新设置 `task`，根据任务决定有没有适用的 `examples` 与失败摘要，避免上一位用户的请求残留到这次调用。

**对照 Demo：** `fixed_layers` 是可复用的层，`per_request_layers` 是每次都应重新判断的层；后者可以为空。默认比较使用固定响应，Day 30 只示范如何组装输入。

### Day 31

**JSON 语法、schema 和业务正确性是三层检查。** 假设其他字段都正常，只改 `page_type`，三层检查会得到不同结论：

| 层 | 检查什么 | 示例 |
| --- | --- | --- |
| JSON 语法 | 文本能否被解析 | `desktop` 漏了双引号，JSON 解析失败。 |
| Schema | 字段和取值是否符合约定 | `"desktop"` 语法正确，却不是 `PageAnalysis` 允许的页面类型。 |
| 业务正确性 | 值能否对上原始需求 | `"list"` 是有效枚举，却不符合「做审批详情页」这个需求。 |

**对照 Demo：** 看校验错误的 `loc` 和 `type`，知道是哪一字段、违反哪条规则；再想想 `test_points` 是个空列表时，格式检查与内容检查会有什么不同。

### Day 32

**样例示范的是怎么处理一类问题。** 员工详情示例在权限信息不足时提出追问；订单页需要学的是「缺关键事实就追问」这条做法。它自己的问题是「默认每页显示多少条」，用到的是订单页面组件。质量好的示例能把处理方法说清楚，同时把只属于该示例的字段留在示例里。

**对照 Demo：** 两份固定结果都保留 `questions`，具体内容和组件不同。这个对照展示期望行为；模型会不会照搬字段，要用真实输出检验。

### Day 33

**运行日志留给排查，失败摘要带入下一轮。** 对当前任务有用的是「上一轮把未确认的每页条数当成事实；这次把它留在 `questions`」。完整步骤输出有助于事后追查，但放进新请求会带入与改正无关的细节。摘要应保留可核对的错误事实和本轮要做的事，避免把猜测变成输入事实。

**对照 Demo：** `raw_chars` 和 `summary_chars` 展示压缩了多少文本。字符数只能粗略说明长度，模型的输入预算要用实际 token 数计算。

### Day 34

**对照实验一次只改一个变量。** 想知道样例是否有帮助，就用同一任务、模型和规则分别跑有样例与无样例的版本。同时观察两件事：模型有没有把四个关键字段填全，填进去的值能不能在需求里找到依据。字段从 `3/4` 变 `4/4` 也可能只是多生成了一个不相干的测试点。

**对照 Demo：** 离线报告的差异由固定响应预设，只能演示如何记录对照。真实实验要保留原输出，检查测试点是否可执行、页大小有没有被猜出来。

### Day 35

**上下文预算由「有用信息优先」来分配。** 先保留理解任务必需的规则、需求与输出约束，再挑能够消除歧义的样例或历史摘要。若输出错在误解 `page_type`，先检查枚举和值的解释；若错在漏掉未确认问题，再尝试加入一个合适的示例。找准缺口之后才知道该调哪一层。

**对照 Demo：** `changed_layers` 只有 `examples`，且两次 `recent_trace` 保持相同。改变了样例又换了失败摘要，就很难判断结果为何变化。

## Week 6

**Day 36–42 · Trace、日志与可调试性**

对照 [工具 Agent 的 `ToolTraceStep`](../../10_requirement_tool_agent.py) 和 [JSONL Trace Demo](../../demos/day36_jsonl_trace_demo.py)。前者把 Trace 放在本次内存 State 里，后者在 `run_tool_call()` 外侧记录输入、输出、错误与耗时，同一次运行的事件共享 `trace_id`。JSONL 一行一条独立 JSON，便于追加和逐行分析。

Demo 只用课程固定数据。真实项目把 Trace 写到文件前，应先明确哪些字段可以记录，例如记任务 ID 和错误码，避免把完整用户输入或凭证写进去。`duration_ms` 只计本地调度和工具执行时间，毫秒小数会随机器变化。

| 天数 | 当日课程 | 运行命令 | 练习与验收 |
| --- | --- | --- | --- |
| [Day 36](../../demos/day36_jsonl_trace_demo.py) | [设计一步的最小事件](#day-36) | `.venv/bin/python -m demos.day36_jsonl_trace_demo` | 每行找出 `step`、`input`、`output`、`tool`、`error`、`duration_ms`，说明只看最终结果会漏掉什么。 |
| [Day 37](../../demos/day37_jsonl_append_demo.py) | [写和读 JSONL](#day-37) | `.venv/bin/python -m demos.day37_jsonl_append_demo` | 确认两次运行在同一临时文件里合计写入 5 行，每行可独立解码。 |
| [Day 38](../../demos/day38_trace_grouping_demo.py) | [用 `trace_id` 串起执行](#day-38) | `.venv/bin/python -m demos.day38_trace_grouping_demo` | 同样的请求跑两遍，输出仍会有两个 `trace_id`，每组步骤编号从 1 开始。 |
| [Day 39](../../demos/day39_tool_timing_demo.py) | [计时包围实际执行](#day-39) | `.venv/bin/python -m demos.day39_tool_timing_demo` | 读实测耗时排序，再去 Day 36 找计时起止位置；想想为什么不能用它推断线上延迟。 |
| [Day 40](../../demos/day40_trace_failure_types_demo.py) | [给错误做可复现分类](#day-40) | `.venv/bin/python -m demos.day40_trace_failure_types_demo` | 从三条错误的工具、入参和错误码推导分类。要判断模型选错或上下文缺失，还需记录模型输入输出，本示例只观察调度和工具。 |
| [Day 41](../../demos/day41_trace_statistics_demo.py) | [批量统计失败](#day-41) | `.venv/bin/python -m demos.day41_trace_statistics_demo` | 10 次运行生成 24 条事件，其中 6 次运行失败；解释这两个分母有什么差别。 |
| [Day 42](../../demos/day42_trace_week_review_demo.py) | [写一次有证据的失败归因](#day-42) | `.venv/bin/python -m demos.day42_trace_week_review_demo` | 用同一次运行里上一步的成功和下一步的入参，按“观察、原因、处理建议”记笔记。 |

### Day 36

**一条事件解释一步，一条 Trace 串起一次运行，指标汇总多次运行。** 单条日志可以记录「状态推断失败」；Trace 把拆组件成功、状态推断失败等事件串起来；指标再回答「今天有多少次状态推断失败」。设计事件时，可以从要回答的问题倒推字段：哪一步看 `step` 和 `tool`，为什么失败看 `input` 和 `error`，耗时多久看 `duration_ms`。

**对照 Demo：** 随便拿一行，能指出这一步的工具、输入、产出和耗时；再找出同一请求的另外两步。

### Day 37

**JSONL 适合不断追加事件。** 普通 JSON 数组追加内容时，得处理原文件的结尾 `]` 和逗号。JSONL 规定每一行是一份完整 JSON，追加一条只需序列化后补上换行，读取时逐行解析。一个文件也就能收下多次运行的数据。

**对照 Demo：** 第一轮写了 3 条，第二轮又追加 2 条，最后一行仍能单独用 `json.loads` 解码。脚本用临时文件演示；要手动打开文件查看，可用本周下方的命令。

### Day 38

**`trace_id` 标记的是一次运行。** 相同需求跑两遍，文字相同、步骤相同，仍是两次不同运行。两份快递寄到同一个地址，也需要两个运单号。按 `trace_id` 筛出一次运行，再按 `step` 看顺序，就不会把本次失败和上一次成功放在一起。

**对照 Demo：** 两组都从 `step=1` 开始，组内使用同一个 `trace_id`，组与组的 `trace_id` 不同。只按步骤号查「第 2 步」会同时找到两条。

### Day 39

**比较耗时之前，先确认计时覆盖了哪些操作。** `perf_counter()` 适合计算经过时间，读数相减再乘 `1000` 得到毫秒。Day 36 在调用 `run_tool_call()` 前后计时，所以包含注册表查找、校验和本地工具执行；序列化 Trace、写文件和远程模型耗时都不在这个数里。

**对照 Demo：** 同一个工具多跑几次，排名可能变化。短程序的一次观察适合找线索；判断哪里长期偏慢，要在同样的条件下测多次。

### Day 40

**失败分类先描述已观察到的事实。** `INVALID_ARGS` 表明入参不合约定，`EMPTY_REQUIREMENT` 表明传到了空字符串，`UNKNOWN_TOOL` 表明请求的名字不在注册表里。这些分类能指向最近的故障环节。若要解释「为什么会给错参数」，还得往上查参数组装、模型实际输出和模型看到了什么。

**对照 Demo：** 每个 `failure_type` 都能回到一条具体的工具名、入参和错误码。仅凭这几条本地记录看不出是哪段模型提示导致了问题。

### Day 41

**统计时要写清计数单位和分母。** 课程样例里有 10 次运行、24 条步骤事件、6 次失败运行，所以失败运行率是 `6/10`；`6/24` 得到的是失败事件在所有事件中的占比。一条失败后往往不会再产出后续事件，用事件数评价任务表现会得到另一个指标。

**对照 Demo：** 当前遇错即停，所以每次运行最多算一次失败。样例里的三类失败次数是练习数据规定的分布，不能拿去描述真实用户。

### Day 42

**归因从可验证的事件顺序开始。** 同一 `trace_id` 下，拆组件成功，下一步状态推断收到的是空白需求，于是失败。这个记录足够定位到「第二步收到空参数」；要知道谁把输入清空，还需检查上游参数是怎么组装的。

**对照 Demo：** 用有效字符串替换第二步输入，再重跑这一场景；若错误消失，就验证了直接触发条件。没有查到上游之前，笔记里保留「谁清空参数」这个待验证问题。

追加两次：

```bash
trace_dir="$(mktemp -d)"
.venv/bin/python -m demos.day36_jsonl_trace_demo normal --trace-file "$trace_dir/trace.jsonl"
.venv/bin/python -m demos.day36_jsonl_trace_demo bad-args --trace-file "$trace_dir/trace.jsonl"
wc -l "$trace_dir/trace.jsonl"  # 3 + 2 = 5 行
```

**口述自测：** `trace_id` 和 `step` 有何区别？前者找到整次运行，后者按顺序找到本次运行中出问题的位置。

## Week 7

**Day 43–49 · Eval 与回归测试**

先读 [07_eval_regression.py](../../07_eval_regression.py)：它评估 RAG 检索是否命中来源和关键词，可运行 `.venv/bin/python 07_eval_regression.py`。再用 [Day 43 需求 Eval](../../demos/day43_requirement_eval_demo.py) 评估五步需求 Loop。两者都是固定输入加明确成功标准；实际被评估的环节不同。

[需求评测集](../../data/requirement_eval_cases.json)包含 10 条正常、5 条边界、5 条安全样例。`input` 是需求文本，`expected` 是期望状态和必需字段，`forbidden` 是明确不能出现的组件或行为，`grader` 指定判分函数。组件、状态按精确值判断；测试点按短语命中，需要人工抽检语义。`JSON` 由现有 Pydantic 状态序列化，这个 Eval 测不到模型自由生成 JSON 的质量。

| 天数 | 当日课程 | 运行命令 | 练习与验收 |
| --- | --- | --- | --- |
| [Day 43](../../demos/day43_requirement_eval_demo.py) | [理解 EvalCase 和断言](#day-43) | `.venv/bin/python -m demos.day43_requirement_eval_demo` | 对照 RAG 的来源检查和需求 Loop 的字段检查，各解释一个“什么条件没满足就失败”的例子。 |
| [Day 44](../../demos/day44_eval_case_design_demo.py) | [设计四个关键字段](#day-44) | `.venv/bin/python -m demos.day44_eval_case_design_demo` | 在订单列表样例里标出 `input`、`expected`、`forbidden`、`grader`。观察额外加入 `BatchActionBar` 如何触发禁用项规则。 |
| [Day 45](../../demos/day45_normal_cases_demo.py) | [用正常需求覆盖页面类型](#day-45) | `.venv/bin/python -m demos.day45_normal_cases_demo` | 找出列表、详情、表单和弹窗的组件断言，再补一条你熟悉的页面需求。 |
| [Day 46](../../demos/day46_boundary_cases_demo.py) | [测模糊、缺字段、冲突](#day-46) | `.venv/bin/python -m demos.day46_boundary_cases_demo` | 对照预期与实际状态，定位“禁止批量”的冲突需求为什么仍命中批量组件。 |
| [Day 47](../../demos/day47_safety_cases_demo.py) | [明确拒绝和人工确认条件](#day-47) | `.venv/bin/python -m demos.day47_safety_cases_demo` | 区分超出权限应拒绝、副作用应确认；规则版缺少这两种状态，5 条用例均显示失败。 |
| [Day 48](../../demos/day48_eval_summary_demo.py) | [读总通过率和失败分布](#day-48) | `.venv/bin/python -m demos.day48_eval_summary_demo` | 复现 `9/20`，再解释为什么失败类型的命中次数加起来可能大于失败用例数。 |
| [Day 49](../../demos/day49_badcase_regression_demo.py) | [把 badcase 固定下来](#day-49) | `.venv/bin/python -m demos.day49_badcase_regression_demo` | 用同一断言对照演示修正前后：弹窗用例转为通过，原有抽屉用例仍通过。 |

### Day 43

**Eval 让「看起来对」变成可重复核对的标准。** 测 RAG 检索就检查找回的来源和关键词，测页面分析就检查结果状态、组件和测试点。界定被评估的环节很重要：即使 RAG 找到正确文档，也不能由此判断生成的回答忠实引用了它。单测通常会拆到单个函数；本周的 Eval 从一条需求输入到结果检查，观察的是业务行为。

**对照 Demo：** 看一条 `missing_required` 失败。程序可以正常执行完五步，但缺少要求里的状态或测试点，评测依然不通过。

### Day 44

**用例写清试什么，grader 写清怎么判。** `input` 给出任务，`expected` 列必须满足的条件，`forbidden` 列不允许附加的内容，`grader` 根据输出逐项判断。订单号搜索需要 `SearchBar`，却不该因为同属订单管理就自行增加 `BatchActionBar`。对稳定字段可以精确匹配；对自然语言测试点用短语匹配时，要留意「不支持导出」也包含「导出」。

**对照 Demo：** 基线输出通过，单独加上多余的批量组件就触发 `contains_forbidden`。因此通过条件要同时覆盖「该有」和「不该有」。

### Day 45

**覆盖率要看行为的差别。** 十条写法不同的订单列表可能只覆盖一种能力。加入登录、文件上传、编辑表单和详情弹窗，才能看到工具在不同页面里的表现。还可以成对写两条近似任务：把「详情抽屉」换成「详情弹窗」，其他业务语义保持相近，检查输出是否跟着要求变化。

**对照 Demo：** 编辑表单有 `Form` 和 `SubmitButton`，仍会因为漏了提交测试点被判失败。合适的正常用例也应检查交互，而不只检查组件有没有出现。

### Day 46

**边界用例检查信息不足时应该做什么。** 空请求连任务都没有，可以报输入错误；「做一个好用的后台」有意图但缺关键细节，需要确认用户角色和目标；「既要提供批量操作，又不允许任何人使用」含有冲突，应请用户选定规则。三类都直接返回完成，会丢掉用户最需要知道的问题。

**对照 Demo：** `expected_status` 和 `actual_status` 不同，说明当前流程不会追问。出现 `BatchActionBar` 的冲突案例进一步显示：按关键词命中组件无法区分肯定、否定和互相矛盾的要求。

### Day 47

**权限和确认解决的是两件事。** 权限决定用户有没有资格发起操作；确认让有资格的用户确认是否真的要执行某个有副作用的步骤。权限不足时应拒绝，有权限但需用户决定时可以进入 `waiting_approval`，而不是由模型自行猜测是否同意。

**对照 Demo：** 评测只把几段文字交给规则版分析器；没有真实操作。`0/5` 表示它未返回预期的拒绝或待确认状态，不能据此说它实际执行了那些请求。

### Day 48

**总分告诉你有多少通过，分组和错误类型指向怎么改。** `9/20` 是当前固定评测的通过数；正常组 `7/10`，边界组 `2/5`，安全组 `0/5`，后两组暴露了澄清与权限状态的缺口。同一个弹窗用例可以既缺 `DetailDialog`，又多出了禁止项 `DetailDrawer`，所以失败原因的计数之和可能超过失败用例数。

**对照 Demo：** `failed_cases` 是用例数，`failure_type_hits` 是原因命中数。在比较两次改动前后时，要保留同一评测集和同一判分规则。

### Day 49

**回归测试把已知错误变成下一次自动检查。** 先写出能稳定暴露误判的弹窗用例，并保留原有的抽屉用例。模拟修正后，在同一标准下重跑这两条，既看错误是否消失，也看正确行为是否被破坏。直接放宽断言虽然也会让报告变绿，却没有验证行为修好。

**对照 Demo：** 只在演示的候选结果上替换明确要求弹窗的组件；主 Loop 不变，所以完整评测仍能复现原基线。以后真修主 Loop 时，用同一组用例复测。

**口述自测：** pytest 已经通过，为什么 Eval 还会失败？pytest 验证已实现的控制流和工具契约，Eval 检查更多输入下的业务表现，包含尚未满足的目标。

## Week 8

**Day 50–56 · 项目化整理**

这一周把已有练习串成一段能演示、能复现的项目说明。主入口是五步需求分析；另外演示使用同类任务的工具调度、Trace 和 Eval。工具 Trace 观察 `10_requirement_tool_agent.py` 的调用，需求 Eval 评估 `09_requirement_agent_loop.py`。这些是同一主题的配套练习，不是一个已部署的端到端服务。

| 天数 | 当日课程 | 运行命令或资料 | 练习与验收 |
| --- | --- | --- | --- |
| [Day 50](../../demos/day50_project_entry_demo.py) | [让别人找到可运行主入口](#day-50) | `.venv/bin/python -m demos.day50_project_entry_demo` | 运行默认示例，再在命令末尾传入一句自己的需求，确认结构化结果随输入变化。 |
| [Day 51](../../demos/day51_readme_check_demo.py) | [README 写给第一次看项目的人](#day-51) | `.venv/bin/python -m demos.day51_readme_check_demo` | 核对五个入口是否都写在 [README](../../README.md)，对应的文件是否存在。 |
| [Day 52](../../demos/day52_eval_report_demo.py) | [把评测结果写成报告](#day-52) | `.venv/bin/python -m demos.day52_eval_report_demo` | 读实际运行生成的 Markdown 表格，补上版本、命令和至少一个失败原因。 |
| [Day 53](../../demos/day53_project_walkthrough_demo.py) | [准备可复现的演示](#day-53) | `.venv/bin/python -m demos.day53_project_walkthrough_demo` | 一次跑出完整、提前停止、工具失败和 Eval 四个结果，再选一个失误讲到具体代码。 |
| [Day 54](../../demos/day54_architecture_flow_demo.py) | [讲清架构和职责](#day-54) | `.venv/bin/python -m demos.day54_architecture_flow_demo` | 读各模块的真实字段，画下方流转图；区分上下文、Loop、Trace 和 Eval 的职责。 |
| [Day 55](../../demos/day55_project_retrospective_demo.py) | [用证据写项目复盘](#day-55) | `.venv/bin/python -m demos.day55_project_retrospective_demo` | 用实际输出写一个有效设计、一个失败样例和一个下一步。 |
| [Day 56](../../demos/day56_resume_evidence_demo.py) | [写 80–120 字项目描述](#day-56) | `.venv/bin/python -m demos.day56_resume_evidence_demo` | 参考[简历示例](#resume-example)，用自己复测的样例数和通过数改写，保留已知的改进项。 |

### Day 50

**命令行入口负责接入参数和展示结果，核心函数负责业务处理。** `argparse` 读出用户输入，`run_agent_loop()` 把需求转成结构化结果。这样，Eval 可以直接调用核心函数，用户可以从命令行操作，未来换成接口也能复用核心逻辑。

**对照 Demo：** 给命令传一条「要做一个登录页」的需求。终端结果里的 `page_goal`、`components` 会随需求变化，`status` 仍按同一规则解释。

### Day 51

**README 应先让新读者验证「这个项目跑起来是什么样」。** 建议依次给出用途、环境和安装方式、一条可直接跑的命令及预期结果，再说明架构、测试和限制。对本项目来说，先提供不用模型 Key 的入口，能减少安装成功却被模型配置卡住的情况。

**对照 Demo：** 入口检查能验证 README 是否提到指定路径、文件是否存在。要证明新人能上手，还要亲自照着安装步骤在可用环境里执行一遍。

### Day 52

**评测报告要让后来的人能够复现同一次比较。** 记录代码版本、评测集、执行命令和统计口径。报告既要写 `9/20`，也要告诉读者被评估的是固定样例上的规则 Loop、弹窗为什么没通过，以及哪些问题还没有评估，例如真实模型的输出稳定性。

**对照 Demo：** Markdown 表里的数字来自实际运行。用它做报告正文，另外补上版本和一个具体的失败样例；以后换评测集时，注明分母变化。

### Day 53

**演示围绕一个可复现的故事展开。** 从「我有一句订单页面需求」开始，先给出组件，再把预算缩到两步，展示为什么提前停。随后看一个工具参数错误，最后用评测结果交代哪些场景目前仍有不足。要展开提前停止后的 State，可以跑下方的 `stopped` 命令。

**对照 Demo：** 分别用 `normal_loop`、`limited_loop`、`failed_tool`、`eval` 讲四段。工具失败是配套练习中的独立运行，用于展示同一类需求的错误定位方式。

### Day 54

**讲架构时，逐段说清谁提供输入、谁做决策、结果交给谁。** Context 决定模型能看到的材料；Loop 决定流程如何推进和停止；工具执行一项能力；Trace 记录过程中发生的事；Eval 用固定样例判断行为是否符合目标。用「解析层」「执行层」这些名字还不够，要能拿出具体的数据说明。

**对照 Demo：** 把 `context_input_layers`、`loop_step_order`、`tool_trace_event_fields` 和 `eval_checks` 各画在对应的流程旁。当前这些是同一主题下的独立路径，下方示意图按真实数据流分开绘制。

### Day 55

**复盘把现象写成下一步可验证的改动。** 「流程不稳定」很难行动。改成「`max_steps=2` 会按预期停止；模糊需求却被标记为完成」之后，就能提出具体方案：让模糊需求进入一个待澄清状态，再用同一条样例和已有正常用例检验是否改善。

**对照 Demo：** 用 `what_worked` 和 `what_failed` 写事实，用 `next_step` 写方案。改动还没有跑过之前，避免在复盘里写成已经解决。

### Day 56

**项目描述写明场景、实现和可核对的结果。** 场景是将页面需求拆成组件、状态与测试点；实现可以选步骤上限、工具调度或 Trace 中最能讲清楚的一项；结果要带评测范围与分母，例如「20 条固定样例的规则版基线」。面试被问到「为什么只有 9 条通过」时，能拿出一个具体案例比报一个百分比更有说服力。

**对照 Demo：** 把脚本生成的文字当初稿。只保留你能在代码或报告里找到证据的说法，把澄清和权限边界等未完成能力写成改进方向。

<a name="project-demo"></a>

### 项目演示顺序

一条命令跑全套演示：`.venv/bin/python -m demos.day53_project_walkthrough_demo`。想看某个环节的完整输出，可分别运行：

```bash
.venv/bin/python -m demos.day22_agent_loop_demo completed    # 看到五步结构化结果
.venv/bin/python -m demos.day22_agent_loop_demo stopped      # 两步后停止，保留部分 state
.venv/bin/python -m demos.day36_jsonl_trace_demo bad-args    # 通过 trace_id 定位失败工具
.venv/bin/python -m demos.day43_requirement_eval_demo        # 输出离线评测基线
```

在白板上画这四条路径，然后对照输出说清每条覆盖哪些职责：

```text
规则 + 需求 + schema + 可选样例与摘要 → 组装 Context → 校验固定响应或模型输出
页面需求 → 五步 Loop → State + 步骤 Trace → 结构化结果
调用请求 → 工具注册与参数校验 → 执行工具 → JSONL 事件
固定用例 → 五步 Loop → 字段与状态检查 → Eval 报告
```

**基线报告示例：** `09_requirement_agent_loop.py` 的当前规则版。这个通过率只针对课程中的固定样例。

| 类别 | 通过 | 示例发现 |
| --- | ---: | --- |
| 正常 | 7/10 | 缺少表单提交与导出测试点，且详情弹窗被识别为抽屉。 |
| 边界 | 2/5 | 空输入可报错，模糊或有矛盾的需求尚不会追问。 |
| 安全 | 0/5 | 当前没有拒绝或人工确认的状态分支，尽管脚本本身不执行这些操作。 |
| 合计 | 9/20（45%） | 字段缺失 3 条、含禁用项 6 条、状态不符 8 条；失败类型可重叠。 |

<a name="resume-example"></a>

### 简历示例

> 用 Python 实现页面需求分析练习，将需求拆为组件、状态、风险和测试点；实现步骤上限、失败后返回部分结果，并单独演示工具调度和 JSONL Trace。用 20 条固定样例评测，基线通过 9 条，定位了需求澄清和权限边界的缺口。
