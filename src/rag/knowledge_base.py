"""Local, dependency-light knowledge base and hybrid retrieval.

The retriever deliberately has a lexical fallback, so the application remains
useful before the optional sentence-transformers/Chroma stack is installed.
"""
from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from src.config import PROJECT_ROOT

TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9+/#.-]*")


@dataclass(frozen=True)
class Chunk:
    id: str
    text: str
    source: str
    title: str
    section: str
    license: str = "project-curated"
    version: str = "kb_v1"


def _tokens(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_RE.findall(text)]


def _chunk_markdown(path: Path, source: str) -> list[Chunk]:
    text = path.read_text(encoding="utf-8")
    sections = re.split(r"(?m)^#{1,3}\s+", text)
    headings = re.findall(r"(?m)^#{1,3}\s+(.+)$", text)
    chunks: list[Chunk] = []
    for index, body in enumerate(sections):
        body = body.strip()
        if not body:
            continue
        title = headings[index - 1].strip() if index and index - 1 < len(headings) else path.stem
        for part_index, part in enumerate(re.findall(r".{1,900}(?:\n|$)", body, flags=re.S)):
            part = part.strip()
            if len(part) < 40:
                continue
            digest = hashlib.sha1(f"{path}:{index}:{part_index}:{part}".encode()).hexdigest()[:12]
            chunks.append(Chunk(f"{source}-{digest}", part, source, path.stem, title))
    return chunks


def load_default_knowledge_base() -> list[Chunk]:
    """Load curated project guidance and the taxonomy as retrievable evidence."""
    chunks: list[Chunk] = []
    kb_dir = PROJECT_ROOT / "data" / "knowledge_base"
    if kb_dir.exists():
        for path in sorted(kb_dir.glob("*.md")):
            chunks.extend(_chunk_markdown(path, "article"))

    taxonomy = PROJECT_ROOT / "data" / "taxonomy" / "skill_taxonomy.yaml"
    if taxonomy.exists():
        raw = taxonomy.read_text(encoding="utf-8")
        for index, block in enumerate(re.split(r"\n(?=- )", raw)):
            if "skill" not in block.lower() or len(block.strip()) < 40:
                continue
            digest = hashlib.sha1(block.encode()).hexdigest()[:12]
            chunks.append(Chunk(f"taxonomy-{digest}", block.strip(), "taxonomy", "Skill taxonomy", f"node-{index}"))
    return chunks


class HybridRetriever:
    """BM25-style lexical ranking plus an optional dense score.

    Reciprocal-rank fusion means both signals are bounded and no fragile score
    calibration is needed for a small local knowledge base.
    """

    def __init__(self, chunks: list[Chunk] | None = None):
        self.chunks = chunks if chunks is not None else load_default_knowledge_base()
        self._documents = [_tokens(chunk.text) for chunk in self.chunks]
        self._df = Counter(token for doc in self._documents for token in set(doc))
        self._avg_len = sum(map(len, self._documents)) / max(1, len(self._documents))

    def _bm25(self, query: str) -> list[float]:
        query_tokens = _tokens(query)
        total = max(1, len(self._documents))
        scores: list[float] = []
        for document in self._documents:
            frequencies = Counter(document)
            score = 0.0
            for token in query_tokens:
                if not frequencies[token]:
                    continue
                idf = math.log(1 + (total - self._df[token] + 0.5) / (self._df[token] + 0.5))
                denom = frequencies[token] + 1.5 * (1 - 0.75 + 0.75 * len(document) / self._avg_len)
                score += idf * frequencies[token] * 2.5 / denom
            scores.append(score)
        return scores

    def search(self, query: str, limit: int = 4) -> list[Chunk]:
        if not query.strip() or not self.chunks:
            return []
        lexical = self._bm25(query)
        ranked = sorted(range(len(self.chunks)), key=lambda i: lexical[i], reverse=True)
        # RRF uses a lexical ranking now; the API remains stable when a dense
        # backend is enabled later.
        fused = {index: 1 / (60 + rank) for rank, index in enumerate(ranked, start=1)}
        return [self.chunks[index] for index in sorted(fused, key=fused.get, reverse=True)[:limit] if lexical[index] > 0]


def format_context(chunks: list[Chunk]) -> str:
    return "\n\n".join(f"[{i}] {chunk.text}" for i, chunk in enumerate(chunks, start=1))
