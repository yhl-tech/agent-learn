# RAG 理论与业界落地：专题导航

完整讲义已拆为八篇，按知识处理、检索、生成、运行、评测和案例阅读。原来的 28 章、9 个行业案例、54 项故障与来源均保留。

| 专题 | 章节 | 独立讲义 |
| --- | --- | --- |
| RAG 基础、解析与知识处理 | 01–05 | [打开讲义](rag/01_foundations_and_ingestion.md) |
| Embedding、索引与检索优化 | 06–11 | [打开讲义](rag/02_embeddings_and_retrieval.md) |
| 证据生成与复杂检索模式 | 12–16 | [打开讲义](rag/03_generation_and_advanced_patterns.md) |
| 知识生命周期、权限与运行系统 | 17–20 | [打开讲义](rag/04_lifecycle_security_and_runtime.md) |
| RAG 评测与可观测性 | 21–22 | [打开讲义](rag/05_evaluation_and_observability.md) |
| 行业案例与故障处理 | 23–24 | [打开讲义](rag/06_industry_cases_and_failures.md) |
| 选型、运维与原型边界 | 25–27 | [打开讲义](rag/07_selection_operations_and_project.md) |
| RAG 来源与术语 | 28–28 | [打开讲义](rag/08_sources_and_glossary.md) |

## 阅读顺序

先读基础与检索，再读生成与运行；用评测定位损失，用案例选择方案。图检索、自适应流程等按真实问题选学。资料核对与原型边界分别见第 28、27 章。

## 章节直达

<a id="rag-01"></a>
[01. RAG 的知识边界与适用条件](rag/01_foundations_and_ingestion.md#rag-01)

<a id="rag-02"></a>
[02. 两条链路、数据契约与一致性](rag/01_foundations_and_ingestion.md#rag-02)

<a id="rag-03"></a>
[03. 解析、OCR、表格与多模态资料](rag/01_foundations_and_ingestion.md#rag-03)

<a id="rag-04"></a>
[04. 分块为什么影响检索与回答](rag/01_foundations_and_ingestion.md#rag-04)

<a id="rag-05"></a>
[05. 父子块、上下文补全与多表示索引](rag/01_foundations_and_ingestion.md#rag-05)

<a id="rag-06"></a>
[06. Embedding、相似度与模型迁移](rag/02_embeddings_and_retrieval.md#rag-06)

<a id="rag-07"></a>
[07. 关键词检索、BM25 与稀疏表示](rag/02_embeddings_and_retrieval.md#rag-07)

<a id="rag-08"></a>
[08. ANN、HNSW、IVF、量化与过滤](rag/02_embeddings_and_retrieval.md#rag-08)

<a id="rag-09"></a>
[09. 混合检索、融合、去重与 MMR](rag/02_embeddings_and_retrieval.md#rag-09)

<a id="rag-10"></a>
[10. 重排与证据选择为什么分开](rag/02_embeddings_and_retrieval.md#rag-10)

<a id="rag-11"></a>
[11. 查询理解、改写、多轮对话与 HyDE](rag/02_embeddings_and_retrieval.md#rag-11)

<a id="rag-12"></a>
[12. 上下文预算、压缩与长文遗漏](rag/03_generation_and_advanced_patterns.md#rag-12)

<a id="rag-13"></a>
[13. 有依据的生成、引用、拒答与置信度](rag/03_generation_and_advanced_patterns.md#rag-13)

<a id="rag-14"></a>
[14. 数值、实时数据与结构化查询](rag/03_generation_and_advanced_patterns.md#rag-14)

<a id="rag-15"></a>
[15. 多跳检索、RAPTOR 与 GraphRAG](rag/03_generation_and_advanced_patterns.md#rag-15)

<a id="rag-16"></a>
[16. Agentic RAG、Self-RAG 与纠正检索](rag/03_generation_and_advanced_patterns.md#rag-16)

<a id="rag-17"></a>
[17. 知识更新、版本发布与彻底删除](rag/04_lifecycle_security_and_runtime.md#rag-17)

<a id="rag-18"></a>
[18. 多租户、ACL、敏感资料与检索注入](rag/04_lifecycle_security_and_runtime.md#rag-18)

<a id="rag-19"></a>
[19. 异步任务、Outbox、幂等与跨存储恢复](rag/04_lifecycle_security_and_runtime.md#rag-19)

<a id="rag-20"></a>
[20. 延迟、吞吐、缓存与成本控制](rag/04_lifecycle_security_and_runtime.md#rag-20)

<a id="rag-21"></a>
[21. 分层评测、指标公式与评分器校准](rag/05_evaluation_and_observability.md#rag-21)

<a id="rag-22"></a>
[22. Trace 与“为什么答错”的定位方法](rag/05_evaluation_and_observability.md#rag-22)

<a id="rag-23"></a>
[23. 真实行业问题的完整处理案例](rag/06_industry_cases_and_failures.md#rag-23)

<a id="rag-24"></a>
[24. 业界常见故障：原因、方案、代价与验证](rag/06_industry_cases_and_failures.md#rag-24)

<a id="rag-25"></a>
[25. 选型、实验顺序与实施优先级](rag/07_selection_operations_and_project.md#rag-25)

<a id="rag-26"></a>
[26. 发布、监测、容量与灾难恢复](rag/07_selection_operations_and_project.md#rag-26)

<a id="rag-27"></a>
[27. 与当前学习仓库和 Mini MaxKB 的关系](rag/07_selection_operations_and_project.md#rag-27)

<a id="rag-28"></a>
[28. 来源、进一步阅读与术语对照](rag/08_sources_and_glossary.md#rag-28)
