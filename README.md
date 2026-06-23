# Water RAG Lab

这是一个面向学习和作品展示的水利领域 RAG 实战项目，用来持续记录从最小知识库 Demo 到真实 RAG 工程化能力的演进过程。

## 项目目标

- 跑通知识库构建、chunk 切分、检索问答、文档生成的完整链路
- 从 token 检索逐步升级到 embedding、向量库、rerank 和 LLM 生成
- 沉淀可公开展示的学习日志、过程文档和测试案例

## 目录说明

- `rag-demo/`：FastAPI 水利知识库 RAG Demo
- `rag-demo/docs/`：公开学习日志、阶段过程文档、GitHub 发布指南
- `rag-demo/data/source_docs/`：脱敏后的水利领域样例资料
- `rag-demo/tests/`：接口与检索流程测试

## 学习路线

1. 第一阶段：跑通 token 检索版 RAG 骨架
2. 第二阶段：理解 embedding、向量库、rerank、LLM 的模块替换关系
3. 后续阶段：接入真实 embedding、向量库、LLM、PDF/Word 解析与评估体系

详细路线见：

- [rag-demo/LEARNING_GUIDE.md](rag-demo/LEARNING_GUIDE.md)
- [rag-demo/docs/PHASE_2_PROCESS.md](rag-demo/docs/PHASE_2_PROCESS.md)
- [rag-demo/docs/LEARNING_JOURNAL_PUBLIC.md](rag-demo/docs/LEARNING_JOURNAL_PUBLIC.md)

## 运行方式

```powershell
cd rag-demo
uv sync
uv run python -c "from app.service import run_ingestion; print(run_ingestion())"
uv run pytest
uv run uvicorn app.main:app --reload
```

启动后访问：

```text
http://127.0.0.1:8000/docs
```

## 隐私说明

本仓库只保留可公开的代码、样例资料和脱敏学习日志。个人简历、求职材料、原始会话、联系方式和非公开项目细节不纳入版本管理。
