# DATA_MODEL.md - Supabase Schema Specification

## Overview

This document defines the complete data model for Mastermind, implemented in Supabase PostgreSQL with pgvector extension for RAG capabilities.

## Schema Diagram

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   organizations │────<│      users      │────<│  user_roles     │
└─────────────────┘     └─────────────────┘     └─────────────────┘
         │
         │
         ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   engagements   │────<│     phases      │────<│  deliverables   │
└─────────────────┘     └─────────────────┘     └─────────────────┘
         │                      │                       │
         │                      │                       │
         ▼                      ▼                       ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  gdrive_folders │     │   ai_runs       │     │ deliverable_    │
└─────────────────┘     └─────────────────┘     │    versions     │
                                                └─────────────────┘

┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   documents     │────<│     chunks      │     │   embeddings    │
└─────────────────┘     └─────────────────┘     │   (pgvector)    │
                                                └─────────────────┘

┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   templates     │     │    examples     │     │  instructions   │
└─────────────────┘     └─────────────────┘     └─────────────────┘

┌─────────────────┐     ┌─────────────────┐
│  prompt_versions│     │ engagement_     │
└─────────────────┘     │   summaries     │
                        └─────────────────┘
```

## Core Tables

### organizations

Client organizations.

```sql
CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    industry TEXT,
    company_size TEXT, -- 'startup', 'smb', 'mid-market', 'enterprise'
    website TEXT,
    logo_url TEXT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_organizations_industry ON organizations(industry);
```

### users

Platform users (consultants, client stakeholders, admins).

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY REFERENCES auth.users(id),
    email TEXT UNIQUE NOT NULL,
    full_name TEXT,
    avatar_url TEXT,
    organization_id UUID REFERENCES organizations(id),
    role TEXT NOT NULL DEFAULT 'viewer', -- 'admin', 'consultant', 'client', 'viewer'
    preferences JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_users_organization ON users(organization_id);
CREATE INDEX idx_users_role ON users(role);
```

### engagements

AI Accelerator engagements with clients.

```sql
CREATE TABLE engagements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    name TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'draft', 
    -- 'draft', 'active', 'paused', 'completed', 'archived'
    
    -- Timing
    start_date DATE,
    target_end_date DATE,
    actual_end_date DATE,
    
    -- Current state
    current_phase TEXT DEFAULT 'ignite',
    -- 'ignite', 'navigate', 'architect', 'accelerate', 'codify'
    
    -- Team
    lead_consultant_id UUID REFERENCES users(id),
    
    -- Google Drive
    gdrive_folder_id TEXT, -- Root folder ID
    gdrive_folder_url TEXT,
    
    -- Metrics
    total_cost DECIMAL(10,2) DEFAULT 0,
    total_ai_runs INTEGER DEFAULT 0,
    
    -- Configuration
    config JSONB DEFAULT '{}',
    -- e.g., { "council_enabled": true, "auto_approve": false }
    
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_engagements_organization ON engagements(organization_id);
CREATE INDEX idx_engagements_status ON engagements(status);
CREATE INDEX idx_engagements_current_phase ON engagements(current_phase);
```

### phases

Phase instances within an engagement.

```sql
CREATE TABLE phases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    engagement_id UUID NOT NULL REFERENCES engagements(id) ON DELETE CASCADE,
    
    phase_type TEXT NOT NULL,
    -- 'ignite', 'navigate', 'architect', 'accelerate', 'codify'
    
    status TEXT NOT NULL DEFAULT 'pending',
    -- 'pending', 'in_progress', 'review', 'approved', 'completed'
    
    -- Timing
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    
    -- Approval
    approved_by UUID REFERENCES users(id),
    approved_at TIMESTAMPTZ,
    approval_notes TEXT,
    
    -- Metrics
    total_cost DECIMAL(10,2) DEFAULT 0,
    total_ai_runs INTEGER DEFAULT 0,
    
    -- Google Drive folders
    gdrive_inputs_folder_id TEXT,
    gdrive_outputs_folder_id TEXT,
    
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    
    UNIQUE(engagement_id, phase_type)
);

CREATE INDEX idx_phases_engagement ON phases(engagement_id);
CREATE INDEX idx_phases_status ON phases(status);
```

