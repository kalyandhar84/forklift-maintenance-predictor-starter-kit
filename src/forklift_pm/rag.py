from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Iterable

TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9_]+")


@dataclass
class RagResult:
    source: str
    score: float
    snippet: str


def tokenize(text: str) -> set[str]:
    return {token.lower() for token in TOKEN_PATTERN.findall(text) if len(token) > 2}


def load_documents(kb_dir: str | Path) -> list[tuple[str, str]]:
    base = Path(kb_dir)
    docs = []
    for path in sorted(base.glob("*.md")):
        docs.append((path.name, path.read_text(encoding="utf-8")))
    return docs


def chunk_text(text: str, size: int = 900) -> list[str]:
    paragraphs = [part.strip() for part in text.split("\n\n") if part.strip()]
    chunks = []
    current = ""
    for paragraph in paragraphs:
        if len(current) + len(paragraph) > size and current:
            chunks.append(current)
            current = paragraph
        else:
            current = f"{current}\n\n{paragraph}".strip()
    if current:
        chunks.append(current)
    return chunks


def search_kb(query: str, kb_dir: str | Path = "knowledge_base", limit: int = 3) -> list[RagResult]:
    query_tokens = tokenize(query)
    results = []
    for source, text in load_documents(kb_dir):
        for chunk in chunk_text(text):
            tokens = tokenize(chunk)
            if not tokens:
                continue
            overlap = query_tokens & tokens
            score = len(overlap) / max(1, len(query_tokens))
            score += min(0.15, len(overlap) * 0.01)
            if score > 0:
                snippet = " ".join(chunk.split())[:600]
                results.append(RagResult(source=source, score=round(score, 4), snippet=snippet))
    results.sort(key=lambda item: item.score, reverse=True)
    return results[:limit]


def format_results(results: Iterable[RagResult]) -> str:
    lines = []
    for index, result in enumerate(results, start=1):
        lines.append(f"{index}. {result.source} score={result.score}")
        lines.append(result.snippet)
        lines.append("")
    return "\n".join(lines).strip()
