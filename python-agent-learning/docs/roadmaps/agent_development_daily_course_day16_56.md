# Agent 开发线课程导航 · Day 16–56

课程正文已按周和模块拆分。本页负责阅读顺序与跳转，理论、逐日练习和综合验收分别保存，原有 Demo、命令与基线保留。

从 [Day 1–15](agent_development_daily_course_and_code.md) 接着学习；[主学习计划](agent_development_learning_plan.md)、[每日目标](agent_development_daily_goals.md)与[课程对照评审](agent_course_alignment_review.md)提供路线与依据。

## 理论模块与阅读顺序

收费/会员制课程的公开官方大纲用于核对覆盖，原文与当前实现分别判断。各模块采用连贯理论讲解，资料和访问边界见[课程资料](../courses/day16_56/references.md)。

| 时间 | 独立讲义 | 内容 |
| --- | --- | --- |
| Day 16 前 | [模型基础、训练与推理](../courses/day16_56/00_llm_foundations.md) | Token/Attention、SFT/LoRA、偏好优化、模型选型与推理 |
| Day 16–21 | [工具调用与结构化输出](../courses/day16_56/01_tools_and_structured_output.md) | Schema、选择与执行、多调用、抽取、MCP、权限与幂等 |
| Day 22–28 | [Agent 决策、规划与状态](../courses/day16_56/02_agent_control_and_state.md) | ReAct、规划/反思、状态图、Reducer、进展与停止 |
| Day 29–35 | [上下文工程与长期记忆](../courses/day16_56/03_memory_and_context.md) | 预算、摘要、核心/归档记忆、写入、纠正、遗忘与隔离 |
| Day 22–28 后 | [可靠执行、人工介入与恢复](../courses/day16_56/04_reliability_and_human_control.md) | 重试、Outbox、租约/fencing、Checkpoint、批准与取消 |
| Day 36–49 | [可观测性、评测与实验](../courses/day16_56/05_observability_and_evaluation.md) | Trace、组件/轨迹/结果、裁判校准、随机试验与监控 |
| Day 50–56 | [多 Agent 协作、协议与技能](../courses/day16_56/06_multi_agent_and_protocols.md) | 协作结构、任务契约、共享状态、冲突、MCP/A2A/Skills |
| Day 50–56 | [服务运行、流式、性能与交付](../courses/day16_56/07_serving_performance_and_delivery.md) | SSE/WebSocket、重连、会话并发、背压、缓存与发布 |
| Day 35 前后 | [RAG 课程：基础专题与深入阅读](../courses/day16_56/08_rag_course.md) | 入库、检索、生成、生命周期、评测与行业故障 |
| Day 50–56 | [综合任务与分阶段验证](../courses/day16_56/09_integrated_practice.md) | 需求分析助手契约、五阶段验证、真实运行与回放边界 |

## 按周学习

| 周次 | 逐日讲义 | 理论配合 |
| --- | --- | --- |
| 第 3 周 | [Day 16–21](../courses/day16_56/week03_day16_21.md) | 先读对应理论，再运行每天的独立 Demo |
| 第 4 周 | [Day 22–28](../courses/day16_56/week04_day22_28.md) | 先读对应理论，再运行每天的独立 Demo |
| 第 5 周 | [Day 29–35](../courses/day16_56/week05_day29_35.md) | 先读对应理论，再运行每天的独立 Demo |
| 第 6 周 | [Day 36–42](../courses/day16_56/week06_day36_42.md) | 先读对应理论，再运行每天的独立 Demo |
| 第 7 周 | [Day 43–49](../courses/day16_56/week07_day43_49.md) | 先读对应理论，再运行每天的独立 Demo |
| 第 8 周 | [Day 50–56](../courses/day16_56/week08_day50_56.md) | 先读对应理论，再运行每天的独立 Demo |

<a id="theory-supplements"></a>
<a id="interview-supplements"></a>
## 补充专题入口

S01–S09 已移到 [RAG 课程](../courses/day16_56/08_rag_course.md)，并连接[全局 RAG 专题导航](../../../docs/backend/rag_theory_and_production_practice.md)。S10–S12 移到服务运行讲义，S13 移到多 Agent 讲义。

<a id="course-alignment-theory"></a>
## 理论加读入口

