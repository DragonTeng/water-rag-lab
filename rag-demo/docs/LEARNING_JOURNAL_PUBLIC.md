# RAG 学习日志（公开版）

这份日志用于记录本项目从“最小知识库 Demo”逐步演进到“水利领域 RAG 实战项目”的学习过程。内容已做脱敏处理，适合放到公开 GitHub 仓库。

## 阶段 0：学习目标

最初的目标不是直接做一个复杂系统，而是补齐 RAG 工程化的真实理解：

- 知识库如何构建
- 文档如何切分成 chunk
- 检索分数如何产生
- `/ask` 和 `/generate` 在 RAG 中分别承担什么角色
- token 检索、embedding、向量库、rerank、LLM 之间如何衔接

## 阶段 1：最小可运行 Demo

第一版先实现一个不依赖外部模型的最小系统。

核心能力：

- 使用 FastAPI 暴露接口
- 从 `data/source_docs` 读取 Markdown 文档
- 将文档切分为 chunk
- 使用 token overlap + cosine similarity 做轻量检索
- `/ask` 返回基于命中文档片段的引用式回答
- `/generate` 基于命中文档片段生成简报/报告草稿
- `/evaluate` 用关键词做最小评估

这个阶段的重点是理解 RAG 的工程骨架，而不是追求模型效果。

## 阶段 2：水利领域样例

为了让项目更贴近真实业务场景，加入了水利领域样例资料：

- 防汛应急预案
- 水利工程验收资料管理
- 水利监测周报编写规范
- 防汛值班制度

通过这些资料，可以测试：

- 防汛险情问答
- 资料归档问答
- 监测周报结构问答
- 防汛简报生成

## 阶段 3：理解检索分数

学习过程中明确了当前 Demo 的评分逻辑：

```text
用户问题 -> tokenize(question)
文档 chunk -> tokenize(chunk)
问题 tokens 和 chunk tokens -> cosine_similarity
按 score 排序 -> 返回 top_k
```

其中 `round(score, 4)` 只是把分数保留 4 位小数，不是随机生成分数。

当前评分的本质是字面 token 重合度，不是语义理解。

## 阶段 4：中文检索优化

中文不像英文有天然空格，因此不能只按单词切分。

当前 Demo 使用：

- 中文单字 token
- 中文双字 bigram

例如：

```text
防汛期间 -> 防 / 汛 / 期 / 间 / 防汛 / 汛期 / 期间
管涌上报 -> 管 / 涌 / 上 / 报 / 管涌 / 涌上 / 上报
```

这样可以提升“管涌”“上报”“周报”等中文关键词的召回效果。

## 阶段 5：区分当前 Demo 和真实 RAG

当前 Demo：

```text
document -> chunk -> tokenize -> JSON store -> token similarity -> rule-based answer
```

真实 RAG：

```text
document -> chunk -> embedding -> vector database -> retrieval/rerank -> prompt -> LLM answer
```

关键替换关系：

| 当前 Demo | 真实 RAG |
| --- | --- |
| `tokenize(chunk)` | `embedding_model.encode(chunk)` |
| `vector_store.json` | Milvus / pgvector / Elasticsearch / Qdrant |
| token cosine similarity | vector similarity / BM25 / hybrid search |
| rule-based answer | Prompt + LLM generation |
| rule-based document generation | Retrieved context + template + LLM |

## 阶段 6：第二阶段学习重点

第二阶段的学习目标是理解：

- embedding 如何替代 token 表示
- 向量库如何替代本地 JSON
- rerank 为什么能提升召回质量
- LLM 如何基于检索结果生成回答和文档
- 如何设计 Prompt，避免模型编造

对应过程文档：

- `docs/PHASE_2_PROCESS.md`

## 当前项目边界

当前版本还没有实现：

- 真实 embedding 模型
- 真实向量数据库
- rerank 模型
- LLM API 调用
- PDF / Word / PPT 解析
- 权限控制
- 增量入库

这些是后续迭代方向。

## 面试表达版本

可以这样介绍这个项目：

> 我做了一个水利领域 RAG 学习项目，第一版先用 FastAPI 跑通知识库工程链路，包括资料入库、chunk 切分、轻量 token 检索、引用式问答和简报生成。这个版本没有直接接大模型，而是先把检索和生成的责任边界拆清楚。第二阶段我重点学习真实 RAG 的替换点：用 embedding 替代 token 表示，用向量库替代本地 JSON，用 rerank 提升候选片段质量，再把检索结果作为上下文交给 LLM 完成问答和文档生成。

## 持续更新计划

- Phase 2：实现 embedding 检索原型
- Phase 3：接入本地向量索引或向量数据库
- Phase 4：加入 LLM 生成
- Phase 5：支持 PDF / Word 解析
- Phase 6：补充评估集、权限控制和增量入库