### deliverables

Generated deliverables for each phase.

```sql
CREATE TABLE deliverables (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    phase_id UUID NOT NULL REFERENCES phases(id) ON DELETE CASCADE,
    engagement_id UUID NOT NULL REFERENCES engagements(id) ON DELETE CASCADE,
    
    -- Identification
    deliverable_type TEXT NOT NULL,
    -- 'ai_readiness_assessment', 'state_of_play', 'use_case_portfolio',
    -- 'impact_effort_matrix', 'poc_roadmap', 'workflow_blueprint',
    -- 'architecture_diagram', 'governance_framework', 'final_blueprint'
    
    title TEXT NOT NULL,
    description TEXT,
    
    -- Status
    status TEXT NOT NULL DEFAULT 'draft',
    -- 'draft', 'generating', 'review', 'approved', 'final'
    
    -- Content (structured JSON that feeds PDF/PPTX/artifact generation)
    content JSONB,
    
    -- Generated files
    pdf_storage_path TEXT,
    pptx_storage_path TEXT,
    artifact_url TEXT,
    
    -- Google Drive
    gdrive_file_id TEXT,
    gdrive_file_url TEXT,
    
    -- Version tracking
    version INTEGER DEFAULT 1,
    
    -- Quality
    quality_score DECIMAL(3,2), -- 0.00 to 1.00
    feedback TEXT,
    
    -- Generation metadata
    generated_by_run_id UUID, -- References ai_runs
    generation_cost DECIMAL(10,4),
    
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_deliverables_phase ON deliverables(phase_id);
CREATE INDEX idx_deliverables_engagement ON deliverables(engagement_id);
CREATE INDEX idx_deliverables_type ON deliverables(deliverable_type);
CREATE INDEX idx_deliverables_status ON deliverables(status);
```

### deliverable_versions

Version history for deliverables.

```sql
CREATE TABLE deliverable_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    deliverable_id UUID NOT NULL REFERENCES deliverables(id) ON DELETE CASCADE,
    
    version INTEGER NOT NULL,
    content JSONB NOT NULL,
    
    -- Files at this version
    pdf_storage_path TEXT,
    pptx_storage_path TEXT,
    
    -- What changed
    change_summary TEXT,
    changed_by UUID REFERENCES users(id),
    
    -- Generation info
    generated_by_run_id UUID,
    prompt_version_id UUID REFERENCES prompt_versions(id),
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    
    UNIQUE(deliverable_id, version)
);

CREATE INDEX idx_deliverable_versions_deliverable ON deliverable_versions(deliverable_id);
```

## AI Operations Tables

### ai_runs

Every AI operation is logged.

```sql
CREATE TABLE ai_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Context
    engagement_id UUID REFERENCES engagements(id),
    phase_id UUID REFERENCES phases(id),
    deliverable_id UUID REFERENCES deliverables(id),
    
    -- Run type
    run_type TEXT NOT NULL,
    -- 'council_full', 'council_tier1', 'council_tier2', 'council_tier3',
    -- 'single_model', 'review', 'synthesis', 'quality_check'
    
    -- Models involved
    models_used TEXT[] NOT NULL,
    chairman_model TEXT,
    
    -- Prompt tracking
    prompt_version_id UUID REFERENCES prompt_versions(id),
    system_prompt TEXT,
    user_prompt TEXT,
    
    -- Inputs/Outputs
    input_context JSONB, -- RAG context provided
    raw_outputs JSONB, -- All model outputs
    final_output TEXT,
    
    -- Metrics
    total_input_tokens INTEGER,
    total_output_tokens INTEGER,
    total_cost DECIMAL(10,6),
    latency_ms INTEGER,
    
    -- Quality
    quality_score DECIMAL(3,2),
    quality_feedback TEXT,
    
    -- Status
    status TEXT NOT NULL DEFAULT 'pending',
    -- 'pending', 'running', 'completed', 'failed'
    error_message TEXT,
    
    -- Debugging
    trace_id TEXT,
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

CREATE INDEX idx_ai_runs_engagement ON ai_runs(engagement_id);
CREATE INDEX idx_ai_runs_phase ON ai_runs(phase_id);
CREATE INDEX idx_ai_runs_deliverable ON ai_runs(deliverable_id);
CREATE INDEX idx_ai_runs_type ON ai_runs(run_type);
CREATE INDEX idx_ai_runs_created ON ai_runs(created_at DESC);
```

