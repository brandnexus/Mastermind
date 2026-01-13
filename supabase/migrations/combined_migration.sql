-- ========== 001_extensions.sql ==========

-- Migration 001: Enable PostgreSQL Extensions
-- Run this first in Supabase SQL Editor

-- Enable pgvector for embeddings and semantic search
CREATE EXTENSION IF NOT EXISTS vector;

-- Enable UUID generation
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";


-- ========== 002_core_tables.sql ==========

-- Migration 002: Core Tables (organizations, users)
-- Run after 001_extensions.sql

-- Organizations table
CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    industry TEXT,
    company_size TEXT,
    website TEXT,
    logo_url TEXT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_organizations_industry ON organizations(industry);

-- Users table
CREATE TABLE users (
    id UUID PRIMARY KEY REFERENCES auth.users(id),
    email TEXT UNIQUE NOT NULL,
    full_name TEXT,
    avatar_url TEXT,
    organization_id UUID REFERENCES organizations(id),
    role TEXT NOT NULL DEFAULT 'viewer',
    preferences JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_users_organization ON users(organization_id);
CREATE INDEX idx_users_role ON users(role);


-- ========== 003_engagements.sql ==========

-- Migration 003: Engagement Tables
-- Run after 002_core_tables.sql

-- Engagements table
CREATE TABLE engagements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    name TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'draft',
    start_date DATE,
    target_end_date DATE,
    actual_end_date DATE,
    current_phase TEXT DEFAULT 'ignite',
    lead_consultant_id UUID REFERENCES users(id),
    gdrive_folder_id TEXT,
    gdrive_folder_url TEXT,
    total_cost DECIMAL(10,2) DEFAULT 0,
    total_ai_runs INTEGER DEFAULT 0,
    config JSONB DEFAULT '{}',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_engagements_organization ON engagements(organization_id);
CREATE INDEX idx_engagements_status ON engagements(status);
CREATE INDEX idx_engagements_current_phase ON engagements(current_phase);

-- Phases table
CREATE TABLE phases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    engagement_id UUID NOT NULL REFERENCES engagements(id) ON DELETE CASCADE,
    phase_type TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    approved_by UUID REFERENCES users(id),
    approved_at TIMESTAMPTZ,
    approval_notes TEXT,
    total_cost DECIMAL(10,2) DEFAULT 0,
    total_ai_runs INTEGER DEFAULT 0,
    gdrive_inputs_folder_id TEXT,
    gdrive_outputs_folder_id TEXT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(engagement_id, phase_type)
);

CREATE INDEX idx_phases_engagement ON phases(engagement_id);
CREATE INDEX idx_phases_status ON phases(status);

-- Deliverables table
CREATE TABLE deliverables (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    phase_id UUID NOT NULL REFERENCES phases(id) ON DELETE CASCADE,
    engagement_id UUID NOT NULL REFERENCES engagements(id) ON DELETE CASCADE,
    deliverable_type TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'draft',
    content JSONB,
    pdf_storage_path TEXT,
    pptx_storage_path TEXT,
    artifact_url TEXT,
    gdrive_file_id TEXT,
    gdrive_file_url TEXT,
    version INTEGER DEFAULT 1,
    quality_score DECIMAL(3,2),
    feedback TEXT,
    generated_by_run_id UUID,
    generation_cost DECIMAL(10,4),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_deliverables_phase ON deliverables(phase_id);
CREATE INDEX idx_deliverables_engagement ON deliverables(engagement_id);
CREATE INDEX idx_deliverables_type ON deliverables(deliverable_type);
CREATE INDEX idx_deliverables_status ON deliverables(status);

-- Deliverable versions table
CREATE TABLE deliverable_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    deliverable_id UUID NOT NULL REFERENCES deliverables(id) ON DELETE CASCADE,
    version INTEGER NOT NULL,
    content JSONB NOT NULL,
    pdf_storage_path TEXT,
    pptx_storage_path TEXT,
    change_summary TEXT,
    changed_by UUID REFERENCES users(id),
    generated_by_run_id UUID,
    prompt_version_id UUID,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(deliverable_id, version)
);

