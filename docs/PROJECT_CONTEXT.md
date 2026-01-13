# PROJECT_CONTEXT.md - Mastermind Full Context

## Executive Summary

Mastermind is an AI platform being built for Brand Nexus AI to automate the delivery of their flagship "AI Accelerator" program. The platform functions as a "management consulting team in a box," using multi-model LLM orchestration to generate enterprise-grade consulting deliverables.

## The Client: Brand Nexus AI

**Founder & Chief AI Officer**: Pedro (25 years enterprise transformation, 20 years AI/ML at scale)

**Core Offering**: AI Accelerator - A 5-week intensive sprint that takes enterprises from "pilot purgatory" to quantifiable financial wins.

**Value Proposition**:
- **Move Fast**: Rapidly select and implement AI solutions aligned to business use cases
- **Maintain Control**: Replace shadow AI with enterprise-grade governance
- **Build Durability**: Assess readiness and upskill workforce for lasting capability

## The Problem Being Solved

1. **Consulting Scalability**: High-quality consulting deliverables require significant human expertise and time. Mastermind augments/automates significant portions of deliverable generation.

2. **Consistency**: Each engagement should benefit from learnings of previous engagements. The platform captures and applies institutional knowledge.

3. **Speed**: 5-week sprints require rapid turnaround on sophisticated deliverables. Multi-model orchestration parallelizes analysis and generation.

4. **Quality Assurance**: Multiple models reviewing each other's work catches errors and blind spots that single-model approaches miss.

## AI Accelerator Program Details

### Program Structure: Learn-Do-Build

| Phase | Week | Focus | Key Activities |
|-------|------|-------|----------------|
| **Ignite** | 1 | Strategic Discovery & Alignment | Project kickoff, stakeholder interviews, AI Readiness Assessment, platform walkthroughs, initial synthesis |
| **Navigate** | 2 | AI Landscape & Opportunity Mapping | AI Fundamentals training, opportunity brainstorming, "State of Play" deliverable |
| **Architect** | 3 | Use Case Design & Strategic Prioritization | Technology demos, use case definition (Operational Efficiency, Business Drivers, Moonshots), Impact/Effort prioritization |
| **Accelerate** | 4 | Actionable Planning & Prototyping | POC planning, advanced AI training, hands-on AI Hackathon |
| **Codify** | 5 | Blueprint Finalization & Strategic Handover | Final synthesis, executive presentation, AI Accelerator Blueprint delivery |

### Final Deliverables (AI Accelerator Blueprint)

1. **AI Strategy, Governance & Organizational Design**
   - Strategic direction for AI adoption
   - Governance model (data, ethics, legal)
   - Organizational design recommendations
   - AI-first culture guidance
   - AI Center of Excellence framework

2. **Prioritized AI Use Case Portfolio**
   - Curated, ranked portfolio using Impact/Effort Framework
   - Full documentation: problem statements, proposed solutions, KPIs, strategic alignment

3. **Actionable POC Project Roadmaps**
   - Turn-key blueprints for top 1-3 proof-of-concept projects
   - Scope, objectives, team assignments, tools, milestones, timelines, success metrics
   - Dedicated Evaluation Plans

4. **Workflow & Automation Blueprints**
   - Redesigned multi-step business processes
   - End-to-end automation designs
   - AI agent designs for operational efficiency

5. **Technology & Architecture Recommendations**
   - Composable AI stack recommendations
   - Platform selections aligned to use cases
   - High-level solution architecture diagrams

6. **Knowledge Management Framework**
   - AI-related IP management plan
   - Prompt engineering best practices
   - "AI Brain" centralized knowledge base design

## Architecture Decisions (Agreed)

### 1. LLM Council Foundation
**Decision**: Fork Karpathy's LLM Council, extend substantially for consulting use case.

**Extensions Required**:
- Task-specific council configurations
- Document-generation pipelines (not just Q&A)
- Iterative refinement loops
- Quality gates

