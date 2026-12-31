# 模型基础、训练与推理

本篇是独立理论讲义，说明概念、机制、适用条件、故障原因、方案与验证。新增理论不表示代码已经实现全部能力。

<a id="course-t01"></a>

### T01：Token、Attention、模型训练与消息模板

模型实际处理的是 Token 序列。Tokenizer 将文字、符号和代码转换为词表中的 ID，同一句中文在不同 tokenizer 下可能分成不同数量的 Token。因此字符数不能直接当成上下文长度，切块、成本与输出预算应依据所用模型计数。

在 Transformer 中，Token 先被表示为向量，并结合位置信息。Attention 让当前位置根据允许访问的上下文聚合其他位置的信息，多层网络形成更丰富的表示；自回归生成使用因果约束，逐步预测下一个 Token。它能利用上下文中的联系，却不自动核实事实，也不意味着注意到所有关键条件。

预训练主要让模型学习文本分布与通用能力，指令训练改善按任务和对话要求作答，偏好训练进一步调整行为。Base Model 与 Instruct Model 的使用条件不同，给 Base Model 包一层聊天模板不会自动完成指令训练。RAG 提供当前证据，工具执行外部动作，二者都不等于更新模型权重。

应用中的 system/user/assistant/tool 消息会由服务或模型模板转换为模型输入。不同模型采用不同特殊 Token 与 Chat Template，本地推理应使用匹配的 tokenizer/template，托管 API 通常由服务处理这些格式。重复套模板、丢掉工具结果角色或截断消息边界，都可能改变模型行为。

普通请求的模型不会因为上次对话发生过，就天然拥有这次输入未提供的历史；应用需要重新发送相关信息，或通过会话/持久状态机制恢复。KV cache 可以复用计算，不能替代业务记忆、权限和资料有效性。采样与输出预算继续见 S10，工具请求与真实执行继续见 Day 15–21。

