"""Embedding generation using OpenAI via OpenRouter."""

from decimal import Decimal
from typing import Optional

import httpx
import structlog

from mastermind.config import get_settings

logger = structlog.get_logger()

# Embedding model configuration
EMBEDDING_MODEL = "openai/text-embedding-3-small"
EMBEDDING_DIMENSIONS = 1536
COST_PER_1K_TOKENS = Decimal("0.00002")


class EmbeddingService:
    """Generate embeddings via OpenRouter."""

    def __init__(self):
        self.settings = get_settings()
        self.base_url = "https://openrouter.ai/api/v1/embeddings"

    def generate(self, text: str) -> tuple[list[float], int, Decimal]:
        """
        Generate embedding for text.

        Returns: (embedding, token_count, cost)
        """
        headers = {
            "Authorization": f"Bearer {self.settings.openrouter_api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": EMBEDDING_MODEL,
            "input": text,
        }

        with httpx.Client(timeout=30.0) as client:
            response = client.post(self.base_url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()

        embedding = data["data"][0]["embedding"]
        token_count = data["usage"]["total_tokens"]
        cost = Decimal(token_count) / 1000 * COST_PER_1K_TOKENS

        logger.debug(
            "Generated embedding",
            tokens=token_count,
            cost=float(cost),
            dimensions=len(embedding),
        )

        return embedding, token_count, cost

    def generate_batch(
        self, texts: list[str]
    ) -> list[tuple[list[float], int, Decimal]]:
        """Generate embeddings for multiple texts."""
        results = []
        for text in texts:
            results.append(self.generate(text))
        return results