<a id="course-t01"></a>
[T01 理论](../courses/day16_56/00_llm_foundations.md#course-t01)

<a id="course-t02"></a>
[T02 理论](../courses/day16_56/02_agent_control_and_state.md#course-t02)

<a id="course-t03"></a>
[T03 理论](../courses/day16_56/02_agent_control_and_state.md#course-t03)

<a id="course-t04"></a>
[T04 理论](../courses/day16_56/04_reliability_and_human_control.md#course-t04)

<a id="course-t05"></a>
[T05 理论](../courses/day16_56/03_memory_and_context.md#course-t05)

<a id="course-t06"></a>
[T06 理论](../courses/day16_56/07_serving_performance_and_delivery.md#course-t06)

<a id="course-integration-labs"></a>
## 综合验收

[打开综合任务与验证](../courses/day16_56/09_integrated_practice.md#course-integration-labs)。新增理论与任务说明不代表真实模型实验已经完成。

## 逐日定位

<a id="week-3"></a>
### 第 3 周

<a id="day-16"></a>
[Day 16](../courses/day16_56/week03_day16_21.md#day-16)
<a id="day-17"></a>
[Day 17](../courses/day16_56/week03_day16_21.md#day-17)
<a id="day-18"></a>
[Day 18](../courses/day16_56/week03_day16_21.md#day-18)
<a id="day-19"></a>
[Day 19](../courses/day16_56/week03_day16_21.md#day-19)
<a id="day-20"></a>
[Day 20](../courses/day16_56/week03_day16_21.md#day-20)
<a id="day-21"></a>
[Day 21](../courses/day16_56/week03_day16_21.md#day-21)

<a id="week-4"></a>
### 第 4 周

<a id="day-22"></a>
[Day 22](../courses/day16_56/week04_day22_28.md#day-22)
<a id="day-23"></a>
[Day 23](../courses/day16_56/week04_day22_28.md#day-23)
<a id="day-24"></a>
[Day 24](../courses/day16_56/week04_day22_28.md#day-24)
<a id="day-25"></a>
[Day 25](../courses/day16_56/week04_day22_28.md#day-25)
<a id="day-26"></a>
[Day 26](../courses/day16_56/week04_day22_28.md#day-26)
<a id="day-27"></a>
[Day 27](../courses/day16_56/week04_day22_28.md#day-27)
<a id="day-28"></a>
[Day 28](../courses/day16_56/week04_day22_28.md#day-28)

<a id="week-5"></a>
### 第 5 周

<a id="day-29"></a>
[Day 29](../courses/day16_56/week05_day29_35.md#day-29)
<a id="day-30"></a>
[Day 30](../courses/day16_56/week05_day29_35.md#day-30)
<a id="day-31"></a>
[Day 31](../courses/day16_56/week05_day29_35.md#day-31)
<a id="day-32"></a>
[Day 32](../courses/day16_56/week05_day29_35.md#day-32)
<a id="day-33"></a>
[Day 33](../courses/day16_56/week05_day29_35.md#day-33)
<a id="day-34"></a>
[Day 34](../courses/day16_56/week05_day29_35.md#day-34)
<a id="day-35"></a>
[Day 35](../courses/day16_56/week05_day29_35.md#day-35)

<a id="week-6"></a>
### 第 6 周

<a id="day-36"></a>
[Day 36](../courses/day16_56/week06_day36_42.md#day-36)
<a id="day-37"></a>
[Day 37](../courses/day16_56/week06_day36_42.md#day-37)
<a id="day-38"></a>
[Day 38](../courses/day16_56/week06_day36_42.md#day-38)
<a id="day-39"></a>
[Day 39](../courses/day16_56/week06_day36_42.md#day-39)
<a id="day-40"></a>
[Day 40](../courses/day16_56/week06_day36_42.md#day-40)
<a id="day-41"></a>
[Day 41](../courses/day16_56/week06_day36_42.md#day-41)
<a id="day-42"></a>
[Day 42](../courses/day16_56/week06_day36_42.md#day-42)

<a id="week-7"></a>
### 第 7 周

<a id="day-43"></a>
[Day 43](../courses/day16_56/week07_day43_49.md#day-43)
<a id="day-44"></a>
[Day 44](../courses/day16_56/week07_day43_49.md#day-44)
<a id="day-45"></a>
[Day 45](../courses/day16_56/week07_day43_49.md#day-45)
<a id="day-46"></a>
[Day 46](../courses/day16_56/week07_day43_49.md#day-46)
<a id="day-47"></a>
[Day 47](../courses/day16_56/week07_day43_49.md#day-47)
<a id="day-48"></a>
[Day 48](../courses/day16_56/week07_day43_49.md#day-48)
<a id="day-49"></a>
[Day 49](../courses/day16_56/week07_day43_49.md#day-49)

<a id="week-8"></a>
### 第 8 周

<a id="day-50"></a>
[Day 50](../courses/day16_56/week08_day50_56.md#day-50)
<a id="day-51"></a>
[Day 51](../courses/day16_56/week08_day50_56.md#day-51)
<a id="day-52"></a>
[Day 52](../courses/day16_56/week08_day50_56.md#day-52)
<a id="day-53"></a>
[Day 53](../courses/day16_56/week08_day50_56.md#day-53)
<a id="day-54"></a>
[Day 54](../courses/day16_56/week08_day50_56.md#day-54)
<a id="day-55"></a>
[Day 55](../courses/day16_56/week08_day50_56.md#day-55)
<a id="day-56"></a>
[Day 56](../courses/day16_56/week08_day50_56.md#day-56)

<a id="project-demo"></a>
[项目演示顺序](../courses/day16_56/week08_day50_56.md#project-demo)

<a id="resume-example"></a>
[项目表达示例](../courses/day16_56/week08_day50_56.md#resume-example)