### prompt_versions

Versioned prompts for reproducibility.

```sql
CREATE TABLE prompt_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Identification
    prompt_key TEXT NOT NULL, -- e.g., 'discovery_agent.stakeholder_synthesis'
    version INTEGER NOT NULL,
    
    -- Content
    system_prompt TEXT NOT NULL,
    user_prompt_template TEXT, -- With {{placeholders}}
    
    -- Metadata
    description TEXT,
    change_notes TEXT,
    
    -- Which subagent/task this is for
    subagent TEXT,
    task_type TEXT,
    
    -- Status
    is_active BOOLEAN DEFAULT FALSE,
    
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    
    UNIQUE(prompt_key, version)
);

CREATE INDEX idx_prompt_versions_key ON prompt_versions(prompt_key);
CREATE INDEX idx_prompt_versions_active ON prompt_versions(is_active) WHERE is_active = TRUE;
```

## Knowledge Base Tables

### documents

Source documents (client uploads, templates, examples).

```sql
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Source
    source_type TEXT NOT NULL,
    -- 'client_upload', 'template', 'example', 'instruction'
    
    -- Location
    gdrive_file_id TEXT,
    gdrive_folder_id TEXT,
    storage_path TEXT,
    
    -- Identification
    filename TEXT NOT NULL,
    file_type TEXT, -- 'pdf', 'docx', 'pptx', 'md', 'txt'
    file_size_bytes INTEGER,
    
    -- Context (for scoped retrieval)
    engagement_id UUID REFERENCES engagements(id),
    phase TEXT,
    deliverable_type TEXT,
    
    -- For examples
    quality_weight DECIMAL(3,2) DEFAULT 1.0, -- 0.3 to 1.0
    
    -- Metadata
    title TEXT,
    description TEXT,
    tags TEXT[],
    
    -- Processing status
    processing_status TEXT DEFAULT 'pending',
    -- 'pending', 'processing', 'completed', 'failed'
    chunk_count INTEGER,
    
    -- Industry/size for example matching
    industry TEXT,
    company_size TEXT,
    
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_documents_source_type ON documents(source_type);
CREATE INDEX idx_documents_engagement ON documents(engagement_id);
CREATE INDEX idx_documents_phase ON documents(phase);
CREATE INDEX idx_documents_deliverable_type ON documents(deliverable_type);
CREATE INDEX idx_documents_quality_weight ON documents(quality_weight DESC);
```

### chunks

Document chunks for RAG retrieval.

```sql
CREATE TABLE chunks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    
    -- Content
    content TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    
    -- Metadata (inherited + chunk-specific)
    metadata JSONB DEFAULT '{}',
    
    -- For retrieval
    engagement_id UUID REFERENCES engagements(id),
    phase TEXT,
    deliverable_type TEXT,
    source_type TEXT,
    quality_weight DECIMAL(3,2) DEFAULT 1.0,
    
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_chunks_document ON chunks(document_id);
CREATE INDEX idx_chunks_engagement ON chunks(engagement_id);
CREATE INDEX idx_chunks_phase ON chunks(phase);
CREATE INDEX idx_chunks_deliverable_type ON chunks(deliverable_type);
```

### embeddings (pgvector)

Vector embeddings for semantic search.

