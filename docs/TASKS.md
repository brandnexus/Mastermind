# TASKS.md - Development Task Tracking

## Development Phases Overview

| Phase | Duration | Focus | Status |
|-------|----------|-------|--------|
| Phase 1 | Week 1 | Architecture Finalization | 🟡 In Progress |
| Phase 2 | Week 2 | PRD & Specs | ⬜ Not Started |
| Phase 3 | Weeks 3-4 | Foundation Build | ⬜ Not Started |
| Phase 4 | Weeks 5-6 | First Vertical (Ignite) | ⬜ Not Started |
| Phase 5 | Weeks 7-10 | Remaining Phases | ⬜ Not Started |
| Phase 6 | Weeks 11-12 | Polish & Launch | ⬜ Not Started |

---

## Phase 1: Architecture Finalization

### 1.1 Documentation (Current)
- [x] Create CLAUDE.md project instructions
- [x] Create PROJECT_CONTEXT.md with full context
- [x] Create DATA_MODEL.md with Supabase schema
- [x] Create SUBAGENTS.md with specifications
- [x] Create TASKS.md (this file)
- [ ] Create ARCHITECTURE.md with system diagrams
- [ ] Create API_CONTRACTS.md with endpoint specs

### 1.2 Project Setup
- [ ] Initialize GitHub repository
- [ ] Set up monorepo structure (backend/frontend)
- [ ] Configure Python environment (uv, pyproject.toml)
- [ ] Configure Node environment (pnpm, package.json)
- [ ] Set up pre-commit hooks (ruff, prettier)
- [ ] Configure CI/CD (GitHub Actions)
- [ ] Create Docker Compose for local development

### 1.3 Infrastructure Scaffolding
- [ ] Create Supabase project
- [ ] Set up Railway project
- [ ] Set up Vercel project
- [ ] Configure environment variables
- [ ] Set up secrets management

---

## Phase 2: PRD & Specifications

### 2.1 Product Requirements Document
- [ ] Executive summary
- [ ] Problem statement and vision
- [ ] User personas
- [ ] User stories by phase
- [ ] Functional requirements
- [ ] Non-functional requirements
- [ ] Success metrics

### 2.2 Technical Specifications
- [ ] API endpoint specifications (OpenAPI)
- [ ] Database migration scripts
- [ ] LLM Council protocol specification
- [ ] RAG pipeline specification
- [ ] Deliverable generation specification

### 2.3 Design Specifications
- [ ] UI/UX wireframes
- [ ] Component library selection
- [ ] Design system basics
- [ ] Deliverable templates (PDF, PPTX)

---

## Phase 3: Foundation Build

### 3.1 Database Layer
- [ ] Create Supabase migrations
  - [ ] Core tables (organizations, users, engagements)
  - [ ] Phase tables (phases, deliverables, versions)
  - [ ] AI operations (ai_runs, prompt_versions)
  - [ ] Knowledge base (documents, chunks, embeddings)
  - [ ] Learning (engagement_summaries)
- [ ] Enable pgvector extension
- [ ] Set up Row Level Security policies
- [ ] Create database functions
- [ ] Test migrations locally

### 3.2 Backend Scaffold (FastAPI)
- [ ] Initialize FastAPI project
- [ ] Set up project structure
- [ ] Configure Supabase client
- [ ] Implement authentication middleware
- [ ] Create base repository pattern
- [ ] Set up logging and observability
- [ ] Create health check endpoints

### 3.3 API Endpoints (Basic CRUD)
- [ ] Organizations API
- [ ] Users API
- [ ] Engagements API
- [ ] Phases API
- [ ] Deliverables API

### 3.4 LLM Council Implementation
- [ ] Fork Karpathy's LLM Council
- [ ] Implement OpenRouter client
- [ ] Create model configuration
- [ ] Implement Tier 1 (single model)
- [ ] Implement Tier 2 (review)
- [ ] Implement Tier 3 (synthesis)
- [ ] Implement dynamic chairman selection
- [ ] Add cost tracking
- [ ] Add token counting
- [ ] Create ai_runs logging

### 3.5 RAG Pipeline
- [ ] Set up LlamaIndex
- [ ] Configure embedding model
- [ ] Implement document ingestion
- [ ] Implement chunking strategy
- [ ] Store embeddings in pgvector
- [ ] Implement semantic search
- [ ] Add metadata filtering
- [ ] Add quality weight sorting

### 3.6 Google Drive Integration
- [ ] Set up Google Cloud project
- [ ] Configure service account
- [ ] Implement Drive API client
- [ ] Create folder structure helpers
- [ ] Implement file sync (download)
- [ ] Implement file upload
- [ ] Set up n8n workflow
- [ ] Configure webhooks

### 3.7 Frontend Scaffold (Next.js)
- [ ] Initialize Next.js project
- [ ] Set up Tailwind CSS
- [ ] Configure Supabase auth
- [ ] Create layout components
- [ ] Set up routing
- [ ] Create API client (TanStack Query)

