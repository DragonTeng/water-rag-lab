from pydantic import BaseModel, Field


# 这个文件只定义接口入参/出参的数据结构。
# 先把数据结构看懂，再去 service.py 看业务流程会轻松很多。


class IngestResponse(BaseModel):
    documents: int
    chunks: int


class DocumentSummary(BaseModel):
    document: str
    chunks: int
    preview: str


class KnowledgeBaseStats(BaseModel):
    documents: int
    chunks: int
    document_summaries: list[DocumentSummary]


class AskRequest(BaseModel):
    question: str = Field(min_length=3, description="User question")
    top_k: int = Field(default=3, ge=1, le=10)


class ChunkMatch(BaseModel):
    # 一条被检索命中的知识片段。真实 RAG 系统里通常也会返回来源、分数和原文片段。
    document: str
    chunk_id: str
    score: float
    content: str


class AskResponse(BaseModel):
    answer: str
    matches: list[ChunkMatch]


class GenerateDocumentRequest(BaseModel):
    # document_type 决定生成材料类型；当前 Demo 只做规则模板，后续可替换成 LLM。
    topic: str = Field(min_length=3, description="Report topic")
    document_type: str = Field(default="briefing", description="briefing, notice, report, or plan")
    top_k: int = Field(default=5, ge=1, le=10)


class GeneratedSection(BaseModel):
    title: str
    content: str


class GeneratedDocumentResponse(BaseModel):
    title: str
    document_type: str
    sections: list[GeneratedSection]
    references: list[ChunkMatch]


class EvaluationItem(BaseModel):
    question: str
    expected_keywords: list[str]


class EvaluationResult(BaseModel):
    question: str
    passed: bool
    answer: str
    matched_keywords: list[str]
