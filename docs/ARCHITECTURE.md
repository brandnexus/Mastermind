# ARCHITECTURE.md - System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              CLIENT LAYER                                    │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐            │
│  │  Web Dashboard  │  │  Client Portal  │  │  Google Drive   │            │
│  │   (Vercel)      │  │   (Vercel)      │  │  (Shared Folders)│           │
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘            │
└───────────┼─────────────────────┼─────────────────────┼─────────────────────┘
            │                     │                     │
            ▼                     ▼                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              API GATEWAY                                     │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                    FastAPI Application (Railway)                      │  │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐        │  │
│  │  │Engagements │ │Deliverables│ │  Council   │ │ Knowledge  │        │  │
│  │  │    API     │ │    API     │ │    API     │ │    API     │        │  │
│  │  └────────────┘ └────────────┘ └────────────┘ └────────────┘        │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
            │                     │                     │
            ▼                     ▼                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           ORCHESTRATION LAYER                                │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                      LLM Council Orchestrator                         │  │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐        │  │
│  │  │  Tier 1    │ │  Tier 2    │ │  Tier 3    │ │  Quality   │        │  │
│  │  │  (Draft)   │→│ (Review)   │→│(Synthesis) │→│ (Validate) │        │  │
│  │  └────────────┘ └────────────┘ └────────────┘ └────────────┘        │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                         Subagent Manager                              │  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │  │
│  │  │Discovery │ │Landscape │ │Use Case  │ │Solution  │ │   POC    │  │  │
│  │  │  Agent   │ │ Analyst  │ │Architect │ │Designer  │ │ Planner  │  │  │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘  │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
            │                     │                     │
            ▼                     ▼                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                             MODEL LAYER                                      │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐           │
│  │ Opus 4.5   │  │ Gemini 3   │  │  GPT 5.2   │  │  Kimi K2   │           │
│  │(Anthropic) │  │  (Google)  │  │ (OpenAI)   │  │(Moonshot)  │           │
│  └────────────┘  └────────────┘  └────────────┘  └────────────┘           │
│                      via OpenRouter API                                     │
└─────────────────────────────────────────────────────────────────────────────┘
            │                     │                     │
            ▼                     ▼                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              DATA LAYER                                      │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                        Supabase Platform                              │  │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐        │  │
│  │  │ PostgreSQL │ │  pgvector  │ │    Auth    │ │  Storage   │        │  │
│  │  │   (Data)   │ │(Embeddings)│ │   (JWT)    │ │  (Files)   │        │  │
│  │  └────────────┘ └────────────┘ └────────────┘ └────────────┘        │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
            │                     │                     │
            ▼                     ▼                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          INTEGRATION LAYER                                   │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐           │
│  │Google Drive│  │    n8n     │  │ LlamaIndex │  │  OpenRouter│           │
│  │    API     │  │ (Workflows)│  │   (RAG)    │  │  (Gateway) │           │
│  └────────────┘  └────────────┘  └────────────┘  └────────────┘           │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Client Layer

#### Web Dashboard (Consultant)
- **Technology**: Next.js 14+ on Vercel
- **Purpose**: Primary interface for consultants
- **Features**:
  - Engagement management
  - Phase workflows
  - Deliverable generation/review
  - Quality metrics
  - Cost tracking

#### Client Portal
- **Technology**: Next.js 14+ on Vercel (same app, role-based views)
- **Purpose**: Client-facing interface
- **Features**:
  - Engagement overview
  - Deliverable viewing
  - Document upload
  - Feedback submission
  - Milestone approvals

#### Google Drive Integration
- **Purpose**: Client document exchange
- **Structure**: Standardized folder hierarchy per engagement
- **Sync**: Bi-directional via n8n workflows

### 2. API Gateway

#### FastAPI Application
- **Hosting**: Railway
- **Features**:
  - RESTful endpoints
  - JWT authentication (Supabase Auth)
  - Request validation (Pydantic)
  - Rate limiting
  - Logging/tracing

#### API Modules
```
/api
├── /engagements      # CRUD, phase management
├── /deliverables     # Generation, versions, downloads
├── /council          # LLM orchestration triggers
├── /knowledge        # RAG queries, document management
├── /users            # User management
└── /admin            # System configuration
```

### 3. Orchestration Layer

#### LLM Council Orchestrator
```python
class CouncilOrchestrator:
    """
    Manages multi-model orchestration with tiered execution.
    """
    
    def execute(self, task: Task) -> CouncilResult:
        # Determine tier based on task type and importance
        tier = self.determine_tier(task)
        
        if tier == 1:
            # Single model draft
            result = self.tier1_draft(task)
        elif tier == 2:
            # Draft + review
            draft = self.tier1_draft(task)
            result = self.tier2_review(draft, task)
        else:
            # Full council
            draft = self.tier1_draft(task)
            reviews = self.tier2_review(draft, task)
            result = self.tier3_synthesize(draft, reviews, task)
        
        # Always validate
        return self.quality_check(result, task)
```

