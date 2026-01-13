"""LLM Council model definitions and OpenRouter configuration."""

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from typing import Optional


class ModelProvider(str, Enum):
    """Supported model providers via OpenRouter."""
    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    GOOGLE = "google"
    MOONSHOT = "moonshot"
    DEEPSEEK = "deepseek"


@dataclass
class ModelConfig:
    """Configuration for an LLM model."""
    id: str  # OpenRouter model ID
    name: str  # Human-readable name
    provider: ModelProvider
    input_cost_per_1k: Decimal  # Cost per 1K input tokens
    output_cost_per_1k: Decimal  # Cost per 1K output tokens
    max_tokens: int  # Maximum context window
    strengths: list[str]  # What this model is good at


# Model registry with OpenRouter IDs (PRD models)
MODELS = {
    # Anthropic
    "claude-opus-4-5": ModelConfig(
        id="anthropic/claude-opus-4-5-20251101",
        name="Claude Opus 4.5",
        provider=ModelProvider.ANTHROPIC,
        input_cost_per_1k=Decimal("0.015"),
        output_cost_per_1k=Decimal("0.075"),
        max_tokens=200000,
        strengths=["complex reasoning", "analysis", "nuanced synthesis", "creative"],
    ),
    "claude-sonnet-4-5": ModelConfig(
        id="anthropic/claude-sonnet-4-5-20250514",
        name="Claude Sonnet 4.5",
        provider=ModelProvider.ANTHROPIC,
        input_cost_per_1k=Decimal("0.003"),
        output_cost_per_1k=Decimal("0.015"),
        max_tokens=200000,
        strengths=["technical precision", "coding", "balanced performance"],
    ),

    # OpenAI
    "gpt-5-2": ModelConfig(
        id="openai/gpt-5.2",
        name="ChatGPT 5.2",
        provider=ModelProvider.OPENAI,
        input_cost_per_1k=Decimal("0.010"),
        output_cost_per_1k=Decimal("0.030"),
        max_tokens=128000,
        strengths=["strategy", "structured output", "business reasoning"],
    ),

    # Google
    "gemini-3-pro": ModelConfig(
        id="google/gemini-3-pro",
        name="Gemini 3 Pro",
        provider=ModelProvider.GOOGLE,
        input_cost_per_1k=Decimal("0.00125"),
        output_cost_per_1k=Decimal("0.005"),
        max_tokens=2000000,
        strengths=["large context", "versatile", "general purpose", "speed"],
    ),

    # Moonshot / Kimi
    "kimi-k2-thinking": ModelConfig(
        id="moonshotai/kimi-k2-instruct",
        name="Kimi K2 Thinking",
        provider=ModelProvider.MOONSHOT,
        input_cost_per_1k=Decimal("0.0006"),
        output_cost_per_1k=Decimal("0.0024"),
        max_tokens=128000,
        strengths=["rapid response", "cost efficient", "reasoning"],
    ),

    # DeepSeek (alternative to Kimi)
    "deepseek-v3-2": ModelConfig(
        id="deepseek/deepseek-chat-v3-0324",
        name="DeepSeek V3.2",
        provider=ModelProvider.DEEPSEEK,
        input_cost_per_1k=Decimal("0.00027"),
        output_cost_per_1k=Decimal("0.0011"),
        max_tokens=128000,
        strengths=["rapid response", "cost efficient", "reasoning", "coding"],
    ),
}


# Task type to model mapping for Tier 1 (single model)
TIER1_MODELS = {
    "strategy": "gpt-5-2",
    "technical": "claude-sonnet-4-5",
    "analysis": "claude-opus-4-5",
    "rapid": "kimi-k2-thinking",
    "creative": "claude-opus-4-5",
    "default": "gemini-3-pro",
}

# Models for Tier 2 review (reviewers critique the draft)
TIER2_REVIEWERS = ["gpt-5-2", "claude-opus-4-5"]

# Chairman selection by deliverable type
CHAIRMAN_MODELS = {
    # Strategy documents → GPT 5.2
    "ai_readiness_assessment": "gpt-5-2",
    "state_of_play": "gpt-5-2",
    "governance_framework": "gpt-5-2",
    "final_blueprint": "gpt-5-2",

    # Technical documents → Claude Opus 4.5
    "use_case_portfolio": "claude-opus-4-5",
    "impact_effort_matrix": "claude-opus-4-5",
    "poc_roadmap": "claude-opus-4-5",
    "workflow_blueprint": "claude-opus-4-5",
    "architecture_diagram": "claude-opus-4-5",

    "default": "gpt-5-2",
}


def get_model(model_key: str) -> ModelConfig:
    """Get model configuration by key."""
    if model_key not in MODELS:
        raise ValueError(f"Unknown model: {model_key}")
    return MODELS[model_key]


def get_tier1_model(task_type: str) -> ModelConfig:
    """Get the appropriate model for a Tier 1 task."""
    model_key = TIER1_MODELS.get(task_type, TIER1_MODELS["default"])
    return get_model(model_key)


def get_chairman_model(deliverable_type: str) -> ModelConfig:
    """Get the chairman model for synthesis."""
    model_key = CHAIRMAN_MODELS.get(deliverable_type, CHAIRMAN_MODELS["default"])
    return get_model(model_key)