CREATE INDEX idx_deliverable_versions_deliverable ON deliverable_versions(deliverable_id);


-- ========== 004_ai_operations.sql ==========

-- Migration 004: AI Operations Tables
-- Run after 003_engagements.sql

-- Prompt versions table
CREATE TABLE prompt_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    prompt_key TEXT NOT NULL,
    version INTEGER NOT NULL,
    system_prompt TEXT NOT NULL,
    user_prompt_template TEXT,
    description TEXT,
    change_notes TEXT,
    subagent TEXT,
    task_type TEXT,
    is_active BOOLEAN DEFAULT FALSE,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(prompt_key, version)
);

CREATE INDEX idx_prompt_versions_key ON prompt_versions(prompt_key);
CREATE INDEX idx_prompt_versions_active ON prompt_versions(is_active) WHERE is_active = TRUE;

-- Add FK to deliverable_versions
ALTER TABLE deliverable_versions
ADD CONSTRAINT fk_deliverable_versions_prompt
FOREIGN KEY (prompt_version_id) REFERENCES prompt_versions(id);

-- AI runs table
CREATE TABLE ai_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    engagement_id UUID REFERENCES engagements(id),
    phase_id UUID REFERENCES phases(id),
    deliverable_id UUID REFERENCES deliverables(id),
    run_type TEXT NOT NULL,
    models_used TEXT[] NOT NULL,
    chairman_model TEXT,
    prompt_version_id UUID REFERENCES prompt_versions(id),
    system_prompt TEXT,
    user_prompt TEXT,
    input_context JSONB,
    raw_outputs JSONB,
    final_output TEXT,
    total_input_tokens INTEGER,
    total_output_tokens INTEGER,
    total_cost DECIMAL(10,6),
    latency_ms INTEGER,
    quality_score DECIMAL(3,2),
    quality_feedback TEXT,
    status TEXT NOT NULL DEFAULT 'pending',
    error_message TEXT,
    trace_id TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

CREATE INDEX idx_ai_runs_engagement ON ai_runs(engagement_id);
CREATE INDEX idx_ai_runs_phase ON ai_runs(phase_id);
CREATE INDEX idx_ai_runs_deliverable ON ai_runs(deliverable_id);
CREATE INDEX idx_ai_runs_type ON ai_runs(run_type);
CREATE INDEX idx_ai_runs_created ON ai_runs(created_at DESC);

-- Update deliverables FK
ALTER TABLE deliverables
ADD CONSTRAINT fk_deliverables_ai_run
FOREIGN KEY (generated_by_run_id) REFERENCES ai_runs(id);

-- Update deliverable_versions FK
ALTER TABLE deliverable_versions
ADD CONSTRAINT fk_deliverable_versions_ai_run
FOREIGN KEY (generated_by_run_id) REFERENCES ai_runs(id);


-- ========== 005_knowledge_base.sql ==========

-- Migration 005: Knowledge Base Tables
-- Run after 004_ai_operations.sql

-- Documents table
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_type TEXT NOT NULL,
    gdrive_file_id TEXT,
    gdrive_folder_id TEXT,
    storage_path TEXT,
    filename TEXT NOT NULL,
    file_type TEXT,
    file_size_bytes INTEGER,
    engagement_id UUID REFERENCES engagements(id),
    phase TEXT,
    deliverable_type TEXT,
    quality_weight DECIMAL(3,2) DEFAULT 1.0,
    title TEXT,
    description TEXT,
    tags TEXT[],
    processing_status TEXT DEFAULT 'pending',
    chunk_count INTEGER,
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

-- Chunks table
CREATE TABLE chunks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    metadata JSONB DEFAULT '{}',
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

