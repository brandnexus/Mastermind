"""Semantic search and retrieval from the knowledge base."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

import structlog

from mastermind.db import get_supabase_client

from .embeddings import EmbeddingService

logger = structlog.get_logger()


@dataclass
class RetrievalResult:
    """A retrieved chunk with similarity score."""
    chunk_id: str
    content: str
    similarity: float
    quality_weight: float
    metadata: dict


class RetrievalService:
    """Retrieve relevant context from the knowledge base."""

    def __init__(self):
        self.client = get_supabase_client()
        self.embedding_service = EmbeddingService()

    def search(
        self,
        query: str,
        limit: int = 10,
        engagement_id: Optional[str] = None,
        phase: Optional[str] = None,
        deliverable_type: Optional[str] = None,
        source_types: Optional[list[str]] = None,
        min_similarity: float = 0.5,
    ) -> list[RetrievalResult]:
        """
        Search for relevant chunks using semantic similarity.

        Uses pgvector for efficient similarity search with optional filters.
        """
        # Generate query embedding
        query_embedding, _, _ = self.embedding_service.generate(query)

        # Call the search_embeddings function in Supabase
        result = self.client.rpc(
            "search_embeddings",
            {
                "query_embedding": query_embedding,
                "match_count": limit,
                "filter_engagement_id": engagement_id,
                "filter_phase": phase,
                "filter_deliverable_type": deliverable_type,
                "filter_source_types": source_types,
            },
        ).execute()

        # Filter by minimum similarity and convert to results
        results = []
        for row in result.data:
            if row["similarity"] >= min_similarity:
                results.append(RetrievalResult(
                    chunk_id=row["chunk_id"],
                    content=row["content"],
                    similarity=row["similarity"],
                    quality_weight=float(row["quality_weight"]),
                    metadata=row["metadata"] or {},
                ))

        logger.info(
            "Retrieval complete",
            query_preview=query[:50],
            results_count=len(results),
            top_similarity=results[0].similarity if results else 0,
        )

        return results

    def get_context(
        self,
        query: str,
        limit: int = 5,
        engagement_id: Optional[str] = None,
        phase: Optional[str] = None,
        deliverable_type: Optional[str] = None,
        source_types: Optional[list[str]] = None,
    ) -> str:
        """
        Get formatted context string for LLM prompt injection.

        Retrieves relevant chunks and formats them as context.
        """
        results = self.search(
            query=query,
            limit=limit,
            engagement_id=engagement_id,
            phase=phase,
            deliverable_type=deliverable_type,
            source_types=source_types,
        )

        if not results:
            return ""

        # Format context with quality indicators
        context_parts = []
        for i, r in enumerate(results, 1):
            quality_label = "HIGH" if r.quality_weight >= 0.8 else "MEDIUM" if r.quality_weight >= 0.5 else "LOW"
            context_parts.append(
                f"[Source {i}] (Quality: {quality_label}, Relevance: {r.similarity:.2f})\n{r.content}"
            )

        return "\n\n---\n\n".join(context_parts)