**Modified Architecture**:
```
Stage 1: Draft Generation (1 model)
Stage 2: Specialist Review (2-3 models, specific lenses)
Stage 3: Synthesis + Enhancement (Dynamic Chairman)
Stage 4: Quality Gate (validates against templates/standards)
```

### 2. Model Selection & Dynamic Chairman
**Decision**: Use Opus 4.5, Gemini 3 Pro, GPT 5.2, Kimi K2 with dynamic chairman selection.

**Tiered Approach**:
- Tier 1: Single model for drafts
- Tier 2: Two models for review/critique
- Tier 3: Dynamic chairman for synthesis

**Chairman Selection Logic**:
| Context | Chairman |
|---------|----------|
| Strategic synthesis | Opus 4.5 |
| Technical architecture | GPT 5.2 |
| Rapid analysis | Gemini 3 Pro |
| Creative exploration | Opus 4.5 |

### 3. Deliverable Formats
**Decision**: Three output formats from unified content model.

1. **PDF** - Formal deliverables (Typst or WeasyPrint)
2. **PPTX** - Executive presentations (python-pptx)
3. **Interactive Artifacts** - Dashboards, visualizations (Opus 4.5)

**Master Content Model**: JSON/structured format that feeds all three outputs, ensuring consistency.

### 4. Phase-Specific Knowledge Management
**Decision**: Rich metadata tagging with quality weighting.

**Metadata Schema**:
- Client industry
- Company size
- Engagement complexity rating
- Deliverable quality score (internal rating)
- Phase
- Deliverable type
- Version

**Weighting**: Recent high-quality examples get higher retrieval priority.

**Anti-patterns**: Include examples of what NOT to do for model learning.

### 5. RAG System
**Decision**: LlamaIndex + Supabase pgvector (not AnythingLLM).

**Rationale**:
- Single database for all data (structured + vectors)
- Full control over chunking strategy
- Phase-specific retrieval logic
- Better cost management
- Tighter integration with existing stack

### 6. Google Drive Integration
**Decision**: Google Drive remains client interface, sync via n8n to RAG pipeline.

**Folder Structure Convention**:
```
/Clients
  /[Client Name] - [Engagement ID]
    /00_Intake
    /01_Ignite
      /Inputs
      /Outputs
    /02_Navigate
      /Inputs
      /Outputs
    /03_Architect
      /Inputs
      /Outputs
    /04_Accelerate
      /Inputs
      /Outputs
    /05_Codify
      /Inputs
      /Outputs
      /Final_Blueprint

/Knowledge_Base
  /Templates
    /By_Phase
    /By_Deliverable_Type
  /Examples
    /Rated_High       (weight: 1.0)
    /Rated_Medium     (weight: 0.6)
    /Rated_Low        (weight: 0.3)
  /Instructions
    /Phase_Playbooks
    /Subagent_Prompts
```

**Sync Strategy**:
- Event-driven (webhook) for client folders
- Scheduled batch for knowledge base
- On-demand refresh capability

### 7. Hosting Architecture
**Decision**: Split architecture for optimal performance.

```
Vercel (Frontend) → Supabase (Auth, DB, Storage) → Railway (LLM Orchestration)
```

**Local/Air-gapped**: Docker Compose for client deployments.

### 8. Database
**Decision**: Supabase PostgreSQL with pgvector.

**Key Capabilities**:
- PostgreSQL with pgvector for RAG
- Row-level security for multi-tenant client data
- Realtime subscriptions for progress tracking
- Auth for client portals
- Storage for documents

### 9. Phase/Engagement Summaries
**Decision**: First-class structured data, not just files.

**Content**:
- Quantitative metrics (time, cost, model performance)
- Qualitative learnings
- Template/prompt improvements identified
- Client feedback scores

**Usage**: Fed back into RAG with high weight for "lessons learned" retrieval.

