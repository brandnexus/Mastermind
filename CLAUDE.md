# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Mastermind** is an AI-powered platform that automates the delivery of Brand Nexus AI's "AI Accelerator" program—a 5-week enterprise AI transformation sprint. The platform orchestrates multiple LLMs in a council-based architecture to generate high-quality consulting deliverables.

## Development Commands

```bash
# Backend
cd backend
uv sync                                  # Install dependencies
uv run python -m mastermind.main         # Run FastAPI server
uv run alembic upgrade head              # Run migrations
uv run pytest                            # Run all tests
uv run pytest tests/test_council.py -k "test_tier1"  # Run single test
uv run ruff format . && uv run ruff check --fix .    # Format and lint

# Frontend
cd frontend
pnpm install                             # Install dependencies
pnpm dev                                 # Run Next.js dev server
pnpm build                               # Production build
pnpm test                                # Run tests
```

## Architecture

### LLM Council (Multi-Model Orchestration)
Tiered execution pattern based on Andrej Karpathy's LLM Council:
- **Tier 1 (Draft)**: Single model based on task type
- **Tier 2 (Review)**: Draft + 2 reviewers (GPT 5.2, Claude Opus 4.5) provide critique
- **Tier 3 (Synthesis)**: Dynamic Chairman synthesizes final output

**Available Models** (via OpenRouter):
| Model | OpenRouter ID | Strengths |
|-------|---------------|-----------|
| Claude Opus 4.5 | `anthropic/claude-opus-4-5-20251101` | Complex reasoning, analysis, creative |
| Claude Sonnet 4.5 | `anthropic/claude-sonnet-4-5-20250514` | Technical precision, coding, balanced |
| ChatGPT 5.2 | `openai/gpt-5.2` | Strategy, structured output, business reasoning |
| Gemini 3 Pro | `google/gemini-3-pro` | Large context (2M tokens), versatile, speed |
| Kimi K2 Thinking | `moonshotai/kimi-k2-instruct` | Rapid response, cost efficient, reasoning |
| DeepSeek V3.2 | `deepseek/deepseek-chat-v3-0324` | Cost efficient, reasoning, coding |

**Tier 1 Model Selection** by task type:
| Task Type | Model |
|-----------|-------|
| Strategy | GPT 5.2 |
| Technical | Claude Sonnet 4.5 |
| Analysis | Claude Opus 4.5 |
| Rapid | Kimi K2 Thinking |
| Creative | Claude Opus 4.5 |
| Default | Gemini 3 Pro |

**Dynamic Chairman** selection by deliverable type:
| Deliverable Type | Chairman Model |
|------------------|----------------|
| Strategy (assessments, governance, blueprints) | GPT 5.2 |
| Technical (use cases, architecture, POC, workflows) | Claude Opus 4.5 |
| Default | GPT 5.2 |

### Infrastructure Stack
- **Frontend**: Next.js on Vercel
- **Backend**: FastAPI on Railway
- **Database**: Supabase (PostgreSQL + pgvector)
- **RAG Pipeline**: LlamaIndex + Supabase pgvector
- **Document Sync**: n8n (self-hosted on Railway)
- **Client Interface**: Google Drive (folder structure convention)

### AI Accelerator Program Phases
| Phase | Week | Focus |
|-------|------|-------|
| **Ignite** | 1 | Strategic Discovery & Alignment |
| **Navigate** | 2 | AI Landscape & Opportunity Mapping |
| **Architect** | 3 | Use Case Design & Prioritization |
| **Accelerate** | 4 | Actionable Planning & Prototyping |
| **Codify** | 5 | Blueprint Finalization & Handover |

### Phase-Specific Subagents
8 Python classes in `backend/mastermind/subagents/` invoke LLMs via OpenRouter:
- Discovery Agent (Ignite), Landscape Analyst (Navigate)
- Use Case Architect, Solution Designer (Architect)
- POC Planner, Workflow Designer (Accelerate)
- Blueprint Synthesizer (Codify), Quality Reviewer (All phases)

## Key Development Principles

1. **Phase-Aware Everything**: RAG retrieval, subagent selection, and deliverable generation are all scoped by engagement phase.

2. **Quality Weighted Examples**: Past deliverables in the knowledge base have quality weights (1.0 = high, 0.6 = medium, 0.3 = low). Recent high-quality examples get priority in retrieval.

3. **Human-in-the-Loop**: Every phase has approval gates. The system supports pause/review/approve workflows.

4. **Cost Tracking**: Every AI operation logs model, tokens, latency, and cost. Per-engagement cost visibility is required.

5. **Structured Content Model**: All deliverables derive from a master JSON content model that feeds PDF, PPTX, and artifact generation.

6. **Prompt Versioning**: Track which prompts generated which outputs for quality improvement and debugging.

## Environment Variables

```bash
# Supabase
SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_KEY=

# LLM APIs (via OpenRouter)
OPENROUTER_API_KEY=

# Google Drive
GOOGLE_SERVICE_ACCOUNT_JSON=

# Application
ENV=development
LOG_LEVEL=INFO
```

## Documentation References

- `docs/DATA_MODEL.md` - Complete Supabase schema (40+ tables with RLS policies)
- `docs/SUBAGENTS.md` - Subagent prompts, capabilities, and output schemas
- `docs/ARCHITECTURE.md` - System diagrams and data flows
- `docs/TASKS.md` - Development task tracking

## Open Source Considerations

This project will be open-sourced. Maintain clear separation between:
- **Core** (public): Orchestration framework, base prompts, generic templates
- **Enterprise** (private): Specific templates, weighted examples, client data
