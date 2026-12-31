# RAG 来源与术语

本篇是独立理论讲义，说明概念、机制、适用条件、故障原因、方案与验证。新增理论不表示代码已经实现全部能力。

<a id="rag-28"></a>

## 28. 来源、进一步阅读与术语对照

### 原始研究：理解提出了什么

| 来源 | 用途与边界 |
| --- | --- |
| [Retrieval-Augmented Generation](https://arxiv.org/abs/2005.11401) | 参数化生成与非参数化知识结合的原始研究；现代应用链路还包括更多工程机制 |
| [HyDE](https://arxiv.org/abs/2212.10496) | 用假设文档改善检索；假设内容不是答案证据 |
| [Lost in the Middle](https://arxiv.org/abs/2307.03172) | 特定模型/任务中的长上下文位置效应；需要在当前模型复测 |
| [RAPTOR](https://arxiv.org/abs/2401.18059) | 递归聚类和摘要的层次化检索；增加构建与摘要质量要求 |
| [Late Chunking](https://arxiv.org/abs/2409.04701) | 长文本先做 Token 表示、再按块聚合；依赖模型接口与窗口 |
| [Self-RAG](https://arxiv.org/abs/2310.11511) | 训练 reflection tokens 的检索/生成机制；不能等同于提示词自省 |
| [Corrective RAG](https://arxiv.org/abs/2401.15884) | 检索质量评估与纠正方法；外部检索需另外落实授权 |

### 工程实践与软件文档：理解怎样运行

| 来源 | 用途与边界 |
| --- | --- |
| [Anthropic Contextual Retrieval](https://www.anthropic.com/engineering/contextual-retrieval) | 索引背景补全、contextual BM25 与重排的实践；公开实验收益不能直接迁移 |
| [Azure RAG design and evaluation guide](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-solution-design-and-evaluation-guide) | 解析、索引、检索与评估的整体设计；Azure 产品项不是跨平台标准 |
| [Azure vector search filters](https://learn.microsoft.com/en-us/azure/search/vector-search-filters) | HNSW 过滤执行模式与漏召回；预览状态和配置需按版本核对 |
| [pgvector v0.8.1](https://github.com/pgvector/pgvector/tree/v0.8.1) | 精确/近似检索、过滤、iterative scan、顺序与性能；固定版本用于核对机制 |
| [Microsoft GraphRAG documentation](https://microsoft.github.io/graphrag/) | 图构建与 local/global/DRIFT/basic 等搜索；不能当成所有图 RAG 的统一实现 |
| [Ragas metrics](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/) | context、faithfulness、correctness 等指标；定义及 LLM 判分需校准 |
| [DeepLearning.AI Building and Evaluating Advanced RAG](https://corporate.deeplearning.ai/courses/building-evaluating-advanced-rag/information) | Sentence-window、Auto-merging 和 RAG Triad 的课程与实验入口；属于专项教学而非全部生产方案 |
| [LangChain Retrieval](https://docs.langchain.com/oss/python/langchain/retrieval) | 两阶段、自适应和混合架构的实现阅读；框架封装不替代业务契约 |

理论推导、故障分类与案例方案是基于上述机制的应用分析，不表示有统一标准参数或已经取得对应项目实验成绩。实际采用时记录所用软件与模型版本，验证授权范围、数据分布、质量、延迟和成本。

### 术语对照

| 术语 | 含义 | 容易混淆的地方 |
| --- | --- | --- |
| Ingestion | 资料采集、解析与索引处理 | 上传受理不等于处理完成 |
| Chunk / Parent | 检索块与较大阅读范围 | 小块命中不自动授权整个父块 |
| Embedding | 文本的向量表示 | 语义相似不等于事实支持 |
| ANN | 近似最近邻搜索 | 距离顺序正确不表示召回完整 |
| Hybrid / RRF | 多路检索与按排名融合 | 融合不等于正文重排 |
| Reranker | 对有限候选重新判断相关性 | 无法修复候选池缺失 |
| Groundedness / Faithfulness | 陈述是否受到给定证据支持 | 证据本身可能错误或过期 |
| Correctness | 答案对任务与事实是否正确 | 与流畅、相关和有引用不同 |
| Freshness | 数据从更新到被回答使用的时效 | 有更新时间字段不表示及时更新 |
| ACL | 资源访问控制策略 | knowledge_id 本身不是权限证明 |
| Idempotency | 重复执行保持约定效果 | 幂等 ID 不自动阻止旧版本迟到 |
| Outbox | 业务事务内记录待投递事件 | 不保证跨存储 exactly-once |
| RPO / RTO | 允许数据损失范围/恢复时间目标 | 有备份不表示恢复流程已验证 |

## 资料与下一步

[RAG 总导航](../rag_theory_and_production_practice.md) · [来源与术语](08_sources_and_glossary.md)
