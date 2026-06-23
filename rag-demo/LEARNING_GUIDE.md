# 水利知识库实战学习指南

这不是一个“看完就懂”的项目，而是一个“边跑边拆”的训练项目。目标是让你真正熟悉知识库构建、智能问答、文档生成的完整链路。

## 当前学习进度

- 第一阶段：已完成。你已经理解了最小 RAG 骨架：文档入库、chunk 切分、token 检索、问答与文档生成。
- 第二阶段：现在开始。目标是理解真实 RAG 中 embedding、向量库、rerank、LLM 分别替代当前 Demo 的哪一段。

第二阶段请按 [docs/PHASE_2_PROCESS.md](E:\workspace\incubate-workspace\智能问答\rag-demo\docs\PHASE_2_PROCESS.md) 执行。

## 你要掌握的主流程

```mermaid
flowchart LR
  A["原始资料"] --> B["文档解析"]
  B --> C["文本清洗"]
  C --> D["知识切分"]
  D --> E["索引构建"]
  F["用户问题"] --> G["检索"]
  E --> G
  G --> H["答案生成"]
  G --> I["文档生成"]
  H --> J["引用来源"]
  I --> J
```

## 第一课：先跑通链路

### 目标

理解一个最小知识库系统需要哪些模块。

### 命令

```powershell
cd E:\workspace\incubate-workspace\智能问答\rag-demo
uv run python -c "from app.service import run_ingestion; print(run_ingestion())"
uv run pytest
```

### 你要观察什么

- `data/source_docs/` 里的 Markdown 文件就是模拟的水利资料
- `/ingest` 会把资料切成 chunk 并写入 `data/vector_store.json`
- `/ask` 会先检索相关 chunk，再用检索结果组织回答
- `/generate` 会先检索相关 chunk，再生成简报/报告类文档草稿

## 第二课：理解文档入库

先读这两个文件：

- `app/retrieval.py`
- `data/vector_store.json`

重点看三个函数：

- `chunk_markdown`：把长文档拆成小块
- `tokenize`：把文本转成可检索 token
- `ingest_documents`：把文档转成索引记录

### 练习

把 `data/source_docs/water_flood_plan.md` 里新增一段“值班制度”，再重新运行 ingestion，观察 `vector_store.json` 变化。

## 第三课：理解智能问答

先读这两个文件：

- `app/service.py`
- `app/main.py`

重点看：

- `build_answer`
- `/ask`

### 练习问题

```json
{
  "question": "防汛期间发现管涌后应该怎么处理？",
  "top_k": 3
}
```

你要观察：

- 命中了哪些 `matches`
- 分数最高的 chunk 是否真的相关
- 回答有没有引用到正确依据

## 第四课：理解文档生成

重点看：

- `GenerateDocumentRequest`
- `generate_document`
- `/generate`

### 练习请求

```json
{
  "topic": "防汛简报",
  "document_type": "briefing",
  "top_k": 5
}
```

你要观察：

- 生成内容是否来自检索结果
- 哪些部分像“模板”
- 哪些部分来自知识库依据
- 如果检索结果不准，生成文档会怎样偏

## 第五课：你要能讲出来的项目话术

等你把上面四课跑完，你应该能这样讲：

> 我做了一个水利垂直知识库训练项目，覆盖资料入库、知识切分、检索问答和简报生成。第一版先用轻量 token 检索把链路跑通，重点理解 RAG 工程结构；后续可以替换成 embedding、向量库、rerank 和真实大模型。

## 下一阶段升级路线

### V1：当前版本

- Markdown 文档入库
- 规则切分
- token 检索
- 引用式问答
- 简报生成

### V2：第二阶段目标

- 使用 embedding 模型
- 接入向量数据库或本地向量索引
- 对比 token 检索和 embedding 检索效果
- 增加 rerank
- 接入真实 LLM

### V3：可写进简历

- 支持 PDF / Word 解析
- 增量入库
- 权限控制
- 问答评估集
- 响应时间统计
- 文档生成模板管理

## 本周任务

1. 跑通 `/ingest`、`/ask`、`/generate`
2. 手动新增 1 份水利资料
3. 设计 5 个问题测试问答效果
4. 修改一次 `chunk_markdown` 的 `max_chars`，观察召回变化
5. 写一段 2 分钟项目介绍

## 第二阶段本周任务

1. 画出当前 Demo 和真实 RAG 的模块替换关系
2. 能解释 embedding 和 token 检索的区别
3. 新增一组“语义相近但字面不重合”的测试问题
4. 记录当前 token 检索失败的案例
5. 准备把 `tokenize(chunk)` 替换为 `embed(chunk)` 的代码改造方案
