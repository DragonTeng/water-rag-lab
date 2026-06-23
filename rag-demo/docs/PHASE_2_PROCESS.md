# 第二阶段学习过程：Embedding、向量库、Rerank、LLM 接入

## 学习目标

第二阶段不是马上堆技术，而是搞清楚真实 RAG 如何从当前 Demo 演进出来。

你需要能回答：

- 当前 `tokenize(chunk)` 未来会被什么替代？
- 当前 `vector_store.json` 未来会被什么替代？
- 当前 `cosine_similarity(query_tokens, chunk_tokens)` 未来怎么变？
- 当前 `build_answer` 和 `generate_document` 未来哪部分交给 LLM？
- 为什么有了向量检索后，仍然可能需要 rerank？

## 当前 Demo 与真实 RAG 的模块替换关系

| 当前 Demo | 作用 | 真实项目替代方案 |
| --- | --- | --- |
| `source_docs/*.md` | 模拟原始资料 | PDF、Word、PPT、网页、数据库记录 |
| `chunk_markdown` | 文档切分 | 按标题、段落、页码、语义边界切分 |
| `tokenize(chunk)` | 生成可检索表示 | `embedding_model.encode(chunk)` |
| `vector_store.json` | 本地索引存储 | Milvus、pgvector、Elasticsearch、Qdrant |
| `cosine_similarity(tokens)` | 轻量相关性评分 | 向量相似度、BM25、混合检索 |
| `search_chunks` | 返回 top_k | 向量库召回 + rerank 重排 |
| `build_answer` 规则拼接 | 引用式回答 | Prompt + LLM 生成 |
| `generate_document` 规则模板 | 文档草稿 | 检索资料 + 模板 + LLM 生成 |

## 核心概念

### 1. Token 检索

当前 Demo 的检索逻辑是：问题和 chunk 的字词重合越多，分数越高。

优点：

- 简单、可解释
- 不依赖模型
- 容易观察每一步

缺点：

- 不理解语义
- 同义词召回弱
- 问法变化后容易漏召回

### 2. Embedding 检索

Embedding 会把文本变成语义向量。

例如：

```text
“管涌多久上报”
“发现险情后的上报时限”
```

这两句话字面重合不多，但语义接近。embedding 检索应该能把它们映射到相近向量。

### 3. 向量库

向量库负责保存 chunk 的 embedding，并支持快速相似度查询。

真实流程：

```text
文档 chunk
-> embedding_model.encode(chunk)
-> 写入向量库

用户问题
-> embedding_model.encode(question)
-> 向量库 top_k 检索
-> 返回相关 chunk
```

### 4. Rerank

向量检索通常是粗召回，速度快但可能混入噪声。rerank 会对候选 chunk 再判断一次相关性。

常见流程：

```text
向量库召回 top_50
-> rerank 模型重排
-> 取 top_5
-> 交给 LLM
```

### 5. LLM 生成

LLM 不应该凭空回答，而应该基于检索到的资料生成。

真实 `/ask`：

```text
question
-> retrieve top_k chunks
-> build prompt
-> LLM answer with citations
```

真实 `/generate`：

```text
topic + document_type
-> retrieve top_k chunks
-> build document prompt
-> LLM generate briefing/report/notice
```

## 本阶段练习

### 练习 1：找出 token 检索失败案例

新增 3 个问题，要求这些问题和文档语义相关，但字面重合少。

例子：

```text
发现险情之后，基层单位需要多快反馈？
```

它和文档里的“发现渗水、管涌、裂缝、滑坡等险情后，应在 30 分钟内上报”语义相关，但字面不完全一致。

记录：

- 问题
- 当前 top_k 命中文档
- 是否命中正确 chunk
- 为什么失败或成功

### 练习 2：画出 embedding 改造点

在纸上或文档里画出这个替换关系：

```text
tokenize(chunk)
-> embed(chunk)

tokens
-> embedding vector

vector_store.json
-> vector database

cosine_similarity(query_tokens, chunk_tokens)
-> vector similarity(query_vector, chunk_vector)
```

### 练习 3：设计真实 RAG 数据结构

真实 chunk 记录至少应包含：

```json
{
  "chunk_id": "water_flood_plan-1",
  "document": "water_flood_plan.md",
  "content": "原文片段",
  "embedding": [0.12, -0.03, 0.88],
  "metadata": {
    "domain": "防汛",
    "source_type": "policy",
    "page": 1
  }
}
```

你要能解释：

- `content` 给谁用
- `embedding` 给谁用
- `metadata` 给谁用

### 练习 4：设计 Prompt

为 `/ask` 设计一个 Prompt 模板：

```text
你是水利行业知识库助手。
请只基于【参考资料】回答用户问题。
如果资料不足，请说明无法确认，不要编造。

【用户问题】
{question}

【参考资料】
{chunks}

【回答要求】
1. 先给结论
2. 给出依据
3. 标明引用来源
```

为 `/generate` 设计一个 Prompt 模板：

```text
你是水利局公文辅助写作助手。
请基于【参考资料】生成一份{document_type}。

【主题】
{topic}

【参考资料】
{chunks}

【结构要求】
一、背景
二、主要情况
三、风险研判
四、工作建议
```

## 验收标准

完成第二阶段后，你应该能做到：

- 用自己的话解释 token 检索和 embedding 检索的区别
- 指出当前代码中哪几处会被 embedding、向量库、LLM 替换
- 说明为什么向量检索后还可能需要 rerank
- 说清楚 `/ask` 和 `/generate` 在真实 RAG 中的完整链路
- 能写出一段面试项目介绍，说明当前 Demo 的限制和下一步升级方案

## 第二阶段面试表达

可以这样说：

> 第一版我先用 token 检索跑通水利知识库的完整工程链路，包括文档入库、chunk 切分、检索问答和简报生成。第二阶段我重点拆解真实 RAG 的替换点：用 embedding 替代 token 表示，用向量库替代本地 JSON，用 rerank 提升召回质量，再把检索结果作为上下文交给 LLM 完成问答和文档生成。这样我能清楚区分 Demo 骨架和生产级 RAG 的差异。
