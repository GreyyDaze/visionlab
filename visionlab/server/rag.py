"""Postgres-backed RAG memory using pgvector over a text vector literal."""

from __future__ import annotations

import hashlib
import os
import re
from functools import lru_cache

import numpy as np
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from ..core.logging_config import logger
from .db import MemoryCase

HASH_DIM = 128
SEMANTIC_MODEL = os.getenv(
    "VISIONLAB_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
)
_TOKEN = re.compile(r"[a-z0-9]+")


@lru_cache(maxsize=1)
def _semantic_model():
    from sentence_transformers import SentenceTransformer
    logger.info("Loading embedding model %s", SEMANTIC_MODEL)
    return SentenceTransformer(SEMANTIC_MODEL)


def embedding_dim() -> int:
    if os.getenv("VISIONLAB_EMBEDDINGS", "semantic") == "hash":
        return HASH_DIM
    model = _semantic_model()
    getter = getattr(model, "get_embedding_dimension", None) or getattr(
        model, "get_sentence_embedding_dimension"
    )
    return int(getter())


def _hash_embed(content: str) -> list[float]:
    vector = np.zeros(HASH_DIM, dtype=np.float32)
    for token in _TOKEN.findall(content.lower()):
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
        index = int.from_bytes(digest[:4], "big") % HASH_DIM
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vector[index] += sign
    norm = float(np.linalg.norm(vector))
    if norm:
        vector /= norm
    return [float(value) for value in vector]


def embed_text(content: str) -> list[float]:
    """Semantic embedding by default; hash fallback for fast offline tests."""
    if os.getenv("VISIONLAB_EMBEDDINGS", "semantic") == "hash":
        return _hash_embed(content)
    vector = _semantic_model().encode(content, normalize_embeddings=True)
    return [float(value) for value in vector]


def reindex(session: Session) -> int:
    """Re-embed all stored cases after an embedding model or dimension change."""
    cases = session.scalars(select(MemoryCase)).all()
    for case in cases:
        case.embedding = vector_literal(embed_text(case.content))
    session.commit()
    return len(cases)


def vector_literal(vector: list[float]) -> str:
    return "[" + ",".join(f"{value:.6f}" for value in vector) + "]"


def add_case(session: Session, content: str, *, verified: bool = False,
             negative: bool = False) -> MemoryCase:
    """Store a case. Only verified cases should guide future generations."""
    case = MemoryCase(
        content=content,
        embedding=vector_literal(embed_text(content)),
        verified=verified,
        negative=negative,
    )
    session.add(case)
    session.commit()
    return case


def search(session: Session, query: str, limit: int = 5) -> list[dict]:
    """Return nearest cases with similarity scores (Postgres/pgvector only)."""
    rows = session.execute(
        text(
            "SELECT id, content, verified, negative, "
            "1 - (embedding::vector <=> :query) AS similarity "
            "FROM memory_cases "
            "ORDER BY embedding::vector <-> :query "
            "LIMIT :limit"
        ),
        {"query": vector_literal(embed_text(query)), "limit": limit},
    ).mappings()
    return [dict(row) for row in rows]


def guard_negative(session: Session, query: str) -> list[str]:
    """Return negative memories that closely match the proposed action."""
    return [
        row["content"]
        for row in search(session, query)
        if row.get("negative") and float(row.get("similarity", 0)) > 0.8
    ]
