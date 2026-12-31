# 课程资料与参考边界

## 理论资料与学习方式

正文以主学习计划登记的教程、官方文档和论文为基础，按概念、机制、适用条件和取舍展开。每节末尾的「理论阅读」提供继续学习的入口；主题覆盖参考 [C1]–[C10] 的公开官方大纲，实践完成情况以真实运行证据判断。[I1]、[I2]仅作为历史补充选读。先理解模型、工具、循环和上下文，再学习检索、评估与运行系统。

| 编号 | 来源 | 用于核对的内容 |
| --- | --- | --- |
| [C1] | Hello-Agents 官方课程 | 模型、范式、记忆/RAG、上下文与综合项目 |
| [C2] | Hugging Face Agents Course | 模型消息、工具、反馈、框架与最终任务 |
| [C3] | LangChain Academy Introduction to LangGraph | 状态/Reducer、人工介入、流式、记忆与部署 |
| [C4] | DeepLearning.AI AI Agents in LangGraph | 手写 Agent、框架重建、持久化与综合助手 |
| [C5] | DeepLearning.AI Building and Evaluating Advanced RAG | Sentence-window、Auto-merging、RAG Triad 与实验 |
| [C6] | DeepLearning.AI / AWS Generative AI with Large Language Models | 模型原理、训练、SFT/PEFT、RLHF 与部署 |
| [C7] | DeepLearning.AI Function Calling and Data Extraction with LLMs | 函数定义、多调用、OpenAPI 与结构化抽取 |
| [C8] | DeepLearning.AI Evaluating AI Agents | Router、技能、轨迹、Trace、裁判与线上监控 |
| [C9] | DeepLearning.AI LLMs as Operating Systems: Agent Memory | Core/Archival Memory、编辑与共享记忆块 |
| [C10] | DeepLearning.AI Multi AI Agent Systems with crewAI | 角色、工具、记忆、协作结构与业务案例 |
| [I1] | 小林面试笔记：大模型面试题，页面标注 2026-09-06 | Agent、RAG、工具调用、记忆、工程与项目追问 |
| [I2] | 2026 年 AI Agent 开发面试题整理，博客园 | RAG 失效、工作流取舍、评测与项目表达 |
| [H7] | Hello-Agents 第 7 章，已登记在主学习计划 | 框架分层、工具与执行 |
| [H8] | Hello-Agents 第 8 章，已登记在主学习计划 | 记忆、检索、嵌入与存储 |
| [H9] | Hello-Agents 第 9 章，已登记在原理讲义 | 上下文组织与压缩 |
| [O1] | OpenAI Function Calling | 工具定义、请求、执行与结果回传；具体支持看实际模型 |
| [O2] | Anthropic Building effective agents | Workflow、Agent、模式、复杂度与人工检查点 |
| [O3] | Anthropic Effective context engineering for AI agents，2025-09-29 | 上下文预算、压缩、卸载与子 Agent |
| [O4] | LangGraph Persistence | Checkpointer、Store、线程与状态恢复 |
| [O5] | LangGraph Durable execution | 恢复、确定性、幂等与外部副作用 |
| [O6] | Anthropic Demystifying evals for AI agents，2026-01-09 | Task、Trial、Grader、Outcome、回归与稳定性 |
| [O7] | MCP 官方 Architecture overview | Host / Client / Server、能力与传输 |
| [O8] | LangChain Retrieval | 检索构建、2-step、Agentic 与其他 RAG 架构 |
| [O9] | Agent Skills 官方 What are skills? | 技能结构、元数据与渐进式加载 |
| [P1] | ReAct 原论文 | 推理、行动与观察的迭代机制 |
| [P2] | RAG 原论文 | 参数化与非参数化知识的结合 |

**学习方式：** 每天先说明该机制解决什么问题，再画出输入、处理、输出及依赖，使用正文案例推演一次成功和一次失败。随后运行当天 Demo，对照实际记录检查理论中哪些机制已经体现，哪些还需要扩展。遇到不理解的环节，沿「理论阅读」查看相应原文，并把结论与证据记入学习笔记。

<a id="paid-curricula"></a>
## 收费与会员制课程：公开大纲对照

