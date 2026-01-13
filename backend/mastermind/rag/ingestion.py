"""Document ingestion and chunking for RAG."""

import uuid
from typing import Optional

import structlog

from mastermind.db import get_supabase_client, DocumentRepository
from mastermind.db.models import DocumentCreate, DocumentUpdate

from .embeddings import EmbeddingService

logger = structlog.get_logger()

# Chunking configuration
CHUNK_SIZE = 1000  # characters
CHUNK_OVERLAP = 200  # characters


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into overlapping chunks."""
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        # Try to break at sentence boundary
        if end < len(text):
            # Look for sentence endings
            for sep in [". ", ".\n", "! ", "? "]:
                last_sep = text[start:end].rfind(sep)
                if last_sep > chunk_size // 2:
                    end = start + last_sep + len(sep)
                    break

        chunks.append(text[start:end].strip())
        start = end - overlap

    return [c for c in chunks if c]  # Filter empty chunks


class IngestionService:
    """Ingest documents into the RAG knowledge base."""

    def __init__(self):
        self.client = get_supabase_client()
        self.doc_repo = DocumentRepository()
        self.embedding_service = EmbeddingService()

    def ingest_text(
        self,
        text: str,
        filename: str,
        source_type: str = "client_upload",
        engagement_id: Optional[str] = None,
        phase: Optional[str] = None,
        deliverable_type: Optional[str] = None,
        quality_weight: float = 1.0,
        title: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> dict:
        """
        Ingest a text document.

        1. Create document record
        2. Chunk the text
        3. Generate embeddings
        4. Store chunks and embeddings
        """
        logger.info("Starting document ingestion", filename=filename)

        # 1. Create document record
        doc = self.doc_repo.create(DocumentCreate(
            source_type=source_type,
            filename=filename,
            file_type="txt",
            engagement_id=uuid.UUID(engagement_id) if engagement_id else None,
            phase=phase,
            deliverable_type=deliverable_type,
            quality_weight=quality_weight,
            title=title or filename,
            file_size_bytes=len(text.encode()),
            metadata=metadata or {},
        ))

        logger.info("Document created", doc_id=str(doc.id))

        # 2. Chunk the text
        chunks = chunk_text(text)
        logger.info("Text chunked", chunk_count=len(chunks))

        # 3 & 4. Generate embeddings and store
        total_tokens = 0
        total_cost = 0

        for i, chunk_text_content in enumerate(chunks):
            # Generate embedding
            embedding, tokens, cost = self.embedding_service.generate(chunk_text_content)
            total_tokens += tokens
            total_cost += cost

            # Store chunk
            chunk_result = self.client.table("chunks").insert({
                "document_id": str(doc.id),
                "content": chunk_text_content,
                "chunk_index": i,
                "engagement_id": engagement_id,
                "phase": phase,
                "deliverable_type": deliverable_type,
                "source_type": source_type,
                "quality_weight": quality_weight,
                "metadata": metadata or {},
            }).execute()

            chunk_id = chunk_result.data[0]["id"]

            # Store embedding
            self.client.table("embeddings").insert({
                "chunk_id": chunk_id,
                "embedding": embedding,
                "embedding_model": "text-embedding-3-small",
                "engagement_id": engagement_id,
                "phase": phase,
                "deliverable_type": deliverable_type,
                "source_type": source_type,
                "quality_weight": quality_weight,
            }).execute()

        # Update document with chunk count
        self.doc_repo.update(doc.id, DocumentUpdate(
            processing_status="completed",
            chunk_count=len(chunks),
        ))

        logger.info(
            "Document ingestion complete",
            doc_id=str(doc.id),
            chunks=len(chunks),
            total_tokens=total_tokens,
            total_cost=float(total_cost),
        )

        return {
            "document_id": str(doc.id),
            "chunks": len(chunks),
            "total_tokens": total_tokens,
            "total_cost": float(total_cost),
        }