-- Embeddings table (with pgvector)
CREATE TABLE embeddings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    chunk_id UUID NOT NULL REFERENCES chunks(id) ON DELETE CASCADE,
    embedding vector(1536) NOT NULL,
    embedding_model TEXT NOT NULL,
    engagement_id UUID REFERENCES engagements(id),
    phase TEXT,
    deliverable_type TEXT,
    source_type TEXT,
    quality_weight DECIMAL(3,2) DEFAULT 1.0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_embeddings_vector ON embeddings
USING hnsw (embedding vector_cosine_ops);

CREATE INDEX idx_embeddings_engagement ON embeddings(engagement_id);
CREATE INDEX idx_embeddings_phase ON embeddings(phase);
CREATE INDEX idx_embeddings_source_type ON embeddings(source_type);

-- Engagement summaries table
CREATE TABLE engagement_summaries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    engagement_id UUID NOT NULL REFERENCES engagements(id),
    phase_id UUID REFERENCES phases(id),
    summary_type TEXT NOT NULL,
    summary_content JSONB NOT NULL,
    is_indexed BOOLEAN DEFAULT FALSE,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_engagement_summaries_engagement ON engagement_summaries(engagement_id);
CREATE INDEX idx_engagement_summaries_type ON engagement_summaries(summary_type);

-- Google Drive sync log
CREATE TABLE gdrive_sync_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    gdrive_file_id TEXT NOT NULL,
    gdrive_folder_id TEXT,
    filename TEXT,
    engagement_id UUID REFERENCES engagements(id),
    phase TEXT,
    sync_type TEXT NOT NULL,
    sync_status TEXT NOT NULL,
    document_id UUID REFERENCES documents(id),
    error_message TEXT,
    synced_at TIMESTAMPTZ DEFAULT NOW(),
    processing_time_ms INTEGER
);

CREATE INDEX idx_gdrive_sync_file ON gdrive_sync_log(gdrive_file_id);
CREATE INDEX idx_gdrive_sync_engagement ON gdrive_sync_log(engagement_id);
CREATE INDEX idx_gdrive_sync_time ON gdrive_sync_log(synced_at DESC);


-- ========== 006_functions.sql ==========

-- Migration 006: Database Functions and Triggers
-- Run after 005_knowledge_base.sql

-- Semantic search function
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

-- Update timestamp trigger function
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply update timestamp triggers
CREATE TRIGGER update_organizations_timestamp
    BEFORE UPDATE ON organizations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_users_timestamp
    BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_engagements_timestamp
    BEFORE UPDATE ON engagements
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_phases_timestamp
    BEFORE UPDATE ON phases
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_deliverables_timestamp
    BEFORE UPDATE ON deliverables
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_documents_timestamp
    BEFORE UPDATE ON documents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

-- Aggregate AI run costs to engagement/phase
CREATE OR REPLACE FUNCTION aggregate_ai_run_costs()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.engagement_id IS NOT NULL THEN
        UPDATE engagements SET
            total_cost = total_cost + COALESCE(NEW.total_cost, 0),
            total_ai_runs = total_ai_runs + 1
        WHERE id = NEW.engagement_id;
    END IF;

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


-- ========== 007_rls_policies.sql ==========

-- Migration 007: Row Level Security Policies
-- Run after 006_functions.sql

-- Enable RLS on all tables
ALTER TABLE organizations ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE engagements ENABLE ROW LEVEL SECURITY;
ALTER TABLE phases ENABLE ROW LEVEL SECURITY;
ALTER TABLE deliverables ENABLE ROW LEVEL SECURITY;
ALTER TABLE deliverable_versions ENABLE ROW LEVEL SECURITY;
ALTER TABLE prompt_versions ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE chunks ENABLE ROW LEVEL SECURITY;
ALTER TABLE embeddings ENABLE ROW LEVEL SECURITY;
ALTER TABLE engagement_summaries ENABLE ROW LEVEL SECURITY;
ALTER TABLE gdrive_sync_log ENABLE ROW LEVEL SECURITY;