### 10. Subagents and Skills
**Decision**: Build specialized Claude Code subagents per phase.

**Subagent Architecture**:
| Subagent | Phase | Purpose |
|----------|-------|---------|
| Discovery Agent | Ignite | Stakeholder interview analysis, readiness assessment synthesis |
| Landscape Analyst | Navigate | Competitive AI landscape mapping, opportunity identification |
| Use Case Architect | Architect | Use case definition, Impact/Effort scoring |
| Solution Designer | Architect | Technical architecture diagrams and recommendations |
| POC Planner | Accelerate | Project roadmaps, milestones, success metrics |
| Workflow Designer | Accelerate | Automation blueprints, agent designs |
| Blueprint Synthesizer | Codify | Final deliverable compilation, consistency check |
| Quality Reviewer | All | Output review against standards, issue flagging |

**Skills to Build**:
- `generate_impact_effort_matrix.md`
- `create_poc_roadmap.md`
- `design_ai_architecture.md`
- `synthesize_stakeholder_insights.md`
- `generate_governance_framework.md`

### 11. Open Source Strategy
**Decision**: Open source via GitHub with core/enterprise split.

**License Consideration**: TBD (AGPL vs Apache/MIT based on goals)

**Split**:
- **Core (public)**: Orchestration framework, base prompts, generic templates
- **Enterprise (private)**: Specific templates, weighted examples, client data

## Additional Requirements (Agreed)

### Client Portal/Interface
- Clients can provide input, approve milestones
- Not just receive deliverables passively
- TBD: Specific features

### Human-in-the-Loop Checkpoints
- Every phase has human review gate
- Pause/review/approve workflows
- Cannot proceed to next phase without approval

### Prompt Versioning
- Track which prompts generated which outputs
- Required for quality improvement and debugging
- Version history maintained

### Cost Tracking
- Per-engagement visibility
- Per-phase breakdown
- Per-deliverable attribution
- Affects pricing and profitability analysis

### Security/Compliance
- Encryption at rest and in transit
- Access controls per engagement
- Data retention policies
- Client data isolation (row-level security)

### Observability
- Logging all AI operations
- Tracing request flows
- Metrics for latency, cost, quality
- Debugging capability for poor outputs

## Development Phases

### Phase 1: Architecture Finalization (Week 1)
1. Data model definition (Supabase schema)
2. System architecture diagram
3. Subagent specification
4. API contract definitions

### Phase 2: PRD Draft (Week 2)
- Complete PRD document
- Technical specifications
- Development milestones

### Phase 3: Foundation Build (Weeks 3-4)
1. Supabase setup (auth, database, storage)
2. Railway backend scaffold
3. Vercel frontend scaffold
4. Google Drive integration
5. LlamaIndex RAG pipeline
6. LLM Council fork with tiered orchestration
7. Cost tracking implementation

### Phase 4: First Vertical (Weeks 5-6)
- Build Ignite phase end-to-end
- Discovery Agent subagent
- AI Readiness Assessment deliverable
- PDF + PPTX generation

### Phase 5+: Remaining Phases
- Navigate phase
- Architect phase
- Accelerate phase
- Codify phase
- Client portal
- Production hardening

## Open Questions

1. **License**: AGPL (keeps derivatives open) vs Apache/MIT (enables commercial adoption)?
2. **Client Portal Scope**: What specific features do clients need?
3. **Artifact Types**: Beyond dashboards and visualizations, what interactive artifacts?
4. **Integration Points**: Other tools clients use (Slack, Teams, Jira)?
5. **White-labeling**: Will this be offered to other consultancies?

## References

- Karpathy's LLM Council: https://github.com/karpathy/llm-council
- AnythingLLM (considered, not selected): https://github.com/Mintplex-Labs/anything-llm
- Swarms LLM Council implementation: https://docs.swarms.world/en/latest/examples/llm_council_quickstart/