---

## Phase 4: First Vertical (Ignite Phase)

### 4.1 Discovery Agent Implementation
- [ ] Create subagent base class
- [ ] Implement Discovery Agent
- [ ] Create system prompt
- [ ] Implement stakeholder synthesis task
- [ ] Implement readiness assessment task
- [ ] Add RAG context retrieval
- [ ] Test with sample data

### 4.2 AI Readiness Assessment Deliverable
- [ ] Define content schema (JSON)
- [ ] Create assessment generation pipeline
- [ ] Implement scoring logic
- [ ] Add council review step
- [ ] Quality reviewer integration

### 4.3 PDF Generation
- [ ] Set up Typst or WeasyPrint
- [ ] Create base template
- [ ] Implement readiness assessment template
- [ ] Add charts/visualizations
- [ ] Test output quality

### 4.4 PPTX Generation
- [ ] Set up python-pptx
- [ ] Create base template
- [ ] Implement readiness assessment slides
- [ ] Add charts/visualizations
- [ ] Test output quality

### 4.5 Ignite Phase UI
- [ ] Engagement creation flow
- [ ] Phase dashboard
- [ ] Stakeholder interview input
- [ ] Document upload
- [ ] Deliverable generation trigger
- [ ] Review/approval workflow
- [ ] Deliverable download

### 4.6 Quality & Testing
- [ ] Unit tests for Discovery Agent
- [ ] Integration tests for RAG
- [ ] E2E test for Ignite flow
- [ ] Manual QA with sample engagement

---

## Phase 5: Remaining Phases

### 5.1 Navigate Phase
- [ ] Landscape Analyst subagent
- [ ] State of Play deliverable
- [ ] Opportunity Map deliverable
- [ ] Navigate UI components

### 5.2 Architect Phase
- [ ] Use Case Architect subagent
- [ ] Solution Designer subagent
- [ ] Use Case Portfolio deliverable
- [ ] Impact/Effort Matrix deliverable
- [ ] Architecture Diagrams deliverable
- [ ] Architect UI components

### 5.3 Accelerate Phase
- [ ] POC Planner subagent
- [ ] Workflow Designer subagent
- [ ] POC Roadmaps deliverable
- [ ] Workflow Blueprints deliverable
- [ ] Accelerate UI components

### 5.4 Codify Phase
- [ ] Blueprint Synthesizer subagent
- [ ] Final Blueprint compilation
- [ ] Executive Summary generation
- [ ] Codify UI components

### 5.5 Cross-Cutting Features
- [ ] Quality Reviewer integration (all phases)
- [ ] Phase approval workflow
- [ ] Engagement summaries generation
- [ ] Knowledge base feedback loop

---

## Phase 6: Polish & Launch

### 6.1 Client Portal
- [ ] Client user roles
- [ ] Client dashboard
- [ ] Document upload interface
- [ ] Deliverable viewing
- [ ] Feedback mechanism

### 6.2 Admin Features
- [ ] Engagement management
- [ ] User management
- [ ] Cost analytics dashboard
- [ ] Quality metrics dashboard
- [ ] Prompt version management

### 6.3 Production Hardening
- [ ] Security audit
- [ ] Performance optimization
- [ ] Error handling improvements
- [ ] Monitoring and alerting
- [ ] Backup and recovery

### 6.4 Documentation
- [ ] User documentation
- [ ] Admin documentation
- [ ] API documentation
- [ ] Deployment guide

### 6.5 Open Source Preparation
- [ ] License selection
- [ ] Client data removal
- [ ] Core/Enterprise split
- [ ] README and contribution guide
- [ ] GitHub repository setup

---

## Immediate Next Actions

### Today
1. [ ] Create ARCHITECTURE.md with system diagrams
2. [ ] Initialize GitHub repository
3. [ ] Set up monorepo structure
4. [ ] Create Supabase project

### This Week
1. [ ] Complete all Phase 1 documentation
2. [ ] Set up development environment
3. [ ] Create initial database migrations
4. [ ] Scaffold backend and frontend

---

## Task Template

When adding new tasks, use this format:

```markdown
### Task Name
**Status**: ⬜ Not Started | 🟡 In Progress | ✅ Complete | ❌ Blocked
**Assignee**: [Name]
**Estimate**: [Hours/Days]
**Dependencies**: [Task IDs]

**Description**:
[Detailed description of what needs to be done]

**Acceptance Criteria**:
- [ ] Criterion 1
- [ ] Criterion 2

**Notes**:
[Any additional context or decisions]
```

---

## Status Legend

| Symbol | Meaning |
|--------|---------|
| ⬜ | Not Started |
| 🟡 | In Progress |
| ✅ | Complete |
| ❌ | Blocked |
| 🔄 | In Review |
