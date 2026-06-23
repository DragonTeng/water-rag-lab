# 水利知识库 RAG 实战 Demo

这是一个面向求职和学习的水利知识库实战项目，目标是让你亲手跑通“文档入库、知识切分、检索问答、文档生成”的完整链路。

## 问题定义

目标是做一个公开可讲、可练习的水利垂直知识库系统，覆盖这些关键能力：

- 文档 ingestion
- 文本切分
- 检索
- 问答 API
- 文档生成 API
- 基础评估脚本

这个 Demo 适合放在 GitHub 上，也适合你用来补齐 RAG 工程经验。

## 技术选型

- `FastAPI`：提供问答与 ingestion 接口
- `Pydantic`：请求和响应建模
- `uv`：依赖管理与运行
- 轻量自研检索：使用 token overlap + cosine similarity，避免引入重依赖
- 规则化文档生成：基于检索结果生成简报、通知、报告或方案草稿

说明：这里故意没有接外部大模型 API，目的是让 Demo 在本地 10 分钟内可运行，并把重点放在链路表达上。后续你可以替换成真正的 embedding 模型或 LLM API。

## 目录结构

```text
rag-demo/
  app/
    config.py
    main.py
    models.py
    retrieval.py
    service.py
  data/
    source_docs/
  scripts/
    evaluate.py
  tests/
    test_app.py
  LEARNING_GUIDE.md
  pyproject.toml
```

## 运行命令

### 1. 创建虚拟环境

```powershell
uv venv
```

### 2. 安装依赖

```powershell
uv sync
```

### 3. 预构建检索索引

```powershell
uv run python -c "from app.service import run_ingestion; print(run_ingestion())"
```

也可以在服务启动后直接调用 `/ingest` 接口完成索引构建。

### 4. 启动服务

```powershell
uv run uvicorn app.main:app --reload
```

### 5. 导入文档

```powershell
curl -X POST http://127.0.0.1:8000/ingest
```

### 6. 发起问答

```powershell
curl -X POST http://127.0.0.1:8000/ask `
  -H "Content-Type: application/json" `
  -d "{\"question\":\"防汛期间发现管涌后多久内上报？\",\"top_k\":2}"
```

### 7. 生成文档草稿

```powershell
curl -X POST http://127.0.0.1:8000/generate `
  -H "Content-Type: application/json" `
  -d "{\"topic\":\"防汛简报\",\"document_type\":\"briefing\",\"top_k\":5}"
```

### 8. 查看知识库统计

```powershell
curl http://127.0.0.1:8000/stats
```

### 9. 运行评估脚本

```powershell
uv run python scripts/evaluate.py
```

## 样例输入输出

### 输入

```json
{
  "question": "防汛期间发现管涌后多久内上报？",
  "top_k": 2
}
```

### 输出

```json
{
  "answer": "Grounded summary based on indexed documents:\n\n- 河务局应加密堤防、涵闸、泵站和险工险段巡查频次。发现渗水、管涌、裂缝、滑坡等险情后，应在 30 分钟内上报并形成现场记录。",
  "matches": [
    {
      "document": "water_flood_plan.md",
      "chunk_id": "water_flood_plan-1",
      "score": 0.42,
      "content": "..."
    }
  ]
}
```

## 架构图

```mermaid
flowchart LR
  A["水利资料"] --> B["文档切分"]
  B --> C["检索索引"]
  D["用户问题/文档主题"] --> E["检索器"]
  C --> E
  E --> F["引用式问答"]
  E --> G["文档生成"]
  F --> H["FastAPI response"]
  G --> H
```

## 学习路线

按 [LEARNING_GUIDE.md](E:\workspace\incubate-workspace\智能问答\rag-demo\LEARNING_GUIDE.md) 做练习。

当前进入第二阶段：按 [docs/PHASE_2_PROCESS.md](E:\workspace\incubate-workspace\智能问答\rag-demo\docs\PHASE_2_PROCESS.md) 学习 embedding、向量库、rerank 和 LLM 接入的模块替换关系。

公开学习日志见 [docs/LEARNING_JOURNAL_PUBLIC.md](E:\workspace\incubate-workspace\智能问答\rag-demo\docs\LEARNING_JOURNAL_PUBLIC.md)。

发布到 GitHub 前请先阅读 [docs/GITHUB_PUBLISHING_GUIDE.md](E:\workspace\incubate-workspace\智能问答\rag-demo\docs\GITHUB_PUBLISHING_GUIDE.md)。

## 限制与后续优化

- 当前检索仅用轻量 token overlap，不代表生产级召回能力。
- 当前回答和文档生成是基于召回片段的规则化组织，没有接真正的生成模型。
- 后续可补：
  - embedding 模型
  - rerank
  - OpenAI-compatible LLM 接入
  - evaluation dataset 与指标统计
  - 文档增量更新与权限控制