#### Dynamic Chairman Selection
```python
CHAIRMAN_RULES = {
    "strategy": "claude-opus-4.5",      # Strategic synthesis
    "technical": "gpt-5.2",             # Technical precision
    "research": "gemini-3-pro",         # Broad research
    "creative": "claude-opus-4.5",      # Creative work
    "default": "claude-opus-4.5"        # Fallback
}

def select_chairman(task: Task) -> str:
    task_type = classify_task(task)
    return CHAIRMAN_RULES.get(task_type, CHAIRMAN_RULES["default"])
```

#### Subagent Manager
- Routes tasks to appropriate subagents
- Manages subagent context and state
- Coordinates multi-subagent workflows
- Handles subagent communication

### 4. Model Layer

#### OpenRouter Integration
- Single API for all models
- Automatic fallback
- Cost tracking per request
- Token counting

#### Model Configuration
```python
MODELS = {
    "claude-opus-4.5": {
        "id": "anthropic/claude-opus-4.5",
        "strengths": ["reasoning", "synthesis", "creative"],
        "max_tokens": 200000,
        "cost_per_1k_input": 0.015,
        "cost_per_1k_output": 0.075
    },
    "gemini-3-pro": {
        "id": "google/gemini-3-pro",
        "strengths": ["research", "breadth", "speed"],
        "max_tokens": 1000000,
        "cost_per_1k_input": 0.00125,
        "cost_per_1k_output": 0.005
    },
    "gpt-5.2": {
        "id": "openai/gpt-5.2",
        "strengths": ["technical", "precision", "coding"],
        "max_tokens": 128000,
        "cost_per_1k_input": 0.01,
        "cost_per_1k_output": 0.03
    },
    "kimi-k2": {
        "id": "moonshot/kimi-k2-thinking",
        "strengths": ["reasoning", "chain-of-thought"],
        "max_tokens": 128000,
        "cost_per_1k_input": 0.008,
        "cost_per_1k_output": 0.024
    }
}
```

### 5. Data Layer

#### Supabase PostgreSQL
- **Core Data**: Organizations, users, engagements, phases, deliverables
- **AI Operations**: Runs, prompts, costs
- **Knowledge Base**: Documents, chunks, embeddings

#### pgvector
- Semantic similarity search
- Metadata filtering
- Quality-weighted retrieval

#### Row Level Security
```sql
-- Users see only their organization's data
CREATE POLICY org_isolation ON engagements
    USING (organization_id IN (
        SELECT organization_id FROM users WHERE id = auth.uid()
    ));
```

### 6. Integration Layer

#### Google Drive Sync Flow
```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│ Google Drive│────>│     n8n     │────>│  Mastermind │
│  (Webhook)  │     │  (Process)  │     │    API      │
└─────────────┘     └─────────────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │ LlamaIndex  │
                    │  Ingestion  │
                    └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │  pgvector   │
                    │  Storage    │
                    └─────────────┘
```

#### n8n Workflows
1. **Client Upload Sync**: Google Drive webhook → Download → Ingest → Index
2. **Deliverable Export**: Generate → Upload to Drive → Notify client
3. **Scheduled Knowledge Sync**: Daily refresh of templates/examples

#### LlamaIndex RAG Pipeline
```python
class MastermindRAG:
    def __init__(self):
        self.embed_model = OpenAIEmbedding(model="text-embedding-3-small")
        self.vector_store = SupabaseVectorStore(
            postgres_connection_string=SUPABASE_URL,
            collection_name="mastermind_knowledge"
        )
    
    def ingest(self, document: Document, metadata: Dict):
        # Chunk with overlap
        nodes = self.chunker.get_nodes_from_documents([document])
        
        # Add metadata
        for node in nodes:
            node.metadata.update(metadata)
        
        # Embed and store
        self.vector_store.add(nodes)
    
    def retrieve(
        self,
        query: str,
        engagement_id: Optional[str] = None,
        phase: Optional[str] = None,
        top_k: int = 10
    ) -> List[NodeWithScore]:
        # Build filters
        filters = MetadataFilters(filters=[])
        if engagement_id:
            filters.filters.append(
                MetadataFilter(key="engagement_id", value=engagement_id)
            )
        if phase:
            filters.filters.append(
                MetadataFilter(key="phase", value=phase)
            )
        
        # Query with reranking by quality_weight
        return self.retriever.retrieve(
            query,
            filters=filters,
            top_k=top_k
        )
```

## Data Flow Diagrams

### Deliverable Generation Flow

