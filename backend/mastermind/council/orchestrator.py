"""LLM Council orchestrator - tiered multi-model execution."""

import time
import uuid
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any, Optional

import httpx
import structlog

from mastermind.config import get_settings
from mastermind.db import AIRunRepository
from mastermind.db.models import AIRunCreate, AIRunUpdate

from .models import (
    ModelConfig,
    get_model,
    get_tier1_model,
    get_chairman_model,
    TIER2_REVIEWERS,
)

logger = structlog.get_logger()


@dataclass
class ModelResponse:
    """Response from a single model call."""
    model_id: str
    content: str
    input_tokens: int
    output_tokens: int
    cost: Decimal
    latency_ms: int


@dataclass
class CouncilResult:
    """Result from a council execution."""
    tier: int
    final_output: str
    model_responses: list[ModelResponse]
    chairman_model: Optional[str] = None
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    total_cost: Decimal = Decimal("0")
    total_latency_ms: int = 0
    quality_score: Optional[Decimal] = None
    trace_id: str = field(default_factory=lambda: str(uuid.uuid4()))


class CouncilOrchestrator:
    """Orchestrates multi-model LLM council execution."""

    def __init__(self):
        self.settings = get_settings()
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        self.ai_run_repo = AIRunRepository()

    def _call_model(
        self,
        model: ModelConfig,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_output_tokens: int = 4096,
    ) -> ModelResponse:
        """Make a single model call via OpenRouter."""
        start_time = time.time()

        headers = {
            "Authorization": f"Bearer {self.settings.openrouter_api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://mastermind.ai",
            "X-Title": "Mastermind AI Council",
        }

        payload = {
            "model": model.id,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "max_tokens": max_output_tokens,
        }

        with httpx.Client(timeout=120.0) as client:
            response = client.post(self.base_url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()

        latency_ms = int((time.time() - start_time) * 1000)

        # Extract usage
        usage = data.get("usage", {})
        input_tokens = usage.get("prompt_tokens", 0)
        output_tokens = usage.get("completion_tokens", 0)

        # Calculate cost
        cost = (
            (Decimal(input_tokens) / 1000 * model.input_cost_per_1k) +
            (Decimal(output_tokens) / 1000 * model.output_cost_per_1k)
        )

        content = data["choices"][0]["message"]["content"]

        logger.info(
            "Model call complete",
            model=model.name,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost=float(cost),
            latency_ms=latency_ms,
        )

        return ModelResponse(
            model_id=model.id,
            content=content,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost=cost,
            latency_ms=latency_ms,
        )

    def tier1(
        self,
        system_prompt: str,
        user_prompt: str,
        task_type: str = "default",
        engagement_id: Optional[str] = None,
        phase_id: Optional[str] = None,
        deliverable_id: Optional[str] = None,
    ) -> CouncilResult:
        """
        Tier 1: Single model execution.

        Best for: Simple tasks, first drafts, quick responses.
        """
        model = get_tier1_model(task_type)

        response = self._call_model(model, system_prompt, user_prompt)

        result = CouncilResult(
            tier=1,
            final_output=response.content,
            model_responses=[response],
            total_input_tokens=response.input_tokens,
            total_output_tokens=response.output_tokens,
            total_cost=response.cost,
            total_latency_ms=response.latency_ms,
        )

        # Log AI run
        self._log_run(
            result=result,
            run_type="council_tier1",
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            engagement_id=engagement_id,
            phase_id=phase_id,
            deliverable_id=deliverable_id,
        )

        return result

    def tier2(
        self,
        system_prompt: str,
        user_prompt: str,
        task_type: str = "default",
        engagement_id: Optional[str] = None,
        phase_id: Optional[str] = None,
        deliverable_id: Optional[str] = None,
    ) -> CouncilResult:
        """
        Tier 2: Draft + Review cycle.

        1. Generate draft with Tier 1 model
        2. Two reviewers critique the draft
        3. Return draft with reviews for human consideration

        Best for: Important tasks needing validation.
        """
        responses = []

        # Step 1: Generate draft
        draft_model = get_tier1_model(task_type)
        draft_response = self._call_model(draft_model, system_prompt, user_prompt)
        responses.append(draft_response)

        # Step 2: Get reviews
        review_prompt = f"""Review the following draft and provide constructive feedback.
Focus on accuracy, completeness, clarity, and actionability.
Point out any issues, missing elements, or areas for improvement.

DRAFT:
{draft_response.content}

ORIGINAL REQUEST:
{user_prompt}"""

        reviews = []
        for reviewer_key in TIER2_REVIEWERS:
            reviewer = get_model(reviewer_key)
            review_response = self._call_model(
                reviewer,
                "You are a critical reviewer providing feedback on AI-generated content.",
                review_prompt,
                temperature=0.5,
            )
            responses.append(review_response)
            reviews.append(f"[{reviewer.name}]: {review_response.content}")

        # Combine draft with reviews
        final_output = f"""## DRAFT
{draft_response.content}

## REVIEWS
{"---".join(reviews)}"""

        result = CouncilResult(
            tier=2,
            final_output=final_output,
            model_responses=responses,
            total_input_tokens=sum(r.input_tokens for r in responses),
            total_output_tokens=sum(r.output_tokens for r in responses),
            total_cost=sum(r.cost for r in responses),
            total_latency_ms=sum(r.latency_ms for r in responses),
        )

        self._log_run(
            result=result,
            run_type="council_tier2",
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            engagement_id=engagement_id,
            phase_id=phase_id,
            deliverable_id=deliverable_id,
        )

        return result

    def tier3(
        self,
        system_prompt: str,
        user_prompt: str,
        task_type: str = "default",
        deliverable_type: str = "default",
        engagement_id: Optional[str] = None,
        phase_id: Optional[str] = None,
        deliverable_id: Optional[str] = None,
    ) -> CouncilResult:
        """
        Tier 3: Full council with chairman synthesis.

        1. Generate draft with Tier 1 model
        2. Two reviewers critique the draft
        3. Chairman synthesizes final output incorporating feedback

        Best for: Critical deliverables, final outputs.
        """
        responses = []

        # Step 1: Generate draft
        draft_model = get_tier1_model(task_type)
        draft_response = self._call_model(draft_model, system_prompt, user_prompt)
        responses.append(draft_response)

        # Step 2: Get reviews
        review_prompt = f"""Review the following draft and provide constructive feedback.
Focus on accuracy, completeness, clarity, and actionability.
Point out any issues, missing elements, or areas for improvement.

DRAFT:
{draft_response.content}

ORIGINAL REQUEST:
{user_prompt}"""

        reviews = []
        for reviewer_key in TIER2_REVIEWERS:
            reviewer = get_model(reviewer_key)
            review_response = self._call_model(
                reviewer,
                "You are a critical reviewer providing feedback on AI-generated content.",
                review_prompt,
                temperature=0.5,
            )
            responses.append(review_response)
            reviews.append(f"[{reviewer.name}]: {review_response.content}")

        # Step 3: Chairman synthesis
        chairman = get_chairman_model(deliverable_type)
        synthesis_prompt = f"""You are the Chairman of an AI council, responsible for synthesizing the best final output.

You have received a draft and reviews from other council members. Your task is to:
1. Consider all feedback carefully
2. Incorporate valid suggestions
3. Resolve any conflicts between reviewers
4. Produce the definitive final output

ORIGINAL REQUEST:
{user_prompt}

DRAFT:
{draft_response.content}

REVIEWS:
{chr(10).join(reviews)}

Produce the final, refined output that addresses the original request while incorporating the best feedback from reviewers."""

        chairman_response = self._call_model(
            chairman,
            system_prompt,
            synthesis_prompt,
            temperature=0.5,
        )
        responses.append(chairman_response)

        result = CouncilResult(
            tier=3,
            final_output=chairman_response.content,
            model_responses=responses,
            chairman_model=chairman.name,
            total_input_tokens=sum(r.input_tokens for r in responses),
            total_output_tokens=sum(r.output_tokens for r in responses),
            total_cost=sum(r.cost for r in responses),
            total_latency_ms=sum(r.latency_ms for r in responses),
        )

        self._log_run(
            result=result,
            run_type="council_tier3",
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            engagement_id=engagement_id,
            phase_id=phase_id,
            deliverable_id=deliverable_id,
        )

        return result

    def _log_run(
        self,
        result: CouncilResult,
        run_type: str,
        system_prompt: str,
        user_prompt: str,
        engagement_id: Optional[str] = None,
        phase_id: Optional[str] = None,
        deliverable_id: Optional[str] = None,
    ) -> None:
        """Log the AI run to the database."""
        try:
            run = self.ai_run_repo.create(AIRunCreate(
                engagement_id=uuid.UUID(engagement_id) if engagement_id else None,
                phase_id=uuid.UUID(phase_id) if phase_id else None,
                deliverable_id=uuid.UUID(deliverable_id) if deliverable_id else None,
                run_type=run_type,
                models_used=[r.model_id for r in result.model_responses],
                chairman_model=result.chairman_model,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
            ))

            # Update with results
            self.ai_run_repo.update(run.id, AIRunUpdate(
                final_output=result.final_output,
                total_input_tokens=result.total_input_tokens,
                total_output_tokens=result.total_output_tokens,
                total_cost=result.total_cost,
                latency_ms=result.total_latency_ms,
                status="completed",
            ))

            logger.info(
                "AI run logged",
                run_id=str(run.id),
                run_type=run_type,
                total_cost=float(result.total_cost),
            )
        except Exception as e:
            logger.error("Failed to log AI run", error=str(e))