核对日期：2026-12-23。本轮读取的是下表链接中的公开官方课程介绍、学习目标与目录，未登录观看付费视频，也未读取受限作业。Coursera 的证书及部分学习方式涉及收费；DeepLearning.AI 的 PRO 练习、评分、证书等访问权限按其当前政策执行，部分视频可能公开或免费开放。因此“参考收费课程”表示参考这些课程体系的公开大纲，不表示所有视频均收费或已审核全部付费内容。

| 官方课程 | 公开页面用于核对的范围 | 本仓库的对应讲义与补充 |
| --- | --- | --- |
| [Generative AI with Large Language Models][C6] | Transformer、模型生命周期、SFT/PEFT、偏好优化与部署 | [模型基础](00_llm_foundations.md)：补上 Token/Attention、LoRA、RLHF/DPO、选型与推理限制；完整预训练实作属后续专项 |
| [Function Calling and Data Extraction with LLMs][C7] | 函数定义、多个/并行/嵌套调用、OpenAPI 与数据抽取 | [工具与输出](01_tools_and_structured_output.md)：补上分层校验、调用关联、流式、权限、幂等与未知字段 |
| [AI Agents in LangGraph][C4] | 手写 Agent、图组件、搜索、持久化/流式、人工介入与综合助手 | [决策与状态](02_agent_control_and_state.md)、[可靠执行](04_reliability_and_human_control.md)：补上进展、Reducer、租约与恢复边界 |
| [LLMs as Operating Systems: Agent Memory][C9] | 核心/归档记忆、编辑记忆、共享块与多 Agent 记忆 | [上下文与记忆](03_memory_and_context.md)：补上写入来源、纠正、过期、删除、版本与主体隔离 |
| [Evaluating AI Agents][C8] | Router/技能/轨迹评测、Trace、模型裁判、人工反馈、实验与监控 | [评测与实验](05_observability_and_evaluation.md)：补上 Outcome、数据隔离、裁判校准、随机稳定性与配对对照 |
| [Multi AI Agent Systems with crewAI][C10] | 角色、工具、记忆，顺序/并行/层级协作和多个业务案例 | [协作与协议](06_multi_agent_and_protocols.md)：补上任务契约、共享状态、冲突、预算与单 Agent 对照 |
| [Building and Evaluating Advanced RAG][C5] | Advanced RAG、Sentence-window、Auto-merging 与 RAG Triad | [RAG 课程](08_rag_course.md)与[全局专题](../../../../docs/backend/rag_theory_and_production_practice.md)：扩展至完整数据链路、行业问题、生命周期和评测 |

这些专项课程的目录用于检查核心主题是否缺失；正文中的典型故障、方案和验证是结合官方技术文档形成的工程讲解，不声称每项都出自某节付费课。框架示例和课程收益不能自动推广到所有业务，具体 API 与支持能力以当前版本和真实实验为准。

## 阅读与实作的对应关系

[课程总导航](../../roadmaps/agent_development_daily_course_day16_56.md)按十个模块安排理论，六篇周讲义保留 Day 16–56 的独立 Demo。先读对应模块，理解状态和信息怎样变化，再运行当天练习；遇到真实系统问题时，沿模块故障表选择验证场景。

[综合任务](09_integrated_practice.md)把模型、工具、RAG、记忆、恢复、流式和评测接成一个需求分析助手。规则练习、Mock、fixture 回放和真实集成分别记录证据，理论覆盖与代码实现分别验收。当前固定 Demo 和原始基线的能力范围不因增加课程资料而改变。

[C1]: https://github.com/datawhalechina/hello-agents
[C2]: https://huggingface.co/learn/agents-course/unit0/introduction
[C3]: https://academy.langchain.com/courses/intro-to-langgraph
[C4]: https://corporate.deeplearning.ai/courses/ai-agents-in-langgraph/information
[C5]: https://corporate.deeplearning.ai/courses/building-evaluating-advanced-rag/information
[C6]: https://www.coursera.org/learn/generative-ai-with-llms
[C7]: https://corporate.deeplearning.ai/courses/function-calling-and-data-extraction-with-llms/information
[C8]: https://corporate.deeplearning.ai/courses/evaluating-ai-agents/information
[C9]: https://corporate.deeplearning.ai/courses/llms-as-operating-systems-agent-memory/information
[C10]: https://corporate.deeplearning.ai/courses/multi-ai-agent-systems-with-crewai/information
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