```
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│  User    │────>│   API    │────>│ Council  │────>│ Subagent │
│ Request  │     │ Gateway  │     │Orchestrator│   │ Execution│
└──────────┘     └──────────┘     └──────────┘     └──────────┘
                                                        │
     ┌──────────────────────────────────────────────────┘
     │
     ▼
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│   RAG    │────>│  Tier 1  │────>│  Tier 2  │────>│  Tier 3  │
│ Retrieval│     │  Draft   │     │  Review  │     │ Synthesis│
└──────────┘     └──────────┘     └──────────┘     └──────────┘
                                                        │
     ┌──────────────────────────────────────────────────┘
     │
     ▼
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│ Quality  │────>│ Generate │────>│  Store   │────>│  Notify  │
│  Check   │     │PDF/PPTX  │     │ & Sync   │     │  User    │
└──────────┘     └──────────┘     └──────────┘     └──────────┘
```

### Document Ingestion Flow

```
┌──────────────┐
│ Google Drive │
│   Upload     │
└──────┬───────┘
       │
       ▼
┌──────────────┐     ┌──────────────┐
│   Webhook    │────>│     n8n      │
│   Trigger    │     │   Workflow   │
└──────────────┘     └──────┬───────┘
                            │
       ┌────────────────────┼────────────────────┐
       │                    │                    │
       ▼                    ▼                    ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Download   │     │   Extract    │     │    Parse     │
│    File      │     │   Metadata   │     │   Content    │
└──────────────┘     └──────────────┘     └──────────────┘
                            │
                            ▼
                     ┌──────────────┐
                     │  LlamaIndex  │
                     │   Chunking   │
                     └──────┬───────┘
                            │
       ┌────────────────────┼────────────────────┐
       │                    │                    │
       ▼                    ▼                    ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Generate   │     │    Store     │     │    Store     │
│  Embeddings  │     │   Chunks     │     │   Document   │
└──────────────┘     └──────────────┘     └──────────────┘
       │
       ▼
┌──────────────┐
│   pgvector   │
│    Index     │
└──────────────┘
```

## Security Architecture

### Authentication Flow

```
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│  Client  │────>│ Supabase │────>│   JWT    │────>│   API    │
│  Login   │     │   Auth   │     │  Token   │     │ Request  │
└──────────┘     └──────────┘     └──────────┘     └──────────┘
                      │
                      ▼
               ┌──────────────┐
               │     RLS      │
               │  Policies    │
               └──────────────┘
```

### Data Isolation

```
Organization A                    Organization B
┌────────────────┐               ┌────────────────┐
│ Engagements    │               │ Engagements    │
│ ├── Eng 1      │               │ ├── Eng 3      │
│ └── Eng 2      │               │ └── Eng 4      │
│                │               │                │
│ Users          │               │ Users          │
│ ├── Alice      │               │ ├── Charlie    │
│ └── Bob        │               │ └── Diana      │
│                │               │                │
│ Documents      │  ISOLATED     │ Documents      │
│ (via RLS)      │◄────────────►│ (via RLS)      │
└────────────────┘               └────────────────┘
```

## Deployment Architecture

### Production

```
┌─────────────────────────────────────────────────────────────────┐
│                          Vercel                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                    Next.js Frontend                      │   │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐    │   │
│  │  │ Static  │  │  SSR    │  │  API    │  │  Edge   │    │   │
│  │  │ Assets  │  │ Pages   │  │ Routes  │  │Functions│    │   │
│  │  └─────────┘  └─────────┘  └─────────┘  └─────────┘    │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                          Railway                                 │
│  ┌─────────────────────────┐  ┌─────────────────────────┐      │
│  │   FastAPI Backend       │  │      n8n                │      │
│  │   (Auto-scaling)        │  │   (Workflows)           │      │
│  └─────────────────────────┘  └─────────────────────────┘      │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                         Supabase                                 │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐           │
│  │   DB    │  │ pgvector│  │  Auth   │  │ Storage │           │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘           │
└─────────────────────────────────────────────────────────────────┘
```

### Local Development

```yaml
# docker-compose.yml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - SUPABASE_URL=${SUPABASE_URL}
      - OPENROUTER_API_KEY=${OPENROUTER_API_KEY}
    volumes:
      - ./backend:/app
  
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_SUPABASE_URL=${SUPABASE_URL}
    volumes:
      - ./frontend:/app
  
  n8n:
    image: n8nio/n8n
    ports:
      - "5678:5678"
    volumes:
      - ./n8n:/home/node/.n8n
```

## Scalability Considerations

### Horizontal Scaling
- **Backend**: Railway auto-scaling based on CPU/memory
- **Frontend**: Vercel edge functions
- **Database**: Supabase connection pooling

### Rate Limiting
```python
# Per-user limits
RATE_LIMITS = {
    "council_full": "10/hour",
    "council_tier1": "100/hour",
    "rag_query": "1000/hour",
    "deliverable_generate": "20/hour"
}
```

### Cost Optimization
- Cache common RAG queries
- Batch embedding generation
- Use cheaper models for simple tasks
- Implement token budgets per engagement
