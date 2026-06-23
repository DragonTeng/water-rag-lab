from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass, asdict
from pathlib import Path


# 这个 Demo 不接 embedding 模型，所以先用“词/字重合度”做轻量检索。
# 英文按单词切，中文先按单字切，再额外生成双字短语，提升“管涌/上报/周报”这类词的召回。
TOKEN_RE = re.compile(r"[A-Za-z0-9]+|[\u4e00-\u9fff]")


@dataclass
class ChunkRecord:
    # 知识库索引里的最小记录：来源文档、chunk id、原文内容、可检索 token。
    document: str
    chunk_id: str
    content: str
    tokens: list[str]


def tokenize(text: str) -> list[str]:
    # 真实项目常用 embedding 或分词器；这里故意保留简单实现，方便观察检索原理。
    raw_tokens = [token.lower() for token in TOKEN_RE.findall(text)]
    tokens: list[str] = []
    chinese_buffer: list[str] = []
    for token in raw_tokens:
        if re.fullmatch(r"[\u4e00-\u9fff]", token):
            # 中文没有天然空格，先保留单字 token，保证问题和文档至少能有基础重合。
            chinese_buffer.append(token)
            tokens.append(token)
            continue
        tokens.append(token)
        if chinese_buffer:
            # 遇到英文/数字时，说明一段连续中文结束了，补充中文 bigram。
            tokens.extend(_chinese_bigrams(chinese_buffer))
            chinese_buffer = []
    if chinese_buffer:
        tokens.extend(_chinese_bigrams(chinese_buffer))
    return tokens


def _chinese_bigrams(chars: list[str]) -> list[str]:
    # 把“防汛期间”变成“防汛/汛期/期间”，比只用单字更接近中文关键词检索。
    return ["".join(chars[index : index + 2]) for index in range(len(chars) - 1)]


def chunk_markdown(text: str, max_chars: int = 420) -> list[str]:
    # chunk 是 RAG 的核心概念：文档太长不能直接检索/塞给模型，需要切成较小知识片段。
    # max_chars 越小，召回更精细但上下文更碎；越大，上下文完整但可能引入噪声。
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0
    for line in lines:
        if current and current_len + len(line) > max_chars:
            chunks.append("\n".join(current))
            current = []
            current_len = 0
        current.append(line)
        current_len += len(line)
    if current:
        chunks.append("\n".join(current))
    return chunks


def ingest_documents(source_dir: Path, output_path: Path) -> tuple[int, int]:
    # 入库流程：读取文档 -> 切 chunk -> 生成 tokens -> 保存索引。
    # 当前只读取 Markdown；后续接 PDF/Word 时，前面会多一步“文件解析成文本”。
    records: list[dict] = []
    doc_count = 0
    chunk_count = 0
    for path in sorted(source_dir.glob("*.md")):
        doc_count += 1
        text = path.read_text(encoding="utf-8")
        for index, chunk in enumerate(chunk_markdown(text), start=1):
            record = ChunkRecord(
                document=path.name,
                chunk_id=f"{path.stem}-{index}",
                content=chunk,
                # 这里的 tokens 就是轻量版“向量表示”。真实系统通常会换成 embedding 向量。
                tokens=tokenize(chunk),
            )
            records.append(asdict(record))
            chunk_count += 1
    output_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    return doc_count, chunk_count


def load_store(output_path: Path) -> list[ChunkRecord]:
    # 把磁盘上的索引读回内存。生产系统一般会放在 Elasticsearch、Milvus、pgvector 等存储里。
    if not output_path.exists():
        return []
    raw_records = json.loads(output_path.read_text(encoding="utf-8"))
    return [ChunkRecord(**record) for record in raw_records]


def cosine_similarity(query_tokens: list[str], chunk_tokens: list[str]) -> float:
    # 用余弦相似度衡量“问题 token”和“chunk token”的重合程度。
    # 这不是语义理解，只是一个可解释、容易学习的检索打分方法。
    if not query_tokens or not chunk_tokens:
        return 0.0
    query_counts = Counter(query_tokens)
    chunk_counts = Counter(chunk_tokens)
    shared = set(query_counts) & set(chunk_counts)
    numerator = sum(query_counts[token] * chunk_counts[token] for token in shared)
    query_norm = math.sqrt(sum(value * value for value in query_counts.values()))
    chunk_norm = math.sqrt(sum(value * value for value in chunk_counts.values()))
    denominator = query_norm * chunk_norm
    return numerator / denominator if denominator else 0.0


def search_chunks(question: str, records: list[ChunkRecord], top_k: int = 3) -> list[tuple[ChunkRecord, float]]:
    # 检索流程：问题 token 化 -> 每个 chunk 打分 -> 按分数排序 -> 返回 top_k。
    query_tokens = tokenize(question)
    scored = [(record, cosine_similarity(query_tokens, record.tokens)) for record in records]
    ranked = sorted(scored, key=lambda item: item[1], reverse=True)
    return [(record, score) for record, score in ranked[:top_k] if score > 0]


def summarize_store(records: list[ChunkRecord]) -> list[dict]:
    # 给 /stats 接口使用，帮助你观察当前知识库里有哪些文档、切出了多少片段。
    summaries: dict[str, dict] = {}
    for record in records:
        summary = summaries.setdefault(
            record.document,
            {"document": record.document, "chunks": 0, "preview": record.content[:160]},
        )
        summary["chunks"] += 1
    return sorted(summaries.values(), key=lambda item: item["document"])