```sql
-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE embeddings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    chunk_id UUID NOT NULL REFERENCES chunks(id) ON DELETE CASCADE,
    
    -- Vector (1536 dimensions for OpenAI ada-002, 1024 for others)
    embedding vector(1536) NOT NULL,
    
    -- Model used
    embedding_model TEXT NOT NULL,
    
    -- Denormalized for efficient filtering
    engagement_id UUID REFERENCES engagements(id),
    phase TEXT,
    deliverable_type TEXT,
    source_type TEXT,
    quality_weight DECIMAL(3,2) DEFAULT 1.0,
    
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- HNSW index for fast similarity search
CREATE INDEX idx_embeddings_vector ON embeddings 
USING hnsw (embedding vector_cosine_ops);

CREATE INDEX idx_embeddings_engagement ON embeddings(engagement_id);
CREATE INDEX idx_embeddings_phase ON embeddings(phase);
CREATE INDEX idx_embeddings_source_type ON embeddings(source_type);
```

## Learning & Feedback Tables

### engagement_summaries

Post-phase and post-engagement learnings.

```sql
CREATE TABLE engagement_summaries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    engagement_id UUID NOT NULL REFERENCES engagements(id),
    phase_id UUID REFERENCES phases(id),
    
    summary_type TEXT NOT NULL,
    -- 'phase_completion', 'engagement_completion', 'retrospective'
    
    -- Content
    summary_content JSONB NOT NULL,
    /*
    {
        "quantitative_metrics": {
            "duration_days": 7,
            "total_cost": 125.50,
            "ai_runs_count": 45,
            "deliverables_generated": 3
        },
        "qualitative_learnings": [
            "Client preferred more visual architecture diagrams",
            "Impact/Effort scoring needed more granular criteria"
        ],
        "prompt_improvements": [
            {"prompt_key": "...", "suggestion": "..."}
        ],
        "template_updates": [
            {"template": "...", "recommendation": "..."}
        ],
        "client_feedback": {
            "nps_score": 8,
            "comments": "..."
        }
    }
    */
    
    -- For RAG (this summary becomes retrievable)
    is_indexed BOOLEAN DEFAULT FALSE,
    
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_engagement_summaries_engagement ON engagement_summaries(engagement_id);
CREATE INDEX idx_engagement_summaries_type ON engagement_summaries(summary_type);
```

## Google Drive Integration

### gdrive_sync_log

Track synchronization with Google Drive.

```sql
CREATE TABLE gdrive_sync_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- What was synced
    gdrive_file_id TEXT NOT NULL,
    gdrive_folder_id TEXT,
    filename TEXT,
    
    -- Context
    engagement_id UUID REFERENCES engagements(id),
    phase TEXT,
    
    -- Sync details
    sync_type TEXT NOT NULL, -- 'webhook', 'scheduled', 'manual'
    sync_status TEXT NOT NULL, -- 'success', 'failed', 'skipped'
    
    -- Result
    document_id UUID REFERENCES documents(id),
    error_message TEXT,
    
    -- Timing
    synced_at TIMESTAMPTZ DEFAULT NOW(),
    processing_time_ms INTEGER
);

CREATE INDEX idx_gdrive_sync_file ON gdrive_sync_log(gdrive_file_id);
CREATE INDEX idx_gdrive_sync_engagement ON gdrive_sync_log(engagement_id);
CREATE INDEX idx_gdrive_sync_time ON gdrive_sync_log(synced_at DESC);
```

## Row Level Security (RLS)

```sql
-- Enable RLS on all tables
ALTER TABLE organizations ENABLE ROW LEVEL SECURITY;
ALTER TABLE engagements ENABLE ROW LEVEL SECURITY;
ALTER TABLE phases ENABLE ROW LEVEL SECURITY;
ALTER TABLE deliverables ENABLE ROW LEVEL SECURITY;
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_runs ENABLE ROW LEVEL SECURITY;

-- Example policy: Users can only see their organization's engagements
CREATE POLICY engagement_org_policy ON engagements
    FOR ALL
    USING (
        organization_id IN (
            SELECT organization_id FROM users WHERE id = auth.uid()
        )
        OR
        EXISTS (
            SELECT 1 FROM users WHERE id = auth.uid() AND role = 'admin'
        )
    );

-- Example policy: Consultants can see all engagements they lead
CREATE POLICY engagement_consultant_policy ON engagements
    FOR SELECT
    USING (
        lead_consultant_id = auth.uid()
        OR
        EXISTS (
            SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant')
        )
    );
```

