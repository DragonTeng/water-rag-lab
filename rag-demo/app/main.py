from fastapi import FastAPI

from .models import (
    AskRequest,
    AskResponse,
    EvaluationItem,
    EvaluationResult,
    GenerateDocumentRequest,
    GeneratedDocumentResponse,
    IngestResponse,
    KnowledgeBaseStats,
)
from .service import build_answer, evaluate, generate_document, get_stats, run_ingestion

app = FastAPI(title="Minimal RAG Demo", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready")
def ready() -> dict[str, str]:
    return {"status": "ready"}


@app.post("/ingest", response_model=IngestResponse)
def ingest() -> IngestResponse:
    # 构建知识库索引：读取 data/source_docs 下的资料，切分后写入 vector_store.json。
    return run_ingestion()


@app.get("/stats", response_model=KnowledgeBaseStats)
def stats() -> KnowledgeBaseStats:
    return get_stats()


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    # 智能问答入口：先检索相关知识片段，再基于片段组织回答。
    return build_answer(request.question, top_k=request.top_k)


@app.post("/generate", response_model=GeneratedDocumentResponse)
def generate(request: GenerateDocumentRequest) -> GeneratedDocumentResponse:
    # 文档生成入口：先按主题检索资料，再把资料组织成简报/报告等结构化内容。
    return generate_document(request.topic, document_type=request.document_type, top_k=request.top_k)


@app.post("/evaluate", response_model=list[EvaluationResult])
def run_evaluate(items: list[EvaluationItem]) -> list[EvaluationResult]:
    return evaluate(items)
