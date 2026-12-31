# 第 3 周逐日课程 · Day 16–21

本篇保留原逐日讲义、独立 Demo 与运行命令。先读理论模块，再按当天练习观察实际行为。

## Week 3

**Day 16–21 · 最小工具调用 Agent**

拿一句“做订单列表页，支持搜索、分页和导出”做贯穿案例。`extract_components` 回答“页面有哪些组件”，`infer_state` 回答“前端要记住什么”，`generate_test_points` 回答“怎么验证”。例如同一次“分页”需求应分别产生 `Pagination` 组件、`pagination` 状态和翻页测试点，三个工具的输出服务于不同下游。

阅读 [10_requirement_tool_agent.py](../../../10_requirement_tool_agent.py) 中的 `TOOL_REGISTRY`（工具说明）、`TOOL_HANDLERS`（名字到函数的映射）、`run_tool_call`（执行外部提交的调用）和 `run_requirement_tool_agent`（按预定顺序跑三个 handler）。目前固定步骤直接调工具；调度函数单独演示按名字派发。复习模型版链路时，对照 [Day 15](../../roadmaps/agent_development_daily_course_and_code.md#day-15) 的 `bind_tools → tool_calls → invoke`。

| 天数 | 当日课程 | 运行命令 | 练习与验收 |
| --- | --- | --- | --- |
| [Day 16](../../../demos/day16_tool_responsibilities_demo.py) | [工具只做一件事](#day-16) | `.venv/bin/python -m demos.day16_tool_responsibilities_demo` | 从同一个订单需求找出 `components`、`states` 和 `test_points`，为三个工具各写一句输入和输出。 |
| [Day 17](../../../demos/day17_tool_registry_demo.py) | [注册和派发各管什么](#day-17) | `.venv/bin/python -m demos.day17_tool_registry_demo` | 把工具说明和 Python 函数放在同一条记录；切换 `requested_name`，确认同一张表能找到并调用另一个工具。 |
| [Day 18](../../../demos/day18_tool_input_validation_demo.py) | [Pydantic 校验形状，工具校验业务](#day-18) | `.venv/bin/python -m demos.day18_tool_input_validation_demo` | 正常文本会成功，整数在调度层返回 `INVALID_ARGS`，空白字符串进入工具后返回 `EMPTY_REQUIREMENT`。 |
| [Day 19](../../../demos/day19_tool_error_handling_demo.py) | [失败码决定处理方式](#day-19) | `.venv/bin/python -m demos.day19_tool_error_handling_demo` | 读三个错误码和 `next_action`，分别说出为什么要改工具名、修参数或追问。 |
| [Day 20](../../../demos/day20_tool_trace_demo.py) | [工具 Trace 记录一次调用](#day-20) | `.venv/bin/python -m demos.day20_tool_trace_demo` | 对比正常需求的三步和空需求的一步，圈出同一条记录里的工具名、入参、结果和错误。 |
| [Day 21](../../../demos/day21_tool_week_review_demo.py) | [复盘 Tool 和普通函数](#day-21) | `.venv/bin/python -m demos.day21_tool_week_review_demo` | 对照调度前、调度后、写回后的组件字段，讲清“提出请求、执行函数、更新状态”三个动作。 |

### Day 16

#### 工具是模型连接外部系统的接口

语言模型根据已有上下文生成文本，本身不能直接读取业务数据库、查询最新订单或提交退款。Tool 把这些外部能力表示成模型可理解的调用契约：名称标识能力，描述说明用途，参数 Schema 约束输入，执行函数完成操作。模型输出工具名和参数后，应用才执行函数；模型生成一段“已查询订单”的文字，并不会让查询自动发生。

工具设计的核心是让一项能力具有明确的业务含义。查询订单状态和修改收货地址有不同的输入、权限与副作用，适合分别提供。数据库连接、SQL 执行、结果转换通常只是一次查询的内部实现，把它们全部暴露成工具会让模型承担本可由程序保证的技术细节。工具边界因此应围绕稳定的业务能力和下游需要的结果划分。

职责过于宽泛时，模型难以判断工具到底会做什么，也难以生成正确参数；职责过于细碎时，一项任务需要更多调用，增加延迟、成本和中间出错机会。合理的粒度是让调用者能够说清“在什么条件下用它、输入什么、得到什么、失败意味着什么”。如果两个工具描述近乎相同，应先澄清能力差别，再考虑增加提示词。

工具契约还应表达结果的确定程度。查询成功、请求已受理、操作已完成是不同状态；未知值不能随意补成默认值。例如需求未说明分页大小，提取工具可以记录“需要确认”，不应把常见的 20 条当成用户事实。保持事实、推断和待确认信息的区别，才能让后续步骤正确使用结果。

**理论阅读：** [Hello-Agents 第 7 章][H7]的工具系统；[Function Calling][O1]的工具定义与调用流程。

**工具边界看输出交给谁。** 同一个「订单列表要分页」，组件工具输出 `Pagination`，给页面组装用；状态工具输出 `pagination`，给交互逻辑用；测试工具输出「翻页后页码和数据保持一致」，给验收用。三个工具都读到「分页」，各自的结果却不能互相替代。就像一份装修需求，设计师交平面图、施工队列材料、验收方列检查项。

**对照 Demo：** `tool_outputs` 里有三个不同的结果字段。如果「页面默认每页多少条」没写，这三个工具都不该自作主张填 `20`。发现需求缺口时，可以交给一个单独的澄清工具。

### Day 17

#### 工具发现、选择与执行

工具注册表建立工具名、调用说明、参数契约和执行函数之间的对应关系。工具名是调用协议中的标识，函数引用是程序中的实现入口。两者可以采用不同命名，但映射必须一致；否则模型提出了一个看似合理的调用，应用却找不到对应实现。注册表使这份关系有统一的维护位置。

工具发现回答“当前有哪些能力可用”，工具选择回答“本次任务应使用哪项能力”，派发回答“怎样把这份请求交给实现”。它们是三个不同环节。选择既可以由固定代码完成，也可以由模型根据任务、描述和先前结果完成；执行器则根据名字查找实现，并在调用前验证参数与调用资格。

模型选择工具时主要依赖当前上下文中的名称、描述和参数说明。描述应说明使用条件、输入含义与主要限制，例如“根据订单号查询物流轨迹”比“获取信息”更有辨识度。对工具数量较多的应用，可以先按任务类型、权限或检索结果缩小候选集合，再交给模型选择，以减少上下文负担与用途混淆。

候选筛选也引入了新的取舍：筛选越严格，模型看到的工具越少，但正确工具也可能被遗漏。因此需要分别检查候选集合是否包含正确能力，以及模型是否从集合中选择正确能力。前者错误应调整发现或筛选逻辑，后者错误应检查描述、任务信息和决策过程。

工具列表代表本轮可提供的能力，不能替代执行时的权限检查。用户身份、工作空间和可访问资源应由应用确定，不能依赖模型填入的用户 ID。这样，即使请求参数格式正确，执行器仍能判断该调用在当前业务上下文中是否成立。

**理论阅读：** [Function Calling][O1]的工具说明与执行；[Hello-Agents 第 7 章][H7]的注册与派发。

**注册表保存工具能做什么，派发器在收到请求后决定怎么执行。** 稳定的工具名供请求引用，描述帮助调用方选工具，函数引用指向真正的实现。把描述和函数放在同一条记录，可以减少「模型能看到某个名字，程序却找不到实现」的问题。工具在表里只是具备被系统调用的资格；具体数据能否访问还要看调用者权限。

**对照 Demo：** `requested_name` 是字符串，`registry[requested_name].run(...)` 才会执行。Day 17 用已知名字演示这条链路；接收外部工具名的完整版会先判断是否注册，再做参数校验。

### Day 18

#### 输入契约与分层校验

工具调用跨越了自然语言和程序接口的边界。自然语言允许省略、模糊和推断，而函数执行需要明确的字段与取值。输入校验把这种差异显式处理：先确认请求能够被解析，再确认字段满足结构约定，最后判断业务含义与权限是否允许执行。

JSON 校验只判断文本能否解析成对象；Schema 校验判断必填字段、类型、枚举和数值范围；业务校验依赖具体场景，例如退款金额不能超过可退余额；权限校验依赖可信身份及资源归属。例如金额为 -10 的请求可以是合法 JSON，也可以满足“数字”类型，却不满足退款规则。

Python 类型标注通常用于表达约定和辅助静态检查，不会自动阻止错误输入。Pydantic 等运行时校验工具会根据模型定义检查数据，但具体行为取决于配置：某些类型允许转换，严格类型则拒绝转换。字符串类型本身也不意味着有内容，空白、长度限制和业务语义仍需要明确规则。

受约束生成和模型 API 的 strict 模式可以在支持的 Schema 范围内提高结构遵从性，但结构合法与事实正确是两个维度。模型可能填入存在于枚举中的错误值，也可能遭遇拒绝、截断或服务失败。应用应先检查响应状态，再解析和校验内容，不能假设每次响应都是完整的成功对象。

分层校验的价值还在于明确修复责任。字段缺失通常需要补参数，业务信息不足可能需要追问，权限不足需要拒绝操作。把它们统一报成“工具失败”，会让调用方失去决定下一步的依据，也容易对确定性错误进行无效重试。

**理论阅读：** [Function Calling][O1]的 Schema 与 strict；[Hello-Agents 第 7 章][H7]的工具输入契约。

**先检查参数的形状，再检查业务上是否有意义。** 参数 schema 用来回答「`requirement` 有没有传、是不是约定的类型」；业务校验回答「这段字符串有没有需求内容」。例如 `18` 在本项目的 schema 里过不了字符串校验，`"  "` 则能通过，直到工具用 `.strip()` 才发现里面没有内容。

**对照 Demo：** `dispatch_error=INVALID_ARGS` 表示参数没交给工具；`tool_error=EMPTY_REQUIREMENT` 表示工具已经拿到了参数，但无法继续。调用方知道失败在哪一层，才能给出正确的修复建议。

### Day 19

#### 错误是执行控制需要的信息

工具错误不仅用于展示异常，也影响流程的下一步。完整的错误结果应让应用知道失败发生在哪一层、操作是否已开始、结果是否确定，以及允许采取什么恢复动作。稳定的错误码适合程序分支，可读消息用于解释原因，二者应同时提供。

未知工具和参数不合法通常在执行前发现，原样重试不会改变结果。业务错误则来自工具内部，例如订单不存在、余额不足或需求缺少必要信息，需要修改请求、补充事实或结束流程。超时、部分网络故障和限流可能是临时错误，只有在重试有机会恢复且副作用可控时，才适合有限重试。

超时尤其需要区分“没有收到结果”和“操作没有发生”。查询超时通常可以再次查询；提交付款超时可能意味着付款已经完成，只是响应丢失。应用应先利用幂等键、状态查询或业务记录确认结果，再决定是否再次提交。否则恢复过程可能造成重复操作。

错误反馈也可以成为下一轮模型观察的一部分，但应以结构化数据传入，明确哪些参数需要修正。服务返回的错误文本可能包含外部内容，应作为数据处理，不能提升为新的系统规则。模型负责提出修正方案，执行器仍需重新校验每一次请求。

按层保留错误能支持后续归因。例如“参数校验失败”说明工具未被调用，却不能直接证明是模型选错参数；参数也可能在应用组装时被改坏。错误码提供最近的故障位置，Trace 和实际输入输出才能继续解释原因。

**理论阅读：** [Function Calling][O1]的执行结果回传；[持久执行][O5]的副作用与恢复。

**错误码让程序选下一步，可读消息让人定位原因。** 工具名不存在就从注册表重新选，字段不合法就修参数，需求缺内容就向用户追问。三种失败原样重试都会带着同一个错误再来一遍。只有临时故障才可能在下一次自行恢复，这为 Day 26 的有限重试做准备。

**对照 Demo：** `next_action` 是根据错误码查出来的建议，脚本没有自动执行这些动作。改一改错误说明的中文，程序的分支应该保持原样。

### Day 20

#### 工具结果回传与调用记录

工具执行后的结果需要回到决策过程，才形成完整的反馈闭环。在模型工具调用协议中，应用通常按工具调用 ID 把结果与请求关联，再把结果加入下一轮模型输入。模型由此知道刚才查到了什么、哪些信息仍缺失，并决定回答用户还是继续调用工具。

结果应提供足够支持下一步的信息，包括执行状态、核心字段、错误原因和必要的来源。只返回“成功”会丢失业务事实；原样返回整张数据库表又会增加上下文负担。可以先返回任务相关字段、分页信息或可继续读取的引用，在信息完整性和输入长度之间做取舍。

Trace 记录这条链路实际发生的事件：请求了哪个工具、使用了什么参数、执行返回了什么、是否发生错误。它与模型读到的简化结果可以不同。模型只需看到决策所需信息，排查时则可能需要更完整的输入输出、版本和耗时，两者应通过调用标识关联。

工具成功只表示该工具定义的操作成功。查询成功可能查到了错误对象，创建任务成功可能仅代表进入处理队列。因此应分别表达工具执行状态、业务完成状态和用户目标是否满足。最终完成判断需要检查结果与目标的关系，不能直接把工具 success 当作整次任务成功。

记录副作用工具时，操作 ID、幂等键和外部系统返回的状态尤其有用。它们不仅帮助排查，也让超时后的恢复具有可核对依据。Trace 是运行证据，但保存一条记录本身不会自动完成回滚、恢复或任务验收。

**理论阅读：** [Function Calling][O1]的工具响应消息；[Agent Eval][O6]的 transcript 与 outcome。

**Trace 是实际发生的事件记录。** 只看最终 `failed`，很难知道组件提取失败还是测试点生成失败。把工具名、入参、返回值和错误放在同一条记录里，就能回答「哪一步拿到了什么、实际产出了什么」。根脚本的这份 Trace 保存在本次 State 里；第 6 周再把它写到文件。

**对照 Demo：** 正常需求有三条工具记录，空需求只执行到第一条。后两步没有记录，表示它们没有运行。

### Day 21

#### 工具调用协议与 MCP 的位置

一次工具调用可以分成定义能力、提出请求、执行操作、回传结果和更新状态几个环节。Function Calling 主要让模型用结构化方式表达工具名和参数；函数在哪里运行、如何访问数据库、如何检查权限与保存结果，仍由应用负责。把协议请求与真实执行分开，也便于直接构造请求进行测试。

MCP 关注应用与外部能力服务之间的通信。Host 是管理模型与整体交互的应用，Client 负责与某个 Server 建立协议连接，Server 提供可发现的能力。Host 可以把发现到的 MCP 工具转换成模型可用的工具定义，接到工具请求后再经 Client 调用 Server。

因此，模型工具调用与 MCP 可以组成同一条链路：模型提出“查询物流”，应用验证请求，MCP Client 将调用送往 Server，Server 查询后返回结果，应用再交给模型。Function Calling 不要求必须使用 MCP，MCP 也不替应用决定每一步应选什么工具。

MCP 中的 Tools 表示可调用能力，Resources 表示可读取资源，Prompts 表示可复用提示模板。stdio 通过子进程的标准输入输出传递协议消息，常见于本地服务；Streamable HTTP 支持 HTTP 场景。传输方式不同，能力发现、错误处理和身份管理仍要按协议与应用设计落实。

最后，取得结果与更新业务状态仍是不同动作。状态更新应该由明确规则完成，例如只把成功且验证通过的组件结果写入 State。否则模型生成请求、远程工具执行与流程保存数据混在一起，很难判断数据在哪一步发生了变化。

**理论阅读：** [MCP 官方架构][O7]的参与者、能力与传输；[Function Calling][O1]的模型工具调用链路。

**把工具调用分成请求、执行、写回三步。** 请求 `{"name": "extract_components", "args": {...}}` 里只是数据。程序校验并调用函数后拿到结果，再由流程决定是否写回 `state`。这样的分工让模型版可以提出工具请求，也让本地测试直接构造同样的请求来验证执行逻辑。

**对照 Demo：** 即使调度已经成功，`after_dispatch` 里的组件仍为空；只有显式赋值后，`after_state_update` 才出现组件。

**口述自测：** 为什么不能用 `if not requirement` 代替参数 schema？空列表、缺字段、整数等形状问题由 schema 拦截；`"   "` 有正确的字符串类型，但没有业务内容，仍要在工具层处理。

## 资料与下一步

[课程总导航](../../roadmaps/agent_development_daily_course_day16_56.md) · [课程资料](references.md)

[C1]: https://github.com/datawhalechina/hello-agents
[C2]: https://huggingface.co/learn/agents-course/unit0/introduction
[C3]: https://academy.langchain.com/courses/intro-to-langgraph
[C4]: https://corporate.deeplearning.ai/courses/ai-agents-in-langgraph/information
[C5]: https://corporate.deeplearning.ai/courses/building-evaluating-advanced-rag/information
[I1]: https://www.xiaolinnote.com/ai/
[I2]: https://www.cnblogs.com/budaiwen/p/24049188
[H7]: https://github.com/datawhalechina/hello-agents/blob/main/docs/chapter7/第七章%20构建你的Agent框架.md
[H8]: https://github.com/datawhalechina/hello-agents/blob/main/docs/chapter8/第八章%20记忆与检索.md
[H9]: https://github.com/datawhalechina/hello-agents/blob/main/docs/chapter9/第九章%20上下文工程.md
[O1]: https://platform.openai.com/docs/guides/function-calling
[O2]: https://www.anthropic.com/engineering/building-effective-agents
[O3]: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
[O4]: https://docs.langchain.com/oss/python/langgraph/persistence
[O5]: https://docs.langchain.com/oss/python/langgraph/durable-execution
[O6]: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
[O7]: https://modelcontextprotocol.io/docs/learn/architecture
[O8]: https://docs.langchain.com/oss/python/langchain/retrieval
[O9]: https://agentskills.io/what-are-skills
[P1]: https://arxiv.org/abs/2210.03629
[P2]: https://arxiv.org/abs/2005.11401