## Functions

### Semantic search function

```sql
CREATE OR REPLACE FUNCTION search_embeddings(
    query_embedding vector(1536),
    match_count INT DEFAULT 10,
    filter_engagement_id UUID DEFAULT NULL,
    filter_phase TEXT DEFAULT NULL,
    filter_deliverable_type TEXT DEFAULT NULL,
    filter_source_types TEXT[] DEFAULT NULL
)
RETURNS TABLE (
    chunk_id UUID,
    content TEXT,
    similarity FLOAT,
    metadata JSONB,
    quality_weight DECIMAL
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT 
        e.chunk_id,
        c.content,
        1 - (e.embedding <=> query_embedding) AS similarity,
        c.metadata,
        e.quality_weight
    FROM embeddings e
    JOIN chunks c ON c.id = e.chunk_id
    WHERE 
        (filter_engagement_id IS NULL OR e.engagement_id = filter_engagement_id)
        AND (filter_phase IS NULL OR e.phase = filter_phase)
        AND (filter_deliverable_type IS NULL OR e.deliverable_type = filter_deliverable_type)
        AND (filter_source_types IS NULL OR e.source_type = ANY(filter_source_types))
    ORDER BY 
        e.embedding <=> query_embedding,
        e.quality_weight DESC
    LIMIT match_count;
END;
$$;
```

### Cost aggregation function

```sql
CREATE OR REPLACE FUNCTION get_engagement_costs(p_engagement_id UUID)
RETURNS TABLE (
    total_cost DECIMAL,
    cost_by_phase JSONB,
    cost_by_model JSONB,
    run_count INTEGER
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT 
        SUM(total_cost)::DECIMAL AS total_cost,
        jsonb_object_agg(
            COALESCE(p.phase_type, 'unassigned'),
            phase_cost
        ) AS cost_by_phase,
        jsonb_object_agg(
            model,
            model_cost
        ) AS cost_by_model,
        COUNT(*)::INTEGER AS run_count
    FROM ai_runs ar
    LEFT JOIN phases p ON p.id = ar.phase_id
    WHERE ar.engagement_id = p_engagement_id
    GROUP BY ar.engagement_id;
END;
$$;
```

## Triggers

### Update timestamps

```sql
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply to all tables with updated_at
CREATE TRIGGER update_organizations_timestamp
    BEFORE UPDATE ON organizations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_engagements_timestamp
    BEFORE UPDATE ON engagements
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

-- ... repeat for other tables
```

### Aggregate costs to engagement

```sql
CREATE OR REPLACE FUNCTION aggregate_ai_run_costs()
RETURNS TRIGGER AS $$
BEGIN
    -- Update engagement totals
    IF NEW.engagement_id IS NOT NULL THEN
        UPDATE engagements SET
            total_cost = total_cost + COALESCE(NEW.total_cost, 0),
            total_ai_runs = total_ai_runs + 1
        WHERE id = NEW.engagement_id;
    END IF;
    
    -- Update phase totals
    IF NEW.phase_id IS NOT NULL THEN
        UPDATE phases SET
            total_cost = total_cost + COALESCE(NEW.total_cost, 0),
            total_ai_runs = total_ai_runs + 1
        WHERE id = NEW.phase_id;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_aggregate_costs
    AFTER INSERT ON ai_runs
    FOR EACH ROW EXECUTE FUNCTION aggregate_ai_run_costs();
```

## Migration Order

1. Enable extensions (`vector`)
2. Core tables (`organizations`, `users`)
3. Engagement tables (`engagements`, `phases`, `deliverables`, `deliverable_versions`)
4. AI operations (`ai_runs`, `prompt_versions`)
5. Knowledge base (`documents`, `chunks`, `embeddings`)
6. Learning (`engagement_summaries`)
7. Integration (`gdrive_sync_log`)
8. Functions and triggers
9. RLS policies
10. Indexes
