from __future__ import annotations

from .config import SOURCE_DOCS_DIR, VECTOR_STORE_PATH
from .models import (
    AskResponse,
    ChunkMatch,
    DocumentSummary,
    EvaluationItem,
    EvaluationResult,
    GeneratedDocumentResponse,
    GeneratedSection,
    IngestResponse,
    KnowledgeBaseStats,
)
from .retrieval import ingest_documents, load_store, search_chunks, summarize_store


def run_ingestion() -> IngestResponse:
    # 对外暴露的“构建知识库”动作，API 层调用它完成入库。
    documents, chunks = ingest_documents(SOURCE_DOCS_DIR, VECTOR_STORE_PATH)
    return IngestResponse(documents=documents, chunks=chunks)


def get_stats() -> KnowledgeBaseStats:
    # 统计接口不参与问答，只是帮助学习和排查：确认文档是否入库、chunk 数是否合理。
    records = load_store(VECTOR_STORE_PATH)
    summaries = [
        DocumentSummary(
            document=item["document"],
            chunks=item["chunks"],
            preview=item["preview"],
        )
        for item in summarize_store(records)
    ]
    return KnowledgeBaseStats(
        documents=len(summaries),
        chunks=len(records),
        document_summaries=summaries,
    )


def build_answer(question: str, top_k: int = 3) -> AskResponse:
    # 当前回答流程是“检索 + 原文整理”，还没有调用 LLM。
    # 真实 RAG 会在拿到 matches 后，把这些片段作为上下文交给大模型生成答案。
    records = load_store(VECTOR_STORE_PATH)
    matches = search_chunks(question, records, top_k=top_k)
    if not matches:
        return AskResponse(
            answer="I could not find a grounded answer in the indexed documents.",
            matches=[],
        )

    supporting_lines = [record.content for record, _score in matches]
    # 这里故意保留 grounded summary，让你能清楚看到答案来自哪些知识片段。
    answer = (
        "Grounded summary based on indexed documents:\n\n"
        + "\n\n".join(f"- {line.replace(chr(10), ' ')}" for line in supporting_lines)
    )
    return AskResponse(
        answer=answer,
        matches=[
            ChunkMatch(
                document=record.document,
                chunk_id=record.chunk_id,
                score=round(score, 4),
                content=record.content,
            )
            for record, score in matches
        ],
    )


def generate_document(topic: str, document_type: str = "briefing", top_k: int = 5) -> GeneratedDocumentResponse:
    # 文档生成也是先检索，再组织材料。没有检索依据就不应该“凭空写”。
    records = load_store(VECTOR_STORE_PATH)
    matches = search_chunks(topic, records, top_k=top_k)
    references = [
        ChunkMatch(
            document=record.document,
            chunk_id=record.chunk_id,
            score=round(score, 4),
            content=record.content,
        )
        for record, score in matches
    ]
    if not references:
        # 这是一个重要兜底：知识库没有依据时，系统应该提示补资料，而不是编造内容。
        return GeneratedDocumentResponse(
            title=_build_title(topic, document_type),
            document_type=document_type,
            sections=[
                GeneratedSection(title="一、背景", content="当前知识库中没有检索到足够的支撑材料。"),
                GeneratedSection(title="二、建议", content="请先补充相关资料并重新构建知识库索引。"),
            ],
            references=[],
        )

    evidence = [reference.content.replace("\n", " ") for reference in references]
    # 当前是规则模板生成；后续接 LLM 时，可以把 evidence 作为上下文，让模型写正式公文。
    sections = [
        GeneratedSection(
            title="一、背景与依据",
            content=f"围绕“{topic}”，知识库检索到 {len(references)} 条相关资料。主要依据包括：" + "；".join(evidence[:2]),
        ),
        GeneratedSection(
            title="二、关键要点",
            content="；".join(evidence[:3]),
        ),
        GeneratedSection(
            title="三、工作建议",
            content="建议结合现场监测、责任分工、预警处置和资料归档形成闭环，并对关键指标设置定期复核机制。",
        ),
    ]
    return GeneratedDocumentResponse(
        title=_build_title(topic, document_type),
        document_type=document_type,
        sections=sections,
        references=references,
    )


def _document_type_name(document_type: str) -> str:
    # API 用英文枚举，展示标题用中文名称。
    names = {
        "briefing": "简报",
        "notice": "通知",
        "report": "报告",
        "plan": "方案",
    }
    return names.get(document_type, "材料")


def _build_title(topic: str, document_type: str) -> str:
    # 避免“防汛简报简报”这类重复标题。
    type_name = _document_type_name(document_type)
    return topic if topic.endswith(type_name) else f"{topic}{type_name}"


def evaluate(items: list[EvaluationItem]) -> list[EvaluationResult]:
    # 一个最小评估集：用关键词检查答案是否包含期望信息。
    # 真实项目会扩展成准确率、召回率、引用正确性、人工评分等指标。
    results: list[EvaluationResult] = []
    for item in items:
        response = build_answer(item.question)
        matched_keywords = [
            keyword for keyword in item.expected_keywords if keyword.lower() in response.answer.lower()
        ]
        results.append(
            EvaluationResult(
                question=item.question,
                passed=len(matched_keywords) == len(item.expected_keywords),
                answer=response.answer,
                matched_keywords=matched_keywords,
            )
        )
    return results