-- Organizations: Users can see their own org, admins see all
CREATE POLICY org_select_policy ON organizations
    FOR SELECT USING (
        id IN (SELECT organization_id FROM users WHERE id = auth.uid())
        OR EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role = 'admin')
    );

CREATE POLICY org_insert_policy ON organizations
    FOR INSERT WITH CHECK (
        EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role = 'admin')
    );

CREATE POLICY org_update_policy ON organizations
    FOR UPDATE USING (
        EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role = 'admin')
    );

-- Users: Can see users in same org, admins see all
CREATE POLICY users_select_policy ON users
    FOR SELECT USING (
        organization_id IN (SELECT organization_id FROM users WHERE id = auth.uid())
        OR EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role = 'admin')
    );

-- Engagements: Org members and consultants can see
CREATE POLICY engagement_select_policy ON engagements
    FOR SELECT USING (
        organization_id IN (SELECT organization_id FROM users WHERE id = auth.uid())
        OR lead_consultant_id = auth.uid()
        OR EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
    );

CREATE POLICY engagement_insert_policy ON engagements
    FOR INSERT WITH CHECK (
        EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
    );

CREATE POLICY engagement_update_policy ON engagements
    FOR UPDATE USING (
        lead_consultant_id = auth.uid()
        OR EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role = 'admin')
    );

-- Phases: Same as engagements
CREATE POLICY phases_select_policy ON phases
    FOR SELECT USING (
        engagement_id IN (
            SELECT id FROM engagements WHERE
                organization_id IN (SELECT organization_id FROM users WHERE id = auth.uid())
                OR lead_consultant_id = auth.uid()
                OR EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
        )
    );

CREATE POLICY phases_all_policy ON phases
    FOR ALL USING (
        EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
    );

-- Deliverables: Same as phases
CREATE POLICY deliverables_select_policy ON deliverables
    FOR SELECT USING (
        engagement_id IN (
            SELECT id FROM engagements WHERE
                organization_id IN (SELECT organization_id FROM users WHERE id = auth.uid())
                OR lead_consultant_id = auth.uid()
                OR EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
        )
    );

CREATE POLICY deliverables_all_policy ON deliverables
    FOR ALL USING (
        EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
    );

-- AI Runs: Consultants and admins only
CREATE POLICY ai_runs_policy ON ai_runs
    FOR ALL USING (
        EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
    );

-- Documents: Based on engagement access
CREATE POLICY documents_select_policy ON documents
    FOR SELECT USING (
        engagement_id IS NULL
        OR engagement_id IN (
            SELECT id FROM engagements WHERE
                organization_id IN (SELECT organization_id FROM users WHERE id = auth.uid())
                OR lead_consultant_id = auth.uid()
                OR EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
        )
    );

CREATE POLICY documents_all_policy ON documents
    FOR ALL USING (
        EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
    );

-- Prompt versions: Consultants and admins
CREATE POLICY prompt_versions_policy ON prompt_versions
    FOR ALL USING (
        EXISTS (SELECT 1 FROM users WHERE id = auth.uid() AND role IN ('admin', 'consultant'))
    );

-- Service role bypass for backend operations
CREATE POLICY service_role_bypass ON organizations FOR ALL TO service_role USING (true);
CREATE POLICY service_role_bypass_users ON users FOR ALL TO service_role USING (true);
CREATE POLICY service_role_bypass_engagements ON engagements FOR ALL TO service_role USING (true);
CREATE POLICY service_role_bypass_phases ON phases FOR ALL TO service_role USING (true);
CREATE POLICY service_role_bypass_deliverables ON deliverables FOR ALL TO service_role USING (true);
CREATE POLICY service_role_bypass_ai_runs ON ai_runs FOR ALL TO service_role USING (true);
CREATE POLICY service_role_bypass_documents ON documents FOR ALL TO service_role USING (true);
CREATE POLICY service_role_bypass_chunks ON chunks FOR ALL TO service_role USING (true);
CREATE POLICY service_role_bypass_embeddings ON embeddings FOR ALL TO service_role USING (true);