**理论阅读：** [Hugging Face Unit 1][C2]及[消息与特殊 Token](https://huggingface.co/learn/agents-course/unit1/messages-and-special-tokens)；Hello-Agents 第 3 章。这里要求理解应用所需机制，不要求先实现 Transformer 或训练模型。

## 1. 从下一 Token 预测到应用能力

自回归语言模型学习的是条件分布 `P(x_t | x_1, …, x_(t-1))`。训练时，真实文本中的后续 Token 提供监督；生成时，模型把自己生成的 Token 接回输入，再预测下一步。这个机制解释了为什么模型能完成续写、分类、抽取和代码生成：任务说明、示例与输入改变了条件上下文。不过，训练目标本身没有保证答案符合数据库现状、引用真实存在或操作已经执行。

Token 的向量表示、位置编码、Attention 和前馈网络共同形成上下文表示。因果 Attention 限制当前位置访问未来 Token，并非把句子逐个独立处理；不同层能够聚合语法、指代与远距离联系。Embedding 模型为检索产生表示，生成模型逐 Token 输出，二者可以共享部分技术基础，但用途、训练目标和接口契约不同。

应用中的“理解需求”最终要通过可观察任务判断。例如模型从“查一下昨天订单”提取时间，仍需应用根据用户时区解析“昨天”，确定用户身份并查询真实订单。模型给出的日期格式正确，不代表日期语义或业务范围正确。因此模型能力、输入证据、工具正确性和执行约束共同决定系统效果。

多模态模型把图像、音频等转换为可与文本联合处理的表示，具体编码和 Token 预算由模型决定。能读取截图不等于能稳定解析每个表格单元格；OCR、坐标定位、文件解析与人工复核仍有独立价值。选型应使用实际文件、语言和任务验证，不能只依据“支持视觉”标签。

## 2. 预训练、指令训练与偏好优化

预训练通常用大规模数据学习通用表示与文本分布。数据质量、覆盖、去重和污染都会影响后续能力，模型参数更多也不能自动补足缺失领域资料。Base Model 擅长延续文本分布，Instruct Model 经过面向指令与对话的训练，更适合按消息角色响应；应用选用后者时仍需匹配 Chat Template。

监督微调（SFT）用输入和目标输出示范期望行为。它适合稳定格式、领域表达、分类和特定任务模式，但会受样本一致性、覆盖及泛化影响。训练集中把“没有查到”都写成猜测答案，模型就可能学到错误习惯。数据划分要避免同一文档、用户或任务的近重复样本同时进入训练与测试，否则离线表现会高估。

参数高效微调（PEFT）只训练少量附加或选定参数。LoRA 用低秩更新表示部分权重变化，减少可训练参数和优化器状态；QLoRA 通常结合量化的冻结基础权重与低秩适配器。它们降低微调资源需求，不意味着数据准备、验证和模型治理可以省略，也不保证推理延迟或最终模型体积按同样比例下降。

RLHF 是一类利用人类偏好改进模型行为的方法，常见流程包括偏好数据、奖励模型与策略优化。DPO 直接从偏好对构造优化目标，通常不需要同样的在线强化学习流程。二者都在调整行为偏好，不是通用事实校验器；偏好标注可能倾向更长、更自信的回答，训练后仍需检查真实性、拒答和工具使用质量。

对于应用开发，首先要会判断是否需要训练、怎样建立数据与评测闭环。完整预训练还涉及分布式训练、优化器、并行策略和大量算力，属于后续专项路线。基础讲义覆盖其作用和限制，不把八周应用课程等同于完整模型训练课程。

## 3. Prompt、RAG、工具与微调怎样配合

Prompt 改变本次输入，适合说明目标、输出契约、约束和示例。Few-shot 让模型在上下文中参考示范，不会更新权重。RAG 在运行时检索资料，适合可更新、需要出处或无法全部放入上下文的知识。工具提供计算、查询与动作，适合必须以外部系统为准的任务。微调改变模型行为分布，适合已能用稳定数据描述、并经验证值得训练的任务模式。

假设客服需要解释退款政策并申请退款。政策更新和引用适合 RAG，订单与退款状态必须查工具，退款请求需要应用校验与幂等执行，固定报告格式可以先用 Prompt 和结构化输出实现。只有当大量真实样本证明模型稳定误解某类业务表达，且提示和信息供给不足时，才评估微调收益。把最新订单状态训练进权重不能替代实时查询。

| 需求 | 优先机制 | 必须验证的限制 |
| --- | --- | --- |
| 调整语气、字段与任务步骤 | Prompt、示例、输出 Schema | 指令冲突、示例覆盖、格式与业务正确性 |
| 使用经常更新且需要引用的资料 | RAG | 召回、资料版本、证据支持和权限 |
| 计算金额、查库存、创建工单 | 工具 | 参数、身份、外部结果和副作用 |
| 学习大量稳定的领域任务模式 | SFT/PEFT | 数据质量、保留集、泛化、退化和训练成本 |
| 提升通用模型基础能力 | 预训练或专业模型研发 | 数据、算力与训练评测体系，超出普通应用迭代 |

这些机制可同时使用。判断依据应是失败归因和对照实验：检索没有取到政策时，换微调模型未必解决问题；工具结果正确但模型漏读关键字段时，改上下文组织可能更直接。先建立简单基线，再一次改变一个主要机制，才能解释收益来自哪里。

## 4. 上下文容量、消息模板与可靠输入

上下文窗口限制模型一次能够处理的输入与输出范围，具体接口可能分别限制输入、输出与推理预算。工程上应保留系统规则、必要工具定义、当前问题、相关历史和证据，并为输出预留余量。不能用“字符数小于窗口”判断一定可用；工具 Schema、特殊 Token 和非文本输入也可能占用预算。

大窗口解决的是可装入的信息规模，不保证每条信息被正确利用。长文本中的重复、矛盾和不相关内容会增加成本，也可能削弱关键条件的显著性。应做与任务相关的选择、排序和分段，保留来源及待确认状态，不能无差别截断最早消息，使原先约束或工具调用关联丢失。

Chat Template 决定角色和消息边界怎样编码。应用直接构造本地模型输入时，要使用匹配的 tokenizer 与模板；托管 API 则按服务的消息协议提交。模板重复、把工具结果伪装成用户指令、把外部文档当系统规则，都会改变输入含义。外部内容的可信度应由应用来源和权限决定，不能因为进入上下文就提升为控制指令。

## 5. 推理阶段、量化与模型选型

推理常分为 Prefill 与 Decode：前者处理已有输入并建立计算状态，后者逐步生成新 Token。长输入可能增加首 Token 等待和缓存占用，长输出增加连续解码时间。KV cache 复用先前注意力计算，能减少重复工作，但占用内存，且与具体请求、位置和实现条件有关；它不是可长期检索的业务记忆。

量化降低权重或其他张量的表示精度，以减少内存、带宽等资源需求。实际速度由硬件、算子、批量、输入长度和实现决定，低比特不保证任何设备都更快，也可能损失部分任务质量。模型选型需要同时比较准确性、结构化输出、工具调用、上下文、延迟、吞吐和部署条件。

批处理能提高设备利用率，但增加排队；并发请求还会竞争缓存和服务配额。大模型并非每一步都必要，可以在验证后用较小模型做稳定路由或抽取，把复杂判断交给更强模型。模型切换必须核对消息协议、Schema 支持、拒绝行为和输出预算，不能只换一个名称就默认应用兼容。

## 6. 典型问题、解决方案与验证

下表是可复现的工程场景，未声称来自某家公司已公开的事故。

| 表现 | 原因与方案 | 怎样验证 |
| --- | --- | --- |
| 模型自信回答不存在的订单信息 | 下一 Token 预测不保证真实状态；强制使用查询结果并处理无数据 | 准备存在、删除、无权限订单，核对实际数据库与回答 |
| 中文请求在长历史下突然超限 | 字符数和 Token 不等价；按实际 tokenizer 计数并预留输出 | 记录各输入部分 Token，在边界长度检查截断和终止原因 |
| 换本地模型后角色混乱 | 模型与 Chat Template 不匹配；用匹配模板并核对实际输入 | 使用同一多轮工具样例，检查角色边界与结果关联 |
| 微调评测很高，上线明显退化 | 近重复泄漏或真实分布未覆盖；按来源/时间划分保留集 | 测试新来源、长尾与无答案样本，比较训练前后分组指标 |
| 低温度仍反复输出错误结论 | 更确定地生成不等于正确；补证据、校验和拒答规则 | 重复运行有确定答案及证据不足任务，分别评估正确性与稳定性 |
| 量化后内存下降但任务变慢 | 硬件或算子不适配；按实际工作负载选精度和实现 | 比较冷启动、首内容、总延迟、吞吐、峰值内存及质量 |
| 上下文很大却漏掉条件 | 关键信息被噪声与位置影响淹没；筛选并突出条件，保留来源 | 改变证据位置和噪声比例，检查条件覆盖与错误归因 |

**继续阅读：** [Generative AI with Large Language Models](https://www.coursera.org/learn/generative-ai-with-llms)的公开大纲用于核对训练、PEFT、偏好优化和部署范围；其付费学习边界见[课程资料](references.md#paid-curricula)。工具执行见[工具讲义](01_tools_and_structured_output.md)，信息预算见[上下文与记忆](03_memory_and_context.md)。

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
